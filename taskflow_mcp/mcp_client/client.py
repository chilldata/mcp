import asyncio
from fastmcp import Client
from fastmcp.exceptions import ToolError
import json

# 클라이언트 객체 생성 
client = Client("mcp_server/server.py")

async def main():
    async with client: # 서버 연결 및 해제 
        print(f"Client connected: {client.is_connected()}")

        try:
            task_result = await client.call_tool("get_tasks")
            content = task_result.content[0].text
            content_list = json.loads(content)
            print(content_list)

        except ToolError as e:
            print(f"Tool failed: {e}" )

        # try:
        #     upload_tasks = await client.call_tool("upload_tasks", {"title": "AI agent 공부하기"})
        #     content = upload_tasks.content[0].text
        #     content_dict = json.loads(content)
        #     print(content_dict)

        # except ToolError as e:
        #             print(f"Tool failed: {e}" )

        try:
            complete_tasks = await client.call_tool("complete_tasks", {"task_id": 10})
            content = complete_tasks.content[0].text
            content_dict = json.loads(content)
            print(content_dict)
    
        except ToolError as e:
                    print(f"Tool failed: {e}" )


# 클라이언트 비동기 작업 실행 
asyncio.run(main())