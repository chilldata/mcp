# MCP Quickstart

AI의 도움 없이 여러 MCP(Model Context Protocol)를 직접 구현해 보는 `mcp` 저장소의 첫 번째 실습 프로젝트입니다. MCP 서버와 클라이언트를 직접 구현하며 기본 연결과 도구 호출 원리를 익히고 학습 과정을 기록합니다.

## 현재 상태

FastMCP 서버에 `greet` 도구를 등록하고, 비동기 클라이언트에서 stdio로 연결해 호출하는 기본 실습을 구현했습니다.

- `my_server.py`: 이름을 받아 인사말을 반환하는 `greet` 도구를 제공하는 MCP 서버
- `my_client.py`: 서버를 실행하고 `greet` 도구에 `JUNGHEE`를 전달하는 클라이언트
- `pyproject.toml`, `uv.lock`: Python 의존성과 잠금 파일
- `src/mcp_quickstart/__init__.py`: 프로젝트 생성 시 포함된 기본 진입점

## 실행 방법

Python 3.11 이상과 uv가 필요합니다. `mcp_quickstart` 폴더에서 실행합니다.

```powershell
uv sync --locked
.\.venv\Scripts\python.exe my_client.py
```

클라이언트가 MCP 서버를 하위 프로세스로 실행하므로 서버를 별도로 실행할 필요는 없습니다. 반환 결과의 `data` 값이 `Hello, JUNGHEE!`, `is_error` 값이 `False`인지 확인합니다. 현재 예제는 외부 AI 모델이나 API 키 없이 실행됩니다.

2026-12-09 Windows / Python 3.11 / FastMCP 4.2.7 환경에서 도구 호출과 응답 반환을 확인했습니다.

## 정리할 내용

- 실습 목적과 개발 환경
- MCP 서버와 클라이언트의 기본 연결
- 도구 목록 조회와 도구 호출 실습
- 실행 방법, 확인 결과, 문제 해결 기록

구현을 추가할 때 실제 사용한 환경과 확인한 실행 절차를 이 문서에 함께 기록합니다.

## 저장소 구성

이 프로젝트는 `mcp` 저장소의 `mcp_quickstart/` 폴더에서 관리합니다. 다른 MCP 프로젝트는 같은 저장소에 별도 폴더로 추가합니다.

[전체 프로젝트 안내](../README.md)
