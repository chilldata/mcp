# MCP Projects

AI의 도움 없이 여러 MCP(Model Context Protocol)를 직접 구현해 보는 개인 학습 저장소입니다. 프로젝트마다 별도 폴더를 만들고, 직접 구현하며 익힌 개념과 실행 방법, 문제 해결 과정을 README에 기록합니다.

## 프로젝트 목록

| 프로젝트 | 내용 | 상태 |
| --- | --- | --- |
| [mcp_quickstart](./mcp_quickstart/README.md) | AI 도움 없이 MCP 기본 연결과 도구 호출을 직접 구현하는 첫 번째 프로젝트 | greet 도구 호출 확인 |
| [fastmcp_making_server](./fastmcp_making_server/README.md) | FastMCP 계산 도구 서버 구현 실습 | multiiply 도구 호출 확인 |
| [taskflow_mcp](./taskflow_mcp/README.md) | 할 일 관리 UI·REST API와 MCP 서버 연결 실습 | 대화형 CLI 및 조회·추가·완료 MCP 도구 구현 |

## 폴더 구조

```text
mcp/
├── README.md
├── mcp_quickstart/             # MCP 기본 연결과 greet 도구 호출
├── fastmcp_making_server/       # multiiply 계산 도구 서버
└── taskflow_mcp/               # 할 일 관리 웹 서비스와 MCP 연동
    ├── README.md
    ├── backend/               # FastAPI
    ├── frontend/              # React + Vite
    ├── mcp_server/             # 조회·추가·완료 도구와 오류 처리
    ├── mcp_client/             # 대화형 CLI
    ├── db/                    # PostgreSQL 스키마와 초기 데이터
    └── docs/images/            # UI 캡처와 CLI GIF
```

프로젝트별 README와 구현 코드를 각 폴더에서 함께 관리합니다. 이후 MCP 프로젝트마다 저장소 루트에 별도 폴더를 추가합니다.

## 프로젝트 UI

### TaskFlow MCP

![TaskFlow 할 일 관리 UI](./taskflow_mcp/docs/images/taskflow-ui.png)

할 일 통계, 입력창, 완료 상태를 확인할 수 있는 실제 실행 화면입니다. 현재 MCP 서버에서 `get_tasks`로 목록을 조회하고, `upload_tasks`로 추가하고, `complete_tasks`로 완료 처리할 수 있습니다.

#### 대화형 CLI

![TaskFlow MCP CLI 실행 데모](./taskflow_mcp/docs/images/taskflow-cli.gif)

실제 CLI의 입력·출력을 기록한 GIF입니다. MCP 서버 연결, 목록 조회, 잘못된 메뉴·ID 입력 처리, 정상 종료를 보여 줍니다.

`taskflow_mcp/`에서 `uv run python .\mcp_client\client.py`로 실행합니다.

[TaskFlow 구현 현황과 실행 방법](./taskflow_mcp/README.md)

## 새 프로젝트 추가

1. 저장소 루트에 프로젝트 이름으로 폴더를 만듭니다. 예: `mcp_example/`.
2. 해당 폴더에 `README.md`를 만들고 목적, 현재 상태, 주요 기능을 적습니다.
3. 구현 후에는 필요한 환경 변수 이름, 설치 및 실행 방법, 확인 결과를 추가합니다.
4. 위 프로젝트 목록에 상대 경로 링크를 추가합니다.

실제 구현과 실행 확인을 마친 내용만 완료된 기능으로 기록합니다. API 키, 토큰, 비밀번호, `.env` 파일과 개인 인증 정보는 업로드하지 않습니다.
