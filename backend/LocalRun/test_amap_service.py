from ..app.services.amap_service import get_amap_mcp_tool

def test_amap_mcp_tool():
    tool = get_amap_mcp_tool()
    assert tool is not None
    print("✅ MCP工具获取成功")


test_amap_mcp_tool()