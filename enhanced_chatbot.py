"""
Enhanced Local Chatbot with All Features
Integrates conversational memory, MCP tools, and voice capabilities
"""

from chatbot import LocalChatbot, ConversationDatabase, ConversationMemory
from mcp_tools import MCPToolManager, parse_tool_calls
from voice_interface import VoiceInterface
import json
from typing import Optional
from datetime import datetime


class EnhancedChatbot(LocalChatbot):
    """Enhanced chatbot with tools and voice support"""
    
    def __init__(
        self,
        model_name: str = "deepseek-r1:latest",
        system_prompt: Optional[str] = None,
        use_database: bool = False,
        max_history: int = 10,
        enable_tools: bool = True,
        enable_voice: bool = False,
        whisper_model: str = "base",
        tts_model: str = "tts_models/en/ljspeech/tacotron2-DDC"
    ):
        """
        Initialize enhanced chatbot
        
        Args:
            model_name: Ollama model name
            system_prompt: System prompt for the AI
            use_database: Enable database storage
            max_history: Maximum context history
            enable_tools: Enable MCP tools
            enable_voice: Enable voice input/output
            whisper_model: Whisper model size
            tts_model: TTS model name
        """
        # Initialize base chatbot
        super().__init__(
            model_name=model_name,
            system_prompt=system_prompt,
            use_database=use_database,
            max_history=max_history
        )
        
        # Initialize tools
        self.tools_enabled = enable_tools
        self.tool_manager = None
        if enable_tools:
            try:
                self.tool_manager = MCPToolManager()
                # Add tools description to system prompt
                tools_prompt = self.tool_manager.get_tools_prompt()
                self.memory.add_message("system", tools_prompt)
                print(f"Initialized {len(self.tool_manager.tools)} tools")
            except Exception as e:
                print(f"Could not initialize tools: {e}")
                self.tools_enabled = False
        
        # Initialize voice interface
        self.voice_enabled = enable_voice
        self.voice = None
        if enable_voice:
            try:
                self.voice = VoiceInterface(
                    whisper_model=whisper_model,
                    tts_model=tts_model,
                    enable_stt=True,
                    enable_tts=True
                )
                stt, tts = self.voice.is_available()
                print(f"Voice interface: STT={stt}, TTS={tts}")
            except Exception as e:
                print(f"Could not initialize voice: {e}")
                self.voice_enabled = False
    
    def chat_with_tools(self, user_input: str, max_tool_iterations: int = 3) -> str:
        """
        Chat with automatic tool execution
        
        Args:
            user_input: User message
            max_tool_iterations: Maximum tool execution iterations
        
        Returns:
            Final response
        """
        # Get initial response
        response = self.chat(user_input)
        
        if not self.tools_enabled or not self.tool_manager:
            return response
        
        # Check for tool calls and execute them
        for iteration in range(max_tool_iterations):
            tool_calls = parse_tool_calls(response)
            
            if not tool_calls:
                break
            
            # Execute all tool calls
            tool_results = []
            for tool_call in tool_calls:
                tool_name = tool_call.get("tool")
                parameters = tool_call.get("parameters", {})
                
                result = self.tool_manager.execute_tool(tool_name, **parameters)
                tool_results.append({
                    "tool": tool_name,
                    "parameters": parameters,
                    "result": result
                })
            
            # Add tool results to context and get new response
            tool_message = f"Tool execution results:\n{json.dumps(tool_results, indent=2)}"
            self.memory.add_message("user", tool_message)
            
            if self.db and self.current_conversation_id:
                self.db.save_message(self.current_conversation_id, "system", tool_message)
            
            # Get updated response
            response = self.chat("Continue your response using the tool results above.")
        
        return response
    
    def voice_chat(self, duration: Optional[float] = 5, speak_response: bool = True) -> tuple[str, str]:
        """
        Voice-enabled chat
        
        Args:
            duration: Recording duration (None for manual stop)
            speak_response: Whether to speak the response
        
        Returns:
            Tuple of (user_input, assistant_response)
        """
        if not self.voice_enabled or not self.voice:
            return ("", "Voice not available")
        
        # Listen to user
        print("Listening..." if duration is None else f"Recording for {duration} seconds...")
        user_input = self.voice.listen(duration=duration)
        
        if not user_input:
            return ("", "Could not transcribe audio")
        
        print(f"You said: {user_input}")
        
        # Get response
        response = self.chat_with_tools(user_input)
        
        # Speak response if requested
        if speak_response:
            print("Speaking response...")
            self.voice.speak(response)
        
        return (user_input, response)
    
    def get_tools_info(self) -> list:
        """Get information about available tools"""
        if not self.tool_manager:
            return []
        return self.tool_manager.list_tools()


def run_enhanced_cli():
    """Run the enhanced chatbot in CLI mode"""
    print("=" * 70)
    print("Enhanced Local Chatbot with DeepSeek-R1")
    print("=" * 70)
    
    # Configuration
    print("\nConfiguration:")
    print("1. Basic (memory only)")
    print("2. With Database")
    print("3. With Tools (calculator, web search, weather)")
    print("4. With Voice (speech input/output)")
    print("5. Full (database + tools + voice)")
    
    choice = input("Select option (1-5): ").strip()
    
    use_database = choice in ["2", "5"]
    enable_tools = choice in ["3", "5"]
    enable_voice = choice in ["4", "5"]
    
    # Initialize chatbot
    system_prompt = """You are a helpful AI assistant with access to various tools.
You provide clear, accurate responses and can use tools when needed.
When you need to use a tool, format it as: <tool_call>{"tool": "tool_name", "parameters": {...}}</tool_call>"""
    
    try:
        chatbot = EnhancedChatbot(
            model_name="deepseek-r1:latest",
            system_prompt=system_prompt,
            use_database=use_database,
            enable_tools=enable_tools,
            enable_voice=enable_voice,
            whisper_model="base",  # Faster model
            max_history=15
        )
        
        if use_database:
            chatbot.new_conversation("Enhanced CLI Conversation")
        
        print("\n✓ Chatbot initialized successfully!")
        
        # Show available features
        print("\nAvailable features:")
        if use_database:
            print("  ✓ Database storage")
        if enable_tools:
            print("  ✓ MCP Tools:")
            for tool in chatbot.get_tools_info():
                print(f"    - {tool['name']}: {tool['description']}")
        if enable_voice:
            stt, tts = chatbot.voice.is_available() if chatbot.voice else (False, False)
            print(f"  ✓ Voice: STT={stt}, TTS={tts}")
        
        print("\nCommands:")
        print("  'quit' or 'exit' - Exit")
        print("  'clear' - Clear history")
        print("  'export' - Export to JSON")
        print("  'tools' - List available tools")
        if enable_voice:
            print("  'voice' - Use voice input")
            print("  'speak <text>' - Test voice output")
        print("\n" + "=" * 70)
        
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
                print(f"\nExported to {filename}")
                continue
            
            if user_input.lower() == 'tools':
                print("\nAvailable tools:")
                for tool in chatbot.get_tools_info():
                    print(f"  - {tool['name']}: {tool['description']}")
                continue
            
            if enable_voice and user_input.lower() == 'voice':
                print("\nVoice mode activated")
                _, response = chatbot.voice_chat(duration=5, speak_response=True)
                print(f"\nAssistant: {response}")
                continue
            
            if enable_voice and user_input.lower().startswith('speak '):
                text = user_input[6:]
                chatbot.voice.speak(text)
                continue
            
            # Normal chat with tools
            print("\nAssistant: ", end="", flush=True)
            response = chatbot.chat_with_tools(user_input)
            print(response)
    
    except Exception as e:
        print(f"\nError: {e}")
        print("\nMake sure:")
        print("1. Ollama is installed and running")
        print("2. DeepSeek-R1 is pulled: ollama pull deepseek-r1")
        print("3. Required packages are installed")


if __name__ == "__main__":
    run_enhanced_cli()