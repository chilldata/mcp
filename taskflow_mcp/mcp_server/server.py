from fastmcp import FastMCP
import requests

mcp = FastMCP("Taskflow MCP Server")

@mcp.tool
def get_tasks():
    url = "http://localhost:8000/tasks"
    response = requests.get(url)
    response_json = response.json()
    return response_json

@mcp.tool
def upload_tasks(title: str):
    url = "http://localhost:8000/tasks"
    payload = {
        "title" : title
    }
    response = requests.post(url, json=payload)
    response_json = response.json()
    return response_json

@mcp.tool
def complete_tasks(task_id: int):
    url = f"http://localhost:8000/tasks/{task_id}/complete"
    response = requests.patch(url)
    response_json = response.json()
    return response_json