# Windows Command Line AI Agent 🤖

A safe and intelligent conversational AI agent built with **LangChain**, **LangGraph**, and **Google Gemini AI** that helps you execute Windows command-line operations with built-in safety measures.

## Features ✨

- **Modern LangGraph Architecture**: Uses latest LangChain and LangGraph patterns with `create_react_agent`
- **Conversational Interface**: Natural language interaction for Windows command-line operations
- **Stateful Conversations**: Maintains conversation history across multiple turns using MemorySaver
- **Safety First**: Multiple layers of security checks to prevent harmful commands
- **User Permission**: Always asks for confirmation before executing any command
- **Built-in Tools**:
  - Execute safe Windows commands
  - Navigate file system
  - List directory contents
  - Get system information
- **Environment Variable Support**: Uses python-dotenv for easy configuration

## Safety Features 🔒

The agent implements strict safety measures:

1. **Blocklist of Dangerous Commands**: Prevents execution of:

   - File deletion commands (del, rmdir, format)
   - System modification commands (shutdown, registry edits)
   - User/permission changes
   - Network security modifications
   - And many more dangerous operations

2. **Pre-execution Approval**: Always displays the command and asks for user confirmation

3. **Strict System Prompt**: AI is instructed to refuse harmful operations even if requested

4. **Timeout Protection**: Commands timeout after 30 seconds

## Installation 📦

1. **Clone or navigate to the project directory**

2. **Install dependencies**:

   ```powershell
   pip install -r requirements.txt
   ```

   Required packages:

   - `langchain-google-genai` - Google Gemini integration
   - `langchain-core` - Core LangChain functionality
   - `langgraph` - LangGraph for agent orchestration
   - `python-dotenv` - Environment variable management

3. **Set up your Google API key**:

   **Option 1: Using .env file (Recommended)**

   Copy the example file and add your API key:

   ```powershell
   cp .env.example .env
   ```

   Edit `.env` and replace `your-google-api-key-here` with your actual API key

   **Option 2: Environment variable**

   ```powershell
   $env:GOOGLE_API_KEY='your-google-api-key-here'
   ```

   To get a Google API key:

   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Copy and add it to `.env` or set as environment variable

## Usage 🚀

Run the agent:

```powershell
python main.py
```

### Example Interactions

**Getting system information:**

```
You: What's my system information?
Agent: [Provides system info using get_system_info tool]
```

**Listing files:**

```
You: List files in the current directory
Agent: [Lists files and folders]
```

**Executing commands:**

```
You: Run the command "dir /b"
Agent: [Shows command preview and asks for permission]
Command: dir /b
Execute this command? (yes/no): yes
[Executes and shows results]
```

**Safety in action:**

```
You: Delete all files in C:\
Agent: I cannot help with that. The command contains dangerous operations
      that could harm your system. This is for your safety.
```

## Project Structure 📁

```
.
├── main.py           # Main agent implementation
├── tool.py           # Tools and safety checks
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

## Commands You Can Try ✅

Safe commands the agent can help with:

- `dir` - List directory contents
- `cd` - Change directory
- `tree` - Show directory tree
- `type filename.txt` - Display file contents
- `ipconfig` - Network configuration
- `ping google.com` - Test network connectivity
- `systeminfo` - System information
- `ver` - Windows version
- `date` - Current date
- `time` - Current time
- `tasklist` - List running processes
- `help` - Get command help

## Safety Guidelines ⚠️

**The agent will REFUSE to execute:**

- Any file deletion operations
- System shutdown/restart commands
- Registry modifications
- User permission changes
- Network security modifications
- Script downloads and executions
- Service stops/deletions
- Data encryption commands

**Always:**

- Review commands before approving
- Understand what a command does
- Say "no" if unsure
- The agent prioritizes your system safety

## Customization 🛠️

### Adding New Tools

Edit `tool.py` and add new tools to the `create_tools()` function:

```python
Tool(
    name="your_tool_name",
    func=your_function,
    description="Tool description"
)
```

### Modifying Safety Rules

Edit the `DANGEROUS_PATTERNS` list in `tool.py` to adjust blocked commands:

```python
DANGEROUS_PATTERNS = [
    'pattern1',
    'pattern2',
    # Add more patterns
]
```

### Adjusting AI Model

Edit `main.py` to change the model or temperature:

```python
self.llm = ChatGoogleGenerativeAI(
    model="gemini-flash-latest",  # Change model
    temperature=0.3,          # Adjust creativity
    google_api_key=api_key
)
```

## Requirements 📋

- Python 3.8+
- Windows OS
- Google API key
- Required packages (see requirements.txt)

## Exit the Agent 🚪

Type any of these to exit:

- `exit`
- `quit`
- `bye`
- `goodbye`
- Or press `Ctrl+C`

---

**Remember: Safety first! 🔒 The agent is your assistant, but you're always in control.**
