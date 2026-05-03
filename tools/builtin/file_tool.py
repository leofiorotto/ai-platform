from pathlib import Path
from tools.base import Tool
from core.config import settings


class ReadFileTool(Tool):
    name = "read_file"
    description = "Reads the contents of a file. Only files inside the allowed base directory are accessible."
    parameters = {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Relative path to the file"},
        },
        "required": ["path"],
    }

    def run(self, path: str, **kwargs) -> str:
        base = Path(settings.tools_base_dir).resolve()
        target = (base / path).resolve()

        # Prevent path traversal outside the allowed directory
        if not str(target).startswith(str(base)):
            return f"Access denied: '{path}' is outside the allowed directory."
        if not target.exists():
            return f"File not found: '{path}'"
        if not target.is_file():
            return f"'{path}' is not a file."

        return target.read_text(encoding="utf-8", errors="replace")
