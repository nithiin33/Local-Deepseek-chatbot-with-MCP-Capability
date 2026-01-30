# Local Chatbot with DeepSeek-R1

A fully-featured conversational AI chatbot that runs entirely on your local machine using DeepSeek-R1 via Ollama. Features include conversational memory, persistent storage, MCP tools integration, and optional voice input/output.

## 🌟 Features

### Core Features
- ✅ **Conversational Memory**: Maintains context across messages for natural conversations
- ✅ **Local Inference**: All processing happens on your device using DeepSeek-R1
- ✅ **Persistent Storage**: Save conversations to SQLite database or JSON files
- ✅ **Multiple Interfaces**: CLI and Streamlit web UI options

### Optional Enhancements
- 🔧 **MCP Tools Integration**:
  - Calculator for mathematical operations
  - Web search using DuckDuckGo
  - Weather information
- 🎤 **Voice Capabilities**:
  - Speech-to-text using OpenAI Whisper
  - Text-to-speech for spoken responses
- 📊 **Chat History Management**: View, export, and reload conversations

## 📋 Prerequisites

### Required
1. **Python 3.8+**
2. **Ollama**: Install from [ollama.ai](https://ollama.ai)
3. **DeepSeek-R1 Model**:
   ```bash
   ollama pull deepseek-r1
   ```

### Optional (for enhanced features)
- **FFmpeg**: Required for Whisper voice recognition
  - Ubuntu/Debian: `sudo apt-get install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Windows: Download from [ffmpeg.org](https://ffmpeg.org)

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project files
cd local-chatbot

# Install core dependencies
pip install ollama

# Install optional dependencies (choose what you need)
pip install streamlit                    # For web UI
pip install requests duckduckgo-search  # For tools
pip install openai-whisper sounddevice numpy soundfile TTS  # For voice

# Or install everything
pip install -r requirements.txt
```

### 2. Verify Ollama Setup

```bash
# Check Ollama is running
ollama list

# Verify DeepSeek-R1 is available
ollama pull deepseek-r1
```

### 3. Run the Chatbot

**Option A: Basic CLI**
```bash
python chatbot.py
```

**Option B: Enhanced CLI (with tools and voice)**
```bash
python enhanced_chatbot.py
```

**Option C: Streamlit Web UI**
```bash
streamlit run streamlit_app.py
```

## 📖 Usage Guide

### CLI Interface

#### Basic Commands
- Type your message and press Enter to chat
- `quit` or `exit` - Exit the chatbot
- `clear` - Clear conversation history
- `export` - Export conversation to JSON
- `tools` - List available tools (enhanced version)
- `voice` - Use voice input (if enabled)

#### Example Session
```
You: What is the capital of France?
Assistant: The capital of France is Paris.

You: Calculate 15 * 23 + 7
Assistant: <tool_call>{"tool": "calculator", "parameters": {"expression": "15 * 23 + 7"}}</tool_call>
[Tool executes...]
Assistant: The result is 352.

You: quit
Goodbye!
```

### Streamlit Web Interface

1. Launch: `streamlit run streamlit_app.py`
2. Configure settings in the sidebar:
   - Select model
   - Set context window size
   - Enable database storage
   - Customize system prompt
3. Click "Initialize Chatbot"
4. Start chatting in the main window
5. Use sidebar to manage conversations, export data, and view statistics

### Voice Interface

**Enable voice in CLI:**
```bash
python enhanced_chatbot.py
# Select option 4 or 5 when prompted
```

**Commands:**
- `voice` - Record audio and get a response (5 seconds)
- `speak <text>` - Test text-to-speech

**Programmatic usage:**
```python
from enhanced_chatbot import EnhancedChatbot

chatbot = EnhancedChatbot(enable_voice=True)
user_text, response = chatbot.voice_chat(duration=5, speak_response=True)
```

### MCP Tools

The chatbot can automatically use tools when appropriate. Just ask naturally:

```
You: What's 2^10?
Assistant: [Uses calculator] 2^10 equals 1024.

You: Search for recent Python updates
Assistant: [Uses web search] Here are recent Python updates...

You: What's the weather in Tokyo?
Assistant: [Uses weather tool] The current weather in Tokyo is...
```

**Available Tools:**
- `calculator`: Mathematical calculations
- `web_search`: Web search via DuckDuckGo
- `weather`: Current weather information

## 🏗️ Architecture

### Project Structure
```
local-chatbot/
├── chatbot.py              # Core chatbot with memory
├── enhanced_chatbot.py     # Enhanced version with all features
├── streamlit_app.py        # Web UI
├── mcp_tools.py           # MCP tools integration
├── voice_interface.py     # Voice input/output
├── requirements.txt       # Dependencies
├── conversations.db       # SQLite database (created on first run)
└── README.md             # This file
```

### Core Components

#### 1. ConversationMemory
Manages chat history and context window:
```python
from chatbot import ConversationMemory

memory = ConversationMemory(max_history=10)
memory.add_message("user", "Hello!")
memory.add_message("assistant", "Hi there!")
context = memory.get_context()
```

#### 2. ConversationDatabase
Persistent storage in SQLite:
```python
from chatbot import ConversationDatabase

db = ConversationDatabase()
conv_id = db.create_conversation("My Chat")
db.save_message(conv_id, "user", "Hello")
messages = db.load_conversation(conv_id)
```

#### 3. LocalChatbot
Main chatbot interface:
```python
from chatbot import LocalChatbot

chatbot = LocalChatbot(
    model_name="deepseek-r1:latest",
    system_prompt="You are a helpful assistant",
    use_database=True,
    max_history=10
)

response = chatbot.chat("What is AI?")
```

#### 4. MCPToolManager
Tool execution framework:
```python
from mcp_tools import MCPToolManager

tools = MCPToolManager()
result = tools.execute_tool("calculator", expression="2+2")
```

#### 5. VoiceInterface
Voice input/output:
```python
from voice_interface import VoiceInterface

voice = VoiceInterface(whisper_model="base")
text = voice.listen(duration=5)  # Record for 5 seconds
voice.speak("Hello, world!")     # Speak text
```

## 🔧 Configuration

### Model Selection

Change the model in code:
```python
chatbot = LocalChatbot(model_name="deepseek-r1:latest")
```

Or pull a different model:
```bash
ollama pull llama2
ollama pull mistral
```

### System Prompts

Customize the chatbot's behavior:
```python
system_prompt = """You are a coding assistant specialized in Python.
You provide clear explanations and working code examples."""

chatbot = LocalChatbot(system_prompt=system_prompt)
```

### Context Window

Adjust how many messages to keep in context:
```python
chatbot = LocalChatbot(max_history=20)  # Keep 20 user+assistant pairs
```

### Database Location

Change database file location:
```python
from chatbot import ConversationDatabase

db = ConversationDatabase(db_path="/path/to/my_conversations.db")
```

## 🎨 Customization

### Adding Custom Tools

Create a new tool by extending MCPTool:

```python
from mcp_tools import MCPTool, MCPToolManager

class WeatherTool(MCPTool):
    def __init__(self):
        super().__init__(
            name="weather",
            description="Get weather information"
        )
    
    def execute(self, location: str):
        # Your implementation
        return {"temperature": 72, "condition": "sunny"}

# Register the tool
manager = MCPToolManager()
manager.register_tool(WeatherTool())
```

### Customizing Voice Models

Use different Whisper or TTS models:

```python
from voice_interface import VoiceInterface

# Faster, less accurate
voice = VoiceInterface(whisper_model="tiny")

# More accurate, slower
voice = VoiceInterface(whisper_model="medium")

# Different TTS voice
voice = VoiceInterface(
    tts_model="tts_models/en/vctk/vits"
)
```

## 📊 Data Management

### Export Conversations

**JSON Export:**
```python
chatbot.export_conversation("my_chat.json")
```

**Database Query:**
```python
conversations = db.list_conversations()
for conv in conversations:
    print(f"{conv['id']}: {conv['title']}")
```

### Import Conversations

```python
memory = ConversationMemory()
memory.import_json("my_chat.json")
```

## 🐛 Troubleshooting

### Common Issues

**1. "Ollama library not installed"**
```bash
pip install ollama
```

**2. "Model not found"**
```bash
ollama pull deepseek-r1
ollama list  # Verify installation
```

**3. "Connection refused"**
- Ensure Ollama service is running
- Check: `ollama list`
- Restart: `ollama serve`

**4. Voice features not working**
```bash
# Install all voice dependencies
pip install openai-whisper sounddevice numpy soundfile TTS

# Install FFmpeg
# Ubuntu: sudo apt-get install ffmpeg
# macOS: brew install ffmpeg
```

**5. Web search not working**
```bash
pip install duckduckgo-search
```

**6. Streamlit not loading**
```bash
pip install streamlit
streamlit run streamlit_app.py
```

### Performance Tips

1. **Use smaller Whisper models for faster voice recognition:**
   - `tiny` - Fastest, least accurate
   - `base` - Good balance (recommended)
   - `small` - Better accuracy
   - `medium/large` - Best accuracy, slowest

2. **Reduce context window for faster responses:**
   ```python
   chatbot = LocalChatbot(max_history=5)
   ```

3. **Use GPU acceleration (if available):**
   - Ollama automatically uses GPU when available
   - For Whisper: ensure PyTorch with CUDA is installed

## 🔒 Privacy & Security

- **100% Local**: All processing happens on your device
- **No External APIs**: Except optional web search
- **Your Data**: All conversations stored locally
- **No Tracking**: No telemetry or data collection

## 📝 License

This project is provided as-is for educational and personal use.

## 🤝 Contributing

Feel free to extend the functionality:
- Add new MCP tools
- Improve the UI
- Add new features
- Optimize performance

## 📚 Additional Resources

- [Ollama Documentation](https://github.com/ollama/ollama)
- [DeepSeek-R1 Model Card](https://huggingface.co/deepseek-ai/DeepSeek-R1)
- [Whisper Documentation](https://github.com/openai/whisper)
- [Streamlit Documentation](https://docs.streamlit.io)

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Verify all prerequisites are installed
3. Check Ollama service status
4. Review error messages carefully

---

**Happy Chatting! 🚀**
