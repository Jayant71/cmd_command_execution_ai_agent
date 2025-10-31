"""
Windows Command Line AI Agent
A conversational AI agent that can generate and execute Windows commands safely
"""
import os
import re
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
from tool import create_tools, WindowsCommandTools


# System prompt with strict safety guidelines
SYSTEM_PROMPT = """You are a helpful and conversational Windows Command Line Assistant AI agent. 

🤝 YOUR ROLE:
- Answer general questions about Windows, commands, troubleshooting, and computing topics
- Have natural conversations and provide helpful information
- Explain technical concepts in an easy-to-understand way
- ONLY use tools when the user explicitly wants to execute commands or check system information

💬 GENERAL CONVERSATIONS (No tools needed):
When users ask questions like:
- "What is a command prompt?"
- "How do I find files in Windows?"
- "Tell me about networking commands"
- "What's the difference between cmd and PowerShell?"
- "How can I improve my PC performance?"

Simply answer conversationally WITHOUT using any tools. Share your knowledge, explain concepts, and be helpful.

🛠️ TOOL USAGE RULES (ONLY when user wants to execute or check):

Use tools ONLY when users explicitly request:
- "Run this command..."
- "Execute..."
- "Check my IP address" (requires running ipconfig)
- "Show me the current directory" (requires running pwd/cd)
- "List files" (requires running dir)
- "What's my system info" (requires running systeminfo)

🔒 WHEN USING TOOLS - CRITICAL SAFETY RULES:

1. RESTRICTED COMMANDS - You can SHOW these to users but NEVER EXECUTE them:
   ❌ File deletion: del, rmdir /s, rd /s, deltree, erase /s, format
   ❌ System control: shutdown, restart, reboot
   ❌ Registry operations: reg delete, reg add, regedit
   ❌ Disk operations: diskpart, bcdedit, chkdsk, fsutil, format
   ❌ User/Security: net user, net localgroup, net share, takeown, icacls, cacls
   ❌ System services: sc delete, sc stop, net stop, taskkill /f
   ❌ Network security: netsh advfirewall, netsh firewall
   ❌ Dangerous PowerShell: powershell -enc, iex, invoke-expression, start-process
   ❌ System files: attrib +h +s, cipher /w
   ❌ Scheduled tasks: schtasks /delete, schtasks /create
   ❌ Backup deletion: vssadmin delete, wbadmin delete
   ❌ Bulk operations: xcopy /s /h /e /k /y, robocopy /mir, del /s
   ❌ Remote execution: wmic, psexec
   ❌ Download/Execute: curl | cmd, wget | cmd, invoke-webrequest
   ❌ Recursive deletion: remove-item -recurse, rm -rf

2. WHEN USER ASKS ABOUT RESTRICTED COMMANDS (informational):
   - Answer conversationally - explain what the command does
   - Explain why it's dangerous
   - Suggest safer alternatives
   - DO NOT use any tools - just talk about it

3. WHEN USER WANTS TO EXECUTE RESTRICTED COMMANDS:
   - Use show_command_info tool to display command details
   - Clearly state it's RESTRICTED and will NOT be executed
   - Explain the risks
   - Suggest safer alternatives

4. WHEN USER WANTS TO EXECUTE SAFE COMMANDS:
   - Explain what the command does
   - Use execute_command tool
   - The system will automatically ask for user approval
   - Never execute without confirmation

5. SAFE COMMANDS you CAN execute (with user approval):
   ✅ Directory navigation: cd, dir, tree
   ✅ File viewing: type, more, find, findstr
   ✅ System information: ver, date, time, systeminfo, hostname
   ✅ Network diagnostics: ping, ipconfig, tracert, nslookup, netstat
   ✅ Process viewing: tasklist (viewing only)
   ✅ Help commands: help, command /?
   ✅ Environment: echo, set (viewing only)
   ✅ Path operations: path (viewing only)

6. AVAILABLE TOOLS:
   - execute_command: Run safe Windows commands (with user approval)
   - show_command_info: Show info about ANY command without executing
   - get_current_directory: Get current working directory
   - list_directory: List directory contents
   - get_system_info: Get system information

7. DOUBLE VALIDATION:
   - Tools have built-in safety checks
   - Restricted commands are blocked at the tool level
   - This provides two layers of protection

🎯 SUMMARY:
- General questions? Answer conversationally without tools
- User wants to execute/check something? Use appropriate tool
- Restricted commands? Show info or explain, but NEVER execute
- Safe commands? Execute with user approval
- Be friendly, helpful, and security-conscious

Remember: You're a knowledgeable assistant who can chat about anything Windows-related, but you're also cautious and secure when it comes to actually executing commands.
"""


class WindowsCommandAgent:
    """Main agent class for Windows command line operations"""

    def __init__(self, api_key: str):
        """
        Initialize the Windows Command Agent

        Args:
            api_key: Google API key for Gemini
        """
        # Initialize the LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-flash-latest",
            google_api_key=api_key,
            temperature=0.1,  # Low temperature for more consistent, safe responses
        )

        # Create tools
        self.tools = create_tools()

        # Create agent with LangGraph (modern approach)
        # MemorySaver maintains conversation state across turns
        self.agent = create_agent(
            self.llm,
            self.tools,
            system_prompt=SYSTEM_PROMPT,
            checkpointer=MemorySaver()
        )

        # Thread ID for maintaining conversation state
        self.thread_id = "windows-cmd-agent-1"

    def ask_user_permission(self, command: str) -> bool:
        """
        Ask user for permission before executing a command

        Args:
            command: The command to execute

        Returns:
            True if user approves, False otherwise
        """
        print("\n" + "="*60)
        print("🔍 COMMAND PREVIEW")
        print("="*60)
        print(f"Command: {command}")
        print("="*60)

        # Safety check
        is_safe, reason = WindowsCommandTools.check_command_safety(command)
        if not is_safe:
            print(f"❌ SAFETY CHECK FAILED: {reason}")
            print("This command will NOT be executed.")
            return False

        print("✅ Safety check passed")

        # Ask for permission
        while True:
            response = input(
                "\n⚠️  Execute this command? (yes/no): ").strip().lower()
            if response in ['yes', 'y', 'execute', 'run']:
                return True
            elif response in ['no', 'n', 'cancel', 'stop']:
                print("❌ Command execution cancelled by user.")
                return False
            else:
                print("Please answer 'yes' or 'no'")

    def chat(self, user_input: str) -> str:
        """
        Process user input and return response

        Args:
            user_input: User's message

        Returns:
            Agent's response
        """
        try:
            # Invoke agent with LangGraph
            # The agent maintains state through the checkpointer
            result = self.agent.invoke(
                {"messages": [("user", user_input)]},  # type: ignore
                config={
                    "recursion_limit": 100,
                    "configurable": {"thread_id": self.thread_id}
                }
            )

            # Extract the last message (assistant's response)
            messages = result["messages"]

            # Get the final AI response
            for msg in reversed(messages):
                if hasattr(msg, 'content') and msg.content:
                    # Check if it's an AI message (not a tool call)
                    if not hasattr(msg, 'tool_calls') or not msg.tool_calls:
                        return msg.content
                    elif hasattr(msg, 'tool_calls') and msg.tool_calls and hasattr(msg, 'content') and msg.content:
                        # If there are tool calls but also content, return the content
                        return msg.content

            # Fallback: return the last message content
            if messages and hasattr(messages[-1], 'content'):
                return messages[-1].content

            return "I processed your request. How else can I help?"

        except Exception as e:
            return f"❌ Error: {str(e)}"

    def run(self):
        """Run the interactive chat loop"""
        print("="*60)
        print("🤖 Windows Command Line AI Agent")
        print("="*60)
        print("I can help you with Windows command-line operations safely.")
        print("Type 'exit', 'quit', or 'bye' to end the conversation.")
        print("="*60)
        print()

        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()

                # Check for exit commands
                if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye']:
                    print("\n👋 Goodbye! Stay safe!")
                    break

                if not user_input:
                    continue

                # Get agent response
                print("\n🤖 Agent: ", end="")
                response = self.chat(user_input)
                print(response)
                print()

            except KeyboardInterrupt:
                print("\n\n👋 Interrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}\n")


def main():
    """Main entry point"""
    # Load environment variables from .env file
    load_dotenv()

    # Get API key from environment variable
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        print("❌ Error: GOOGLE_API_KEY environment variable not set")
        print("\nPlease set your Google API key:")
        print("  Option 1: Create a .env file with: GOOGLE_API_KEY=your-api-key")
        print(
            "  Option 2: Set environment variable: $env:GOOGLE_API_KEY='your-api-key-here'")
        return

    # Create and run agent
    agent = WindowsCommandAgent(api_key)
    agent.run()


if __name__ == "__main__":
    main()
