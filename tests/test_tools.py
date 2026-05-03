"""Tests for tools/builtin/*.py"""
import pytest


@pytest.fixture(autouse=True)
def patch_tools_settings(monkeypatch, tmp_path):
    """Patch settings so file/command tools use temp dirs and a safe allowlist."""
    import core.config as cfg

    tools_base = tmp_path / "tools_base"
    tools_base.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(cfg.settings, "tools_base_dir", str(tools_base))
    monkeypatch.setattr(cfg.settings, "tools_command_allowlist", "ls,pwd,date,echo")


# ---------------------------------------------------------------------------
# TimeTool
# ---------------------------------------------------------------------------

def test_time_tool_returns_string():
    """GetCurrentTimeTool.run() should return a non-empty string containing the date."""
    from tools.builtin.time_tool import GetCurrentTimeTool
    result = GetCurrentTimeTool().run()
    assert isinstance(result, str)
    assert len(result) > 0
    # Format is YYYY-MM-DD HH:MM:SS — check it has at least one dash and colon
    assert "-" in result
    assert ":" in result


# ---------------------------------------------------------------------------
# FileTool
# ---------------------------------------------------------------------------

def test_file_tool_blocks_traversal():
    """ReadFileTool should deny paths that escape the base directory."""
    from tools.builtin.file_tool import ReadFileTool
    result = ReadFileTool().run(path="../../etc/passwd")
    assert "Access denied" in result


# ---------------------------------------------------------------------------
# CommandTool
# ---------------------------------------------------------------------------

def test_command_tool_blocks_unknown():
    """RunCommandTool should refuse commands not on the allowlist."""
    from tools.builtin.command_tool import RunCommandTool
    result = RunCommandTool().run(command="rm -rf /")
    assert "not allowed" in result


def test_command_tool_blocks_operators():
    """RunCommandTool should refuse commands that contain shell operators."""
    from tools.builtin.command_tool import RunCommandTool
    result = RunCommandTool().run(command="ls | grep foo")
    assert "not allowed" in result


def test_command_tool_allows_date():
    """RunCommandTool should successfully run 'date' (on allowlist)."""
    from tools.builtin.command_tool import RunCommandTool
    result = RunCommandTool().run(command="date")
    assert result.strip() != ""
    assert result != "(no output)"
