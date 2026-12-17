from ollama import chat
from ollama import ChatResponse
import asyncio
from pathlib import Path
from fastmcp import Client

# 실행 위치(cwd)와 무관하게 프로젝트 루트의 mcp_server/server.py 를 가리킨다.
SERVER_PATH = Path(__file__).resolve().parent.parent / "mcp_server" / "server.py"
client = Client(SERVER_PATH)

# 최종 답변 형식 지시 (이모지 금지, 간결한 마크다운)
SYSTEM_PROMPT = (
    "너는 할 일 관리 도우미다. 도구 실행 결과를 바탕으로 한국어로 간결하게 답한다. "
    "이모지와 이모티콘은 절대 사용하지 않는다. "
    "완료 여부는 '완료' 또는 '미완료' 같은 글자로 표시한다. "
    "할 일 목록은 ID, 제목, 상태, 생성일 네 열의 마크다운 표로 정리하고, "
    "생성일은 시간을 빼고 날짜만(예: 2026-12-17) 쓴다. "
    "불필요한 인사말은 붙이지 않는다."
)

async def run_agent(message: str) -> str:
    # 사용자 입력과 관련된 메세지 변수 
    messages = [{
        "role" : "user",
        "content" : message
    }]

     # MCP Server 연결 및 자동 연결 해제
    async with client:
        # MCP Server에 등록된 Tool 목록 조회
        mcp_tools = await client.list_tools()

        # MCP Tool 명세를 Ollama Tool 명세로 변환
        tools = []
        for tool in mcp_tools:
            tools.append({
                "type": "function",
                "function" : {
                    "name" : tool.name,
                    "description": tool.description or "",
                    "parameters" : tool.input_schema
                }
            })

        # 첫번째 LLM 호출
        # 사용자 요청에 적합한 Tool을 선택하도록 요청 
        response: ChatResponse = chat(
            model='qwen3.5:4b',
            messages=messages,
            tools = tools
        )

        # LLM이 선택한 tool 이름과 argument 추출 
        tool_name = response.message.tool_calls[0].function.name
        arguments = response.message.tool_calls[0].function.arguments

        # LLM의 Tool 실행 요청을 대화이력에 추가 
        messages.append(response.message)

        #  MCP Client를 통해 선택된 Tool 실행
        task_result = await client.call_tool(tool_name, arguments)

        # Tool 실행 결과에서 텍스트 추출
        content_text = task_result.content[0].text

        # 실제 Tool 실행 결과를 대화 이력에 추가
        messages.append({
            "role": "tool", 
            "tool_name": tool_name, 
            "content": str(content_text)
        })

        # 두번째 LLM 호출
        # 최종 답변 생성 
        # 답변 형식을 지시하는 system 메시지를 맨 앞에 추가
        messages.insert(0, {"role": "system", "content": SYSTEM_PROMPT})
        final_response = chat(model="qwen3.5:4b", messages=messages, think=True)

        return final_response.message.content

if __name__ == "__main__":
    answer = asyncio.run(run_agent("할 일 목록을 보여줘"))
    print(answer)

