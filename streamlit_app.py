"""
Streamlit UI for Local Chatbot with DeepSeek-R1
Provides a web interface with chat history display
"""

import streamlit as st
from chatbot import LocalChatbot, ConversationDatabase
from datetime import datetime
import json

# Page configuration
st.set_page_config(
    page_title="Local Chatbot with DeepSeek-R1",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better appearance
st.markdown("""
    <style>
    .stTextInput > div > div > input {
        background-color: #f0f2f6;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 2rem;
    }
    .assistant-message {
        background-color: #f5f5f5;
        margin-right: 2rem;
    }
    .message-header {
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    </style>
    """, unsafe_allow_html=True)


def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'conversation_id' not in st.session_state:
        st.session_state.conversation_id = None
    if 'db' not in st.session_state:
        st.session_state.db = ConversationDatabase()


def display_message(role: str, content: str, timestamp: str = None):
    """Display a chat message with styling"""
    with st.chat_message(role):
        st.write(content)
        if timestamp:
            st.caption(f"Sent at: {timestamp[:19]}")


def sidebar_configuration():
    """Sidebar for configuration and conversation management"""
    with st.sidebar:
        st.title("⚙️ Configuration")
        
        # Model settings
        st.subheader("Model Settings")
        model_name = st.text_input(
            "Model Name",
            value="deepseek-r1:latest",
            help="Ollama model name to use"
        )
        
        max_history = st.slider(
            "Context Window (messages)",
            min_value=5,
            max_value=50,
            value=10,
            help="Number of recent messages to keep in context"
        )
        
        use_database = st.checkbox(
            "Enable Database Storage",
            value=True,
            help="Save conversations to SQLite database"
        )
        
        # System prompt
        st.subheader("System Prompt")
        system_prompt = st.text_area(
            "System Prompt",
            value="You are a helpful AI assistant. You provide clear, concise, and accurate responses.",
            height=100
        )
        
        # Initialize/Reset button
        if st.button("🔄 Initialize Chatbot", type="primary"):
            try:
                st.session_state.chatbot = LocalChatbot(
                    model_name=model_name,
                    system_prompt=system_prompt,
                    use_database=use_database,
                    max_history=max_history
                )
                if use_database:
                    conversation_id = st.session_state.db.create_conversation(
                        f"Conversation {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                    )
                    st.session_state.conversation_id = conversation_id
                    st.session_state.chatbot.current_conversation_id = conversation_id
                
                st.session_state.messages = []
                st.success("Chatbot initialized successfully!")
            except Exception as e:
                st.error(f"Error initializing chatbot: {e}")
        
        st.divider()
        
        # Conversation management
        if use_database and st.session_state.chatbot:
            st.subheader("💬 Conversations")
            
            if st.button("➕ New Conversation"):
                title = f"Conversation {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                conversation_id = st.session_state.db.create_conversation(title)
                st.session_state.conversation_id = conversation_id
                st.session_state.chatbot.current_conversation_id = conversation_id
                st.session_state.messages = []
                st.rerun()
            
            # List saved conversations
            conversations = st.session_state.db.list_conversations()
            if conversations:
                selected_conv = st.selectbox(
                    "Load Conversation",
                    options=[None] + conversations,
                    format_func=lambda x: "Select..." if x is None else f"{x['title']} ({x['updated_at']})"
                )
                
                if selected_conv and st.button("📂 Load"):
                    st.session_state.chatbot.load_conversation(selected_conv['id'])
                    st.session_state.conversation_id = selected_conv['id']
                    st.session_state.messages = st.session_state.chatbot.memory.messages
                    st.rerun()
        
        st.divider()
        
        # Actions
        st.subheader("Actions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🗑️ Clear Chat"):
                if st.session_state.chatbot:
                    st.session_state.chatbot.memory.clear()
                st.session_state.messages = []
                st.rerun()
        
        with col2:
            if st.button("💾 Export JSON"):
                if st.session_state.messages:
                    filename = f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                    with open(filename, 'w') as f:
                        json.dump(st.session_state.messages, f, indent=2)
                    st.success(f"Exported to {filename}")
        
        # Statistics
        if st.session_state.messages:
            st.divider()
            st.subheader("📊 Statistics")
            user_msgs = len([m for m in st.session_state.messages if m['role'] == 'user'])
            assistant_msgs = len([m for m in st.session_state.messages if m['role'] == 'assistant'])
            st.metric("Total Messages", len(st.session_state.messages))
            col1, col2 = st.columns(2)
            col1.metric("Your Messages", user_msgs)
            col2.metric("Assistant Messages", assistant_msgs)


def main():
    """Main application"""
    initialize_session_state()
    
    # Title
    st.title("🤖 Local Chatbot with DeepSeek-R1")
    st.markdown("*A conversational AI assistant with memory, running entirely on your device*")
    
    # Sidebar configuration
    sidebar_configuration()
    
    # Check if chatbot is initialized
    if st.session_state.chatbot is None:
        st.info("👈 Please initialize the chatbot using the sidebar configuration.")
        st.markdown("""
        ### Getting Started
        
        1. **Install Ollama**: Download from [ollama.ai](https://ollama.ai)
        2. **Pull DeepSeek-R1**: Run `ollama pull deepseek-r1`
        3. **Configure Settings**: Use the sidebar to configure the chatbot
        4. **Initialize**: Click the "Initialize Chatbot" button
        
        ### Features
        
        - 💬 **Conversational Memory**: Maintains context across messages
        - 💾 **Persistent Storage**: Save conversations to database
        - 📊 **Chat History**: View and manage past conversations
        - 🔄 **Export/Import**: Save conversations as JSON
        - 🎨 **Clean Interface**: Easy-to-use web interface
        """)
        return
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            if message['role'] in ['user', 'assistant']:
                display_message(
                    message['role'],
                    message['content'],
                    message.get('timestamp')
                )
    
    # Chat input
    st.divider()
    
    # User input
    user_input = st.chat_input("Type your message here...")
    
    if user_input:
        # Add user message
        st.session_state.messages.append({
            'role': 'user',
            'content': user_input,
            'timestamp': datetime.now().isoformat()
        })
        
        # Get response
        with st.spinner("Thinking..."):
            try:
                response = st.session_state.chatbot.chat(user_input)
                st.session_state.messages.append({
                    'role': 'assistant',
                    'content': response,
                    'timestamp': datetime.now().isoformat()
                })
            except Exception as e:
                st.error(f"Error: {e}")
        
        # Rerun to display new messages
        st.rerun()


if __name__ == "__main__":
    main()