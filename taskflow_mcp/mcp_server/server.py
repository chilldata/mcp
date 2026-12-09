from fastmcp import FastMCP
import requests

mcp = FastMCP("Taskflow MCP Server")

@mcp.tool
def get_tasks():
    response = requests.get("http://localhost:8000/tasks")
    response_json = response.json()
    return response_json