import asyncio
from fastmcp import Client
from fastmcp.exceptions import ToolError
import json

# 클라이언트 객체 생성 
client = Client("mcp_server/server.py")

async def main():
    async with client: # 서버 연결 및 해제 
        print(f"Client connected: {client.is_connected()}")

        while True:
            print("\n========== TaskFlow MCP ==========")
            print("1. 할 일 조회")
            print("2. 할 일 추가")
            print("3. 할 일 완료")
            print("0. 종료")

            choice = await asyncio.to_thread(input, "메뉴 선택: ")

            print(f"선택한 메뉴: {choice}")

            if choice=="1":
                try:
                    task_result = await client.call_tool("get_tasks")
                    content = task_result.content[0].text
                    content_list = json.loads(content)
                    print(content_list)

                except ToolError as e:
                    print(f"Tool failed: {e}" )

            elif choice=="2":
                title = await asyncio.to_thread(input, "할 일 제목: ")
                try:
                    upload_tasks = await client.call_tool("upload_tasks", {"title": title})
                    content = upload_tasks.content[0].text
                    content_dict = json.loads(content)
                    print(content_dict)

                except ToolError as e:
                            print(f"Tool failed: {e}" )

            elif choice=="3":
                try:
                    task_id = int(
                            await asyncio.to_thread(input, "할 일 ID: ")
                        )
                    complete_tasks = await client.call_tool("complete_tasks", {"task_id": task_id})
                    content = complete_tasks.content[0].text
                    content_dict = json.loads(content)
                    print(content_dict)

                except ValueError:
                    print("정수를 입력해주세요.")
            
                except ToolError as e:
                    print(f"Tool failed: {e}" )

            # 프로그램 종료
            elif choice == "0":
                print("프로그램을 종료합니다.")
                break

            # 잘못된 메뉴 입력
            else:
                print("잘못된 메뉴입니다.")


# 클라이언트 비동기 작업 실행 
asyncio.run(main())