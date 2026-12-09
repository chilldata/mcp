from fastmcp import FastMCP

mcp = FastMCP("My MCP Server")

# MCP 서버의 도구로 등록하는 데코레이터. 
@mcp.tool # 추후에 도구로 불러오면 함수가 실행된다. 
def greet(name: str) -> str:
    return f"Hello, {name}!" # AI가 이름을 넘겨주면 인사말을 만들어 돌려줌 

if __name__ == "__main__":
    mcp.run() # 파일 직접 실행할때만 서버 실행 