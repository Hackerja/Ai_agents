import sys

servers = {
            "orders": {
                "transport": "stdio",
                "command": sys.executable,
                "args": ["-m", "mcp_tools.mcp_tool_interferace"],
            },
        
        
            "product": {
                'transport': "stdio",
                'command': sys.executable,
                "args": ["-m", "mcp_tools.products"]
            }
        }
