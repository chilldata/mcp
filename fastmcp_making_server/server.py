from fastmcp import FastMCP

mcp = FastMCP(name="calculator")

@mcp.tool
def multiiply(a: float, b: float) -> float:
    return a * b

if __name__ == "__main__":
    mcp.run()