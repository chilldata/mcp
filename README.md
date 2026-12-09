# MCP Projects

AI의 도움 없이 여러 MCP(Model Context Protocol)를 직접 구현해 보는 개인 학습 저장소입니다. 프로젝트마다 별도 폴더를 만들고, 직접 구현하며 익힌 개념과 실행 방법, 문제 해결 과정을 README에 기록합니다.

## 프로젝트 목록

| 프로젝트 | 내용 | 상태 |
| --- | --- | --- |
| [mcp_quickstart](./mcp_quickstart/README.md) | AI 도움 없이 MCP 기본 연결과 도구 호출을 직접 구현하는 첫 번째 프로젝트 | greet 도구 호출 확인 |

## 폴더 구조

```text
mcp/
├── README.md
└── mcp_quickstart/
    ├── README.md
    ├── my_server.py
    ├── my_client.py
    ├── pyproject.toml
    ├── uv.lock
    └── src/
```

프로젝트별 README와 구현 코드를 각 폴더에서 함께 관리합니다. 이후 MCP 프로젝트마다 저장소 루트에 별도 폴더를 추가합니다.

## 새 프로젝트 추가

1. 저장소 루트에 프로젝트 이름으로 폴더를 만듭니다. 예: `mcp_example/`.
2. 해당 폴더에 `README.md`를 만들고 목적, 현재 상태, 주요 기능을 적습니다.
3. 구현 후에는 필요한 환경 변수 이름, 설치 및 실행 방법, 확인 결과를 추가합니다.
4. 위 프로젝트 목록에 상대 경로 링크를 추가합니다.

실제 구현과 실행 확인을 마친 내용만 완료된 기능으로 기록합니다. API 키, 토큰, 비밀번호, `.env` 파일과 개인 인증 정보는 업로드하지 않습니다.
