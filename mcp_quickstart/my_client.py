import asyncio
from fastmcp import Client

client = Client("my_server.py") # 📍변경  

async def call_tool(name: str):
    async with client: # 비동기 클라이언트 세션을 연다.
        result = await client.call_tool("greet", {"name": name}) # 서버에 등록된 greet 도구에 인자를 넘김 
        print(result)

if __name__ == "__main__":
    asyncio.run(call_tool("JUNGHEE"))