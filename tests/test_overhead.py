"""keelyard must stay cheaper than it saves: the default MCP tool list has a hard token budget."""

import json

from keelyard import mcp_server

CORE_BUDGET = 1850  # chars/4 of the tool list an agent receives (bench/overhead.py); raise only with a measured reason


def _tokens(selection):
    names = mcp_server.configure_tools(selection)
    tools = mcp_server.mcp._tool_manager._tools
    sent = [{"name": t.name, "description": t.description, "inputSchema": t.parameters} for t in tools.values()]
    return names, round(len(json.dumps(sent, separators=(",", ":"))) / 4)


def test_core_tool_list_fits_the_budget():
    try:
        names, core = _tokens("core")
        assert len(names) <= 14
        assert core <= CORE_BUDGET, f"core MCP schemas are {core} tokens (budget {CORE_BUDGET})"
    finally:
        mcp_server.configure_tools("core")


def test_work_state_action_text_matches_its_enum():
    mcp_server.configure_tools("core")
    tool = mcp_server.mcp._tool_manager._tools["work_state"]
    action = tool.parameters["properties"]["action"]
    allowed = set(action.get("enum") or [x for a in action.get("anyOf", []) for x in a.get("enum", [])])
    if allowed:
        for word in ("record",):
            assert word not in allowed
        for word in allowed:
            assert word in action.get("description", "") or word in tool.description
