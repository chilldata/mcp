# FastMCP Making Server

FastMCP로 계산 도구를 제공하는 MCP 서버를 직접 구현해 보는 실습 프로젝트입니다.

## 현재 구현

- 서버 이름: `calculator`
- 도구 이름: `multiiply` — 현재 코드에 등록된 이름을 그대로 사용합니다.
- 입력: `a: float`, `b: float`
- 반환: 두 수를 곱한 값
- `server.py`를 직접 실행하면 `mcp.run()`으로 stdio 서버를 시작합니다.

## 실행 방법

Python 3.11 이상과 uv가 필요합니다. `fastmcp_making_server/` 폴더에서 실행합니다.

```powershell
uv sync --locked
uv run python server.py
```

stdio 서버는 MCP 클라이언트에 연결해 사용합니다. MCP Inspector로 확인하려면 Node.js/npm을 준비한 뒤 다음 명령을 사용합니다.

```powershell
uv run fastmcp dev inspector .\server.py
```

Tools에서 `multiiply`를 선택하고 `a`, `b` 값을 입력합니다. `a=6`, `b=7`의 반환값은 `42`입니다. 외부 AI 모델과 API 키 없이 도구를 호출할 수 있습니다.

## 프로젝트 구조

```text
fastmcp_making_server/
├── README.md
├── server.py
├── pyproject.toml
├── uv.lock
└── src/fastmcp_making_server/__init__.py
```

`src/fastmcp_making_server/__init__.py`는 프로젝트 생성 시 포함된 기본 진입점입니다. 실제 MCP 서버는 `server.py`에 있습니다.

## 확인 기록

2026-12-09 FastMCP 클라이언트로 `multiiply` 도구 등록과 호출을 확인했으며, `6 × 7 = 42` 응답을 검증했습니다.

[상위 MCP 프로젝트 목록](../README.md)
