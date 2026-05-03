import subprocess
from tools.base import Tool
from core.config import settings


class RunCommandTool(Tool):
    name = "run_command"
    description = "Runs a shell command from a pre-approved allowlist. Returns stdout or stderr."
    parameters = {
        "type": "object",
        "properties": {
            "command": {"type": "string", "description": "The command to run (no pipes or redirects)"},
        },
        "required": ["command"],
    }

    def run(self, command: str, **kwargs) -> str:
        allowlist = [c.strip() for c in settings.tools_command_allowlist.split(",")]
        base_cmd = command.strip().split()[0]

        if base_cmd not in allowlist:
            return f"Command '{base_cmd}' is not allowed. Allowed: {allowlist}"

        # Reject shell operators for safety
        for char in ("|", ";", "&", ">", "<", "`", "$"):
            if char in command:
                return f"Shell operators are not allowed in commands."

        try:
            result = subprocess.run(
                command.split(),
                capture_output=True,
                text=True,
                timeout=10,
            )
            return result.stdout or result.stderr or "(no output)"
        except subprocess.TimeoutExpired:
            return "Command timed out after 10 seconds."
        except Exception as e:
            return f"Execution error: {e}"
