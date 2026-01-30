"""
Example Usage Scripts for Local Chatbot
Demonstrates different features and capabilities
"""

# Example 1: Basic Chat
def example_basic_chat():
    """Basic chatbot conversation"""
    print("="*60)
    print("Example 1: Basic Chat")
    print("="*60)
    
    from chatbot import LocalChatbot
    
    # Initialize chatbot
    chatbot = LocalChatbot(
        model_name="deepseek-r1:latest",
        system_prompt="You are a helpful assistant."
    )
    
    # Simple conversation
    print("\nConversation:")
    
    response = chatbot.chat("Hello! What can you help me with?")
    print(f"User: Hello! What can you help me with?")
    print(f"Assistant: {response}\n")
    
    response = chatbot.chat("Can you explain quantum computing in simple terms?")
    print(f"User: Can you explain quantum computing in simple terms?")
    print(f"Assistant: {response}\n")


# Example 2: Conversation with Database
def example_database_storage():
    """Using database for persistent storage"""
    print("="*60)
    print("Example 2: Database Storage")
    print("="*60)
    
    from chatbot import LocalChatbot
    
    # Initialize with database
    chatbot = LocalChatbot(
        use_database=True,
        system_prompt="You are a helpful assistant."
    )
    
    # Create a new conversation
    chatbot.new_conversation("AI Discussion")
    
    # Chat
    response = chatbot.chat("What is artificial intelligence?")
    print(f"\nUser: What is artificial intelligence?")
    print(f"Assistant: {response}\n")
    
    # Export conversation
    chatbot.export_conversation("ai_discussion.json")
    print("Conversation saved to ai_discussion.json")
    
    # List conversations in database
    conversations = chatbot.db.list_conversations()
    print(f"\nTotal conversations in database: {len(conversations)}")


# Example 3: Using MCP Tools
def example_mcp_tools():
    """Using MCP tools (calculator, web search, weather)"""
    print("="*60)
    print("Example 3: MCP Tools")
    print("="*60)
    
    from enhanced_chatbot import EnhancedChatbot
    
    # Initialize with tools
    chatbot = EnhancedChatbot(
        enable_tools=True,
        system_prompt="You are a helpful assistant with access to tools."
    )
    
    print("\nAvailable tools:")
    for tool in chatbot.get_tools_info():
        print(f"  - {tool['name']}: {tool['description']}")
    
    # Use calculator
    print("\n--- Calculator Example ---")
    response = chatbot.chat_with_tools("What is 25 squared plus 37?")
    print(f"User: What is 25 squared plus 37?")
    print(f"Assistant: {response}\n")
    
    # Use web search (if available)
    print("\n--- Web Search Example ---")
    response = chatbot.chat_with_tools("Search for the latest Python version")
    print(f"User: Search for the latest Python version")
    print(f"Assistant: {response}\n")


# Example 4: Voice Interface
def example_voice():
    """Using voice input and output"""
    print("="*60)
    print("Example 4: Voice Interface")
    print("="*60)
    
    from voice_interface import VoiceInterface
    
    try:
        # Initialize voice
        voice = VoiceInterface(
            whisper_model="base",
            enable_stt=True,
            enable_tts=True
        )
        
        stt, tts = voice.is_available()
        print(f"\nVoice features available:")
        print(f"  Speech-to-Text: {stt}")
        print(f"  Text-to-Speech: {tts}")
        
        # Test TTS
        if tts:
            print("\n--- Text-to-Speech Example ---")
            test_text = "Hello! I am a voice-enabled chatbot."
            print(f"Speaking: {test_text}")
            voice.speak(test_text)
        
        # Test STT
        if stt:
            print("\n--- Speech-to-Text Example ---")
            print("Recording for 5 seconds...")
            text = voice.listen(duration=5)
            print(f"Transcribed: {text}")
    
    except Exception as e:
        print(f"Voice features not available: {e}")


# Example 5: Custom System Prompt
def example_custom_prompt():
    """Using custom system prompts for specialized behavior"""
    print("="*60)
    print("Example 5: Custom System Prompts")
    print("="*60)
    
    from chatbot import LocalChatbot
    
    # Coding assistant
    print("\n--- Coding Assistant ---")
    coding_prompt = """You are an expert Python programmer.
You provide clear, concise code examples with explanations.
You follow best practices and write clean, readable code."""
    
    chatbot = LocalChatbot(system_prompt=coding_prompt)
    response = chatbot.chat("How do I read a CSV file in Python?")
    print(f"User: How do I read a CSV file in Python?")
    print(f"Assistant: {response}\n")
    
    # Creative writer
    print("\n--- Creative Writer ---")
    writer_prompt = """You are a creative writing assistant.
You help with storytelling, character development, and plot ideas.
You provide imaginative and engaging content."""
    
    chatbot = LocalChatbot(system_prompt=writer_prompt)
    response = chatbot.chat("Give me an idea for a sci-fi short story")
    print(f"User: Give me an idea for a sci-fi short story")
    print(f"Assistant: {response}\n")


# Example 6: Managing Conversation History
def example_history_management():
    """Managing conversation history and context"""
    print("="*60)
    print("Example 6: History Management")
    print("="*60)
    
    from chatbot import LocalChatbot
    
    # Initialize with small context window
    chatbot = LocalChatbot(max_history=3)
    
    print("\nHaving a conversation (max_history=3):\n")
    
    messages = [
        "My name is Alice",
        "I like programming",
        "Python is my favorite language",
        "What's my name?",  # Should remember
        "What language do I like?",  # Should remember
        "Do you remember the first thing I told you?"  # May not remember
    ]
    
    for msg in messages:
        response = chatbot.chat(msg)
        print(f"User: {msg}")
        print(f"Assistant: {response}\n")
    
    # Show current context
    print(f"Current context size: {len(chatbot.memory.messages)} messages")
    
    # Export and clear
    chatbot.export_conversation("history_example.json")
    print("Conversation exported to history_example.json")
    
    chatbot.memory.clear()
    print("History cleared")


# Example 7: Multi-turn Tool Usage
def example_multi_turn_tools():
    """Complex interaction using multiple tools"""
    print("="*60)
    print("Example 7: Multi-turn Tool Usage")
    print("="*60)
    
    from enhanced_chatbot import EnhancedChatbot
    
    chatbot = EnhancedChatbot(enable_tools=True)
    
    # Complex query requiring multiple tool calls
    query = """I need to plan a trip. 
    First, calculate how many days are in 3 weeks.
    Then search for popular tourist destinations.
    Finally, get the weather for London."""
    
    print(f"\nUser: {query}")
    response = chatbot.chat_with_tools(query)
    print(f"Assistant: {response}\n")


# Example 8: Conversation Templates
def example_conversation_templates():
    """Using predefined conversation templates"""
    print("="*60)
    print("Example 8: Conversation Templates")
    print("="*60)
    
    from chatbot import LocalChatbot
    
    templates = {
        "tutor": """You are a patient and encouraging tutor.
You break down complex topics into simple explanations.
You use examples and analogies to help understanding.""",
        
        "interviewer": """You are conducting a technical interview.
Ask relevant questions about programming and problem-solving.
Provide constructive feedback.""",
        
        "brainstorm": """You are a brainstorming partner.
Generate creative ideas and build on user suggestions.
Think outside the box and offer diverse perspectives."""
    }
    
    for name, prompt in templates.items():
        print(f"\n--- {name.title()} Template ---")
        chatbot = LocalChatbot(system_prompt=prompt)
        
        if name == "tutor":
            response = chatbot.chat("Explain recursion to me")
            print(f"User: Explain recursion to me")
        elif name == "interviewer":
            response = chatbot.chat("I'm ready for the interview")
            print(f"User: I'm ready for the interview")
        else:
            response = chatbot.chat("Let's brainstorm app ideas")
            print(f"User: Let's brainstorm app ideas")
        
        print(f"Assistant: {response}\n")


def run_all_examples():
    """Run all examples"""
    examples = [
        ("Basic Chat", example_basic_chat),
        ("Database Storage", example_database_storage),
        ("MCP Tools", example_mcp_tools),
        ("Voice Interface", example_voice),
        ("Custom Prompts", example_custom_prompt),
        ("History Management", example_history_management),
        ("Multi-turn Tools", example_multi_turn_tools),
        ("Conversation Templates", example_conversation_templates),
    ]
    
    print("\n" + "="*60)
    print("Local Chatbot - Example Usage Scripts")
    print("="*60)
    print("\nAvailable examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    print("  0. Run all examples")
    
    choice = input("\nSelect example to run (0-8): ").strip()
    
    if choice == "0":
        for name, func in examples:
            print("\n" + "="*60)
            input(f"Press Enter to run: {name}")
            try:
                func()
            except Exception as e:
                print(f"Error: {e}")
    elif choice.isdigit() and 1 <= int(choice) <= len(examples):
        idx = int(choice) - 1
        try:
            examples[idx][1]()
        except Exception as e:
            print(f"Error: {e}")
    else:
        print("Invalid choice")


if __name__ == "__main__":
    import sys
    
    # Check if Ollama is available
    try:
        import ollama
        run_all_examples()
    except ImportError:
        print("Error: Ollama library not installed")
        print("Install with: pip install ollama")
        sys.exit(1)