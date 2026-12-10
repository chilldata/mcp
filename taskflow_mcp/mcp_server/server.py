from fastmcp import FastMCP
import requests
from fastmcp.exceptions import ToolError

# 서버 객체 생성
mcp = FastMCP("Taskflow MCP Server")

# 서버 기능 등록 
@mcp.tool
def get_tasks():
    url = "http://localhost:8000/tasks"
    try: 
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        response_json = response.json()
        return response_json
    except requests.exceptions.RequestException as e:
        raise ToolError(str(e))

@mcp.tool
def upload_tasks(title: str):
    url = "http://localhost:8000/tasks"
    payload = {
        "title" : title
    }
    try:
        response = requests.post(url, json=payload, timeout=5)
        response.raise_for_status()
        response_json = response.json()
        return response_json
    except requests.exceptions.RequestException as e:
            raise ToolError(str(e))

@mcp.tool
def complete_tasks(task_id: int):
    url = f"http://localhost:8000/tasks/{task_id}/complete"
    
    try: 
        response = requests.patch(url, timeout=5)
        response.raise_for_status()
        response_json = response.json()
        return response_json
    except requests.exceptions.RequestException as e:
            raise ToolError(str(e))

# 서버 실제 실행 
if __name__ == "__main__":
    mcp.run()