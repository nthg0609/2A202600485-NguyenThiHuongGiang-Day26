import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def tax_agent_run():
    # Cấu hình kết nối tới MCP server cục bộ
    server_params = StdioServerParameters(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-filesystem", "./tax_documents"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Lấy danh sách các tools (đọc file, liệt kê thư mục) mà server cung cấp
            tools = await session.list_tools()
            print("Tools có sẵn từ MCP Server:", [tool.name for tool in tools.tools])
            
            # Gọi tool đọc file trực tiếp từ Tax Agent
            result = await session.call_tool(
                "read_file", 
                arguments={"path": "./tax_documents/thue_tncn_2026.txt"}
            )
            print("Nội dung tài liệu:", result.content)

# Chạy test Tax Agent
asyncio.run(tax_agent_run())