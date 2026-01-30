"""
Local Chatbot with DeepSeek-R1
A conversational AI assistant with memory, local inference, and optional enhancements
"""

import json
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

# Optional imports - will check availability
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("Warning: ollama library not installed. Install with: pip install ollama")


class ConversationMemory:
    """Manages conversation history and context"""
    
    def __init__(self, max_history: int = 10):
        self.messages: List[Dict[str, str]] = []
        self.max_history = max_history
    
    def add_message(self, role: str, content: str):
        """Add a message to conversation history"""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only recent messages for context window
        if len(self.messages) > self.max_history * 2:
            # Keep system message if exists, then recent messages
            system_msgs = [m for m in self.messages if m["role"] == "system"]
            recent_msgs = [m for m in self.messages if m["role"] != "system"][-self.max_history * 2:]
            self.messages = system_msgs + recent_msgs
    
    def get_context(self) -> List[Dict[str, str]]:
        """Get conversation context for the model"""
        return [{"role": m["role"], "content": m["content"]} for m in self.messages]
    
    def clear(self):
        """Clear conversation history"""
        self.messages = []
    
    def export_json(self, filepath: str):
        """Export conversation to JSON file"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.messages, f, indent=2, ensure_ascii=False)
    
    def import_json(self, filepath: str):
        """Import conversation from JSON file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            self.messages = json.load(f)


class ConversationDatabase:
    """SQLite database for persistent conversation storage"""
    
    def __init__(self, db_path: str = "conversations.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER,
                role TEXT,
                content TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def create_conversation(self, title: str = "New Conversation") -> int:
        """Create a new conversation and return its ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO conversations (title) VALUES (?)", (title,))
        conversation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return conversation_id
    
    def save_message(self, conversation_id: int, role: str, content: str):
        """Save a message to the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
            (conversation_id, role, content)
        )
        cursor.execute(
            "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (conversation_id,)
        )
        conn.commit()
        conn.close()
    
    def load_conversation(self, conversation_id: int) -> List[Dict]:
        """Load all messages from a conversation"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT role, content, timestamp FROM messages WHERE conversation_id = ? ORDER BY id",
            (conversation_id,)
        )
        messages = [
            {"role": row[0], "content": row[1], "timestamp": row[2]}
            for row in cursor.fetchall()
        ]
        conn.close()
        return messages
    
    def list_conversations(self) -> List[Dict]:
        """List all conversations"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, title, created_at, updated_at FROM conversations ORDER BY updated_at DESC"
        )
        conversations = [
            {
                "id": row[0],
                "title": row[1],
                "created_at": row[2],
                "updated_at": row[3]
            }
            for row in cursor.fetchall()
        ]
        conn.close()
        return conversations


class LocalChatbot:
    """Main chatbot class with DeepSeek-R1 integration"""
    
    def __init__(
        self,
        model_name: str = "deepseek-r1:latest",
        system_prompt: Optional[str] = None,
        use_database: bool = False,
        max_history: int = 10
    ):
        self.model_name = model_name
        self.memory = ConversationMemory(max_history=max_history)
        self.db = ConversationDatabase() if use_database else None
        self.current_conversation_id = None
        
        if not OLLAMA_AVAILABLE:
            raise ImportError("Ollama library is required. Install with: pip install ollama")
        
        # Set system prompt
        if system_prompt:
            self.memory.add_message("system", system_prompt)
    
    def chat(self, user_input: str) -> str:
        """Send a message and get a response"""
        # Add user message to memory
        self.memory.add_message("user", user_input)
        
        # Save to database if enabled
        if self.db and self.current_conversation_id:
            self.db.save_message(self.current_conversation_id, "user", user_input)
        
        try:
            # Get response from DeepSeek-R1 via Ollama
            response = ollama.chat(
                model=self.model_name,
                messages=self.memory.get_context()
            )
            
            assistant_response = response['message']['content']
            
            # Add assistant response to memory
            self.memory.add_message("assistant", assistant_response)
            
            # Save to database if enabled
            if self.db and self.current_conversation_id:
                self.db.save_message(self.current_conversation_id, "assistant", assistant_response)
            
            return assistant_response
            
        except Exception as e:
            error_msg = f"Error communicating with model: {str(e)}"
            print(error_msg)
            return error_msg
    
    def new_conversation(self, title: str = "New Conversation"):
        """Start a new conversation"""
        self.memory.clear()
        if self.db:
            self.current_conversation_id = self.db.create_conversation(title)
    
    def load_conversation(self, conversation_id: int):
        """Load an existing conversation from database"""
        if not self.db:
            print("Database not enabled")
            return
        
        messages = self.db.load_conversation(conversation_id)
        self.memory.messages = messages
        self.current_conversation_id = conversation_id
    
    def export_conversation(self, filepath: str):
        """Export current conversation to JSON"""
        self.memory.export_json(filepath)
    
    def list_models(self) -> List[str]:
        """List available Ollama models"""
        try:
            models = ollama.list()
            return [model['name'] for model in models['models']]
        except Exception as e:
            print(f"Error listing models: {e}")
            return []


def run_cli():
    """Run the chatbot in CLI mode"""
    print("=" * 60)
    print("Local Chatbot with DeepSeek-R1")
    print("=" * 60)
    
    # Check if Ollama is available
    if not OLLAMA_AVAILABLE:
        print("\nError: Ollama library not installed.")
        print("Install with: pip install ollama")
        return
    
    # Configuration
    print("\nConfiguration:")
    print("1. Basic (CLI only)")
    print("2. With Database (persistent storage)")
    
    choice = input("Select option (1-2): ").strip()
    use_database = choice == "2"
    
    # Initialize chatbot
    system_prompt = """You are a helpful AI assistant. You provide clear, concise, and accurate responses.
You maintain context from previous messages in the conversation."""
    
    try:
        chatbot = LocalChatbot(
            model_name="deepseek-r1:latest",
            system_prompt=system_prompt,
            use_database=use_database
        )
        
        if use_database:
            chatbot.new_conversation("CLI Conversation")
        
        print("\nChatbot initialized successfully!")
        print("\nCommands:")
        print("  'quit' or 'exit' - Exit the chatbot")
        print("  'clear' - Clear conversation history")
        print("  'export' - Export conversation to JSON")
        print("  'models' - List available models")
        if use_database:
            print("  'new' - Start a new conversation")
            print("  'list' - List saved conversations")
        print("\n" + "=" * 60)
        
        while True:
            user_input = input("\nYou: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit']:
                print("\nGoodbye!")
                break
            
            if user_input.lower() == 'clear':
                chatbot.memory.clear()
                print("\nConversation history cleared.")
                continue
            
            if user_input.lower() == 'export':
                filename = f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                chatbot.export_conversation(filename)
                print(f"\nConversation exported to {filename}")
                continue
            
            if user_input.lower() == 'models':
                models = chatbot.list_models()
                print("\nAvailable models:")
                for model in models:
                    print(f"  - {model}")
                continue
            
            if use_database and user_input.lower() == 'new':
                title = input("Conversation title: ").strip() or "New Conversation"
                chatbot.new_conversation(title)
                print(f"\nStarted new conversation: {title}")
                continue
            
            if use_database and user_input.lower() == 'list':
                conversations = chatbot.db.list_conversations()
                print("\nSaved conversations:")
                for conv in conversations:
                    print(f"  [{conv['id']}] {conv['title']} - {conv['updated_at']}")
                continue
            
            # Get response
            print("\nAssistant: ", end="", flush=True)
            response = chatbot.chat(user_input)
            print(response)
    
    except Exception as e:
        print(f"\nError: {e}")
        print("\nMake sure:")
        print("1. Ollama is installed (https://ollama.ai)")
        print("2. DeepSeek-R1 model is pulled: ollama pull deepseek-r1")
        print("3. Ollama service is running")


if __name__ == "__main__":
    run_cli()