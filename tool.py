"""
Tools for the Windows Command Line AI Agent
"""
import subprocess
import os
from typing import Optional
from langchain_core.tools import tool


class WindowsCommandTools:
    """Collection of tools for Windows command line operations"""

    # List of dangerous commands and patterns to block
    DANGEROUS_PATTERNS = [
        'format', 'del /s', 'rmdir /s', 'rd /s',
        'deltree', 'erase /s', 'shutdown', 'restart',
        'reg delete', 'bcdedit', 'diskpart',
        'net user', 'net localgroup', 'net share',
        'wmic', 'powershell -enc', 'cmd /c start',
        'taskkill /f', 'sc delete', 'sc stop',
        'netsh advfirewall', 'cipher /w',
        'takeown', 'icacls', 'attrib +h +s',
        'schtasks /delete', 'schtasks /create',
        'vssadmin delete', 'wbadmin delete',
        'compact /u', 'fsutil', 'chkdsk',
        'subst', 'net stop', 'cacls',
        'xcopy /s /h /e /k /y', 'robocopy /mir',
        'curl', 'wget', 'invoke-webrequest',
        'start-process', 'iex', 'invoke-expression',
        'remove-item -recurse', 'rm -rf'
    ]

    @staticmethod
    def check_command_safety(command: str) -> tuple[bool, str]:
        """
        Check if a command is safe to execute

        Args:
            command: The command to check

        Returns:
            Tuple of (is_safe, reason)
        """
        command_lower = command.lower().strip()

        # Check for dangerous patterns
        for pattern in WindowsCommandTools.DANGEROUS_PATTERNS:
            if pattern.lower() in command_lower:
                return False, f"Command contains dangerous pattern: '{pattern}'"

        # Check for pipe to dangerous commands
        if '|' in command_lower:
            parts = command_lower.split('|')
            for part in parts:
                for pattern in WindowsCommandTools.DANGEROUS_PATTERNS:
                    if pattern.lower() in part:
                        return False, f"Piped command contains dangerous pattern: '{pattern}'"

        # Check for command chaining with potentially dangerous operations
        if '&&' in command_lower or '&' in command_lower:
            parts = command_lower.split('&')
            for part in parts:
                for pattern in WindowsCommandTools.DANGEROUS_PATTERNS:
                    if pattern.lower() in part.strip():
                        return False, f"Chained command contains dangerous pattern: '{pattern}'"

        return True, "Command appears safe"

    @staticmethod
    def execute_command(command: str) -> str:
        """
        Execute a Windows command after DOUBLE safety checks

        Args:
            command: The command to execute

        Returns:
            Command output or error message
        """
        try:
            # FIRST SAFETY CHECK - Pattern matching
            is_safe, reason = WindowsCommandTools.check_command_safety(command)
            if not is_safe:
                return f"🚫 BLOCKED - FIRST SAFETY CHECK FAILED\n{reason}\n\n⚠️ This command is RESTRICTED and will NOT be executed for your protection."

            # SECOND SAFETY CHECK - Additional validation before execution
            # Re-verify the command is safe (double validation)
            command_lower = command.lower().strip()

            # Critical patterns that should NEVER execute
            critical_blocks = [
                'format ', 'del /s', 'rmdir /s', 'rd /s', 'deltree',
                'shutdown', 'restart', 'reg delete', 'diskpart',
                'net user', 'takeown', 'icacls /grant', 'sc delete',
                'vssadmin delete', 'wbadmin delete', 'cipher /w',
                'taskkill /f /im explorer', 'taskkill /f /im winlogon',
                '/mir', 'remove-item -recurse -force', 'rm -rf /'
            ]

            for critical in critical_blocks:
                if critical in command_lower:
                    return f"🚫 BLOCKED - SECOND SAFETY CHECK FAILED\nCritical operation detected: '{critical}'\n\n⚠️ This command is ABSOLUTELY RESTRICTED and will NOT be executed.\nDouble validation ensures your system safety."

            # Execute command only after passing BOTH safety checks
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30  # 30 second timeout
            )

            output = result.stdout if result.stdout else ""
            error = result.stderr if result.stderr else ""

            if result.returncode == 0:
                return f"✅ Command executed successfully:\n{output}" if output else "✅ Command executed successfully (no output)"
            else:
                return f"⚠️ Command executed with errors (Exit code: {result.returncode}):\n{error if error else output}"

        except subprocess.TimeoutExpired:
            return "❌ Command execution timed out (30 seconds limit)"
        except Exception as e:
            return f"❌ Error executing command: {str(e)}"

    @staticmethod
    def get_current_directory() -> str:
        """Get the current working directory"""
        try:
            return f"📁 Current directory: {os.getcwd()}"
        except Exception as e:
            return f"❌ Error getting current directory: {str(e)}"

    @staticmethod
    def list_directory(path: Optional[str] = None) -> str:
        """
        List contents of a directory

        Args:
            path: Optional path to list. If None, lists current directory
        """
        try:
            target_path = path if path else os.getcwd()

            if not os.path.exists(target_path):
                return f"❌ Path does not exist: {target_path}"

            if not os.path.isdir(target_path):
                return f"❌ Path is not a directory: {target_path}"

            items = os.listdir(target_path)

            if not items:
                return f"📁 Directory is empty: {target_path}"

            output = [f"📁 Contents of {target_path}:\n"]

            for item in sorted(items):
                item_path = os.path.join(target_path, item)
                if os.path.isdir(item_path):
                    output.append(f"  📂 {item}/")
                else:
                    size = os.path.getsize(item_path)
                    output.append(f"  📄 {item} ({size} bytes)")

            return "\n".join(output)

        except Exception as e:
            return f"❌ Error listing directory: {str(e)}"

    @staticmethod
    def get_system_info() -> str:
        """Get basic system information"""
        try:
            result = subprocess.run(
                "systeminfo | findstr /B /C:\"OS Name\" /C:\"OS Version\" /C:\"System Type\" /C:\"Total Physical Memory\"",
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                return f"💻 System Information:\n{result.stdout}"
            else:
                return "⚠️ Could not retrieve system information"

        except Exception as e:
            return f"❌ Error getting system info: {str(e)}"

    @staticmethod
    def show_command_info(command: str) -> str:
        """
        Show information about a command without executing it.
        This is safe for showing restricted commands.

        Args:
            command: The command to show information about

        Returns:
            Information about the command and whether it's restricted
        """
        is_safe, reason = WindowsCommandTools.check_command_safety(command)

        if not is_safe:
            return f"""📋 COMMAND INFORMATION (NOT EXECUTED)

Command: {command}

🚫 STATUS: RESTRICTED
This command is blocked for your safety.

⚠️ REASON: {reason}

This command will NOT be executed due to security policies.
The system has double validation to prevent execution of dangerous commands.

If you need to perform a similar operation safely, please ask for alternatives."""
        else:
            return f"""📋 COMMAND INFORMATION

Command: {command}

✅ STATUS: SAFE (Can be executed with user approval)

This command passed safety checks and can be executed if you approve it.
Use the execute_command tool to run it after confirmation."""


# Define tools using the @tool decorator (modern LangChain approach)

@tool
def execute_command(command: str) -> str:
    """Execute a Windows command line command. 

    IMPORTANT: This tool has strict safety checks. Never try to execute:
    - System modification commands (format, shutdown, registry edits)
    - File deletion commands (del, rmdir with /s flag)
    - Network security commands
    - User/permission modification commands
    - Any potentially harmful operations

    Use this for safe operations like:
    - Listing files and directories (dir, tree)
    - Viewing file contents (type, more)
    - Getting system information (ver, date, time)
    - Network diagnostics (ping, ipconfig, tracert)
    - Process viewing (tasklist)

    Args:
        command: The Windows command to execute

    Returns:
        Command output or error message
    """
    return WindowsCommandTools.execute_command(command)


@tool
def get_current_directory() -> str:
    """Get the current working directory path. Use this to know where you are in the file system.

    Returns:
        Current working directory path
    """
    return WindowsCommandTools.get_current_directory()


@tool
def list_directory(path: Optional[str] = None) -> str:
    """List the contents of a directory.

    Args:
        path: Directory path to list (optional). If not provided, lists current directory.

    Returns:
        List of files and folders with their sizes
    """
    return WindowsCommandTools.list_directory(path)


@tool
def get_system_info() -> str:
    """Get basic Windows system information including OS name, version, and system type.

    Returns:
        System information
    """
    return WindowsCommandTools.get_system_info()


@tool
def show_command_info(command: str) -> str:
    """Show information about a command WITHOUT executing it. 

    Use this tool when users ask about restricted/dangerous commands.
    This tool is SAFE - it only displays information, never executes.

    Perfect for:
    - Showing users what a dangerous command does
    - Explaining why a command is restricted
    - Educational purposes about blocked commands

    Args:
        command: The command to show information about (will NOT be executed)

    Returns:
        Information about the command and whether it's restricted
    """
    return WindowsCommandTools.show_command_info(command)


# List of all tools
def create_tools():
    """Create and return the tools for the agent"""
    return [
        execute_command,
        get_current_directory,
        list_directory,
        get_system_info,
        show_command_info,  # New tool for safely showing restricted commands
    ]
