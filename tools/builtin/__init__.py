from tools.registry import register
from tools.builtin.time_tool import GetCurrentTimeTool
from tools.builtin.file_tool import ReadFileTool
from tools.builtin.command_tool import RunCommandTool

register(GetCurrentTimeTool())
register(ReadFileTool())
register(RunCommandTool())
