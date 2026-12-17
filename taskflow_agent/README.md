# TaskFlow Agent

[TaskFlow MCP](../taskflow_mcp/README.md)(대화형 CLI 버전)를 **자연어 기반 할 일 관리 Agent 서비스**로 확장하는 프로젝트입니다.

웹 채팅창에 자연어로 요청하면 AI Agent가 MCP 도구(`get_tasks`, `upload_tasks`, `complete_tasks`)를 골라 실행하고, 그 결과로 할 일을 조회·추가·완료합니다.

## 데모

응답을 기다리는 구간(약 30~80초)은 GIF에서 생략했습니다.

### 할 일 목록 조회

![할 일 목록 조회](docs/images/taskflow-agent-list.gif)

"할 일 목록 보여줘" → Agent가 `get_tasks`를 실행하고 결과를 표로 정리합니다.

### 할 일 추가

![할 일 추가](docs/images/taskflow-agent-add.gif)

"오늘 할 일에 운동하기 추가해줘" → Agent가 `upload_tasks(title="운동하기")`를 실행하고, 왼쪽 목록이 자동으로 갱신됩니다.

### 할 일 완료

![할 일 완료](docs/images/taskflow-agent-complete.gif)

"4번 할 일 완료해줘" → Agent가 `complete_tasks(task_id=4)`를 실행합니다. 완료할 때는 이처럼 **할 일 번호(ID)** 를 함께 말해야 합니다.

- **Frontend**: React 18 + Vite (`http://localhost:5173`) — 왼쪽 할 일 관리, 오른쪽 AI 채팅
- **Backend**: Python 3.11 + FastAPI (`http://localhost:8000`) — 기존 REST API + Agent 연동 API
- **Database**: PostgreSQL 16 (Docker Compose, 호스트 포트 `5434`)
- **MCP**: FastMCP 서버(`mcp_server/`)와 클라이언트(`mcp_client/`)
- **LLM**: Ollama 로컬 모델 `qwen3.5:4b` (Tool Calling)

API 상세 명세는 [docs/api_spec.md](docs/api_spec.md)를 참고하세요.

## CLI 버전과의 차이

| 구분 | [taskflow_mcp](../taskflow_mcp/README.md) (CLI 버전) | taskflow_agent (이 프로젝트) |
| --- | --- | --- |
| 사용 방식 | 터미널 메뉴에서 번호를 골라 MCP 도구 호출 | 웹 채팅창에 자연어로 요청 |
| 웹 UI | 할 일 관리 화면 | 할 일 관리 화면 + 오른쪽 AI 채팅 패널 |
| REST API | `/tasks` 3종 | `/tasks` 3종 + `POST /agent/chat` |
| DB 컨테이너 / 포트 | `taskflow-db` / `5433` | `taskflow-agent-db` / `5434` |

DB 컨테이너와 데이터 볼륨이 분리되어 있어 두 프로젝트의 데이터는 서로 섞이지 않습니다. 백엔드(`8000`)와 프론트엔드(`5173`)는 같은 포트를 쓰므로 **한 번에 한 프로젝트만** 실행하세요.

## 현재 구현 단계

| 영역 | 현재 상태 |
| --- | --- |
| 웹 UI | 할 일 조회·추가·완료, 통계 및 오류 표시 (CLI 버전과 동일) |
| AI 채팅 UI | 오른쪽 채팅 패널, 응답 대기·오류 표시, Agent 응답 마크다운(표·목록) 렌더링, Agent 성공 후 할 일 목록 자동 갱신 |
| REST API | `GET /tasks`, `POST /tasks`, `PATCH /tasks/{task_id}/complete` (CLI 버전과 동일) |
| Agent 연동 API | `POST /agent/chat` 구현. `agent/agent.py`의 `run_agent`가 없으면 503 반환 |
| MCP 서버·클라이언트 | CLI 버전의 코드를 그대로 가져옴 |
| AI Agent | **구현 완료** — `agent/agent.py`에서 Ollama + FastMCP Client로 도구 선택·실행·응답 생성 |

### 직접 구현한 영역

MCP와 AI Agent 학습을 위해 다음은 직접 구현했습니다.

- `agent/agent.py`의 `run_agent`
- Ollama LLM 연동과 Tool Calling
- MCP 도구 정보와 입력 스키마를 Ollama 도구 형식으로 변환해 전달
- 도구 실행 결과를 대화 이력에 넣어 최종 응답 생성

---

## 1. 프로젝트 구조

```text
taskflow_agent/
├── docker-compose.yml          # PostgreSQL 컨테이너 (taskflow-agent-db)
├── .env.example                # 환경변수 예시
├── pyproject.toml / uv.lock    # MCP·Agent용 Python 의존성 (FastMCP, Ollama, requests)
├── db/init/01_schema_and_seed.sql
├── backend/
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # REST API + POST /agent/chat
│       ├── schemas.py          # 요청·응답 모델
│       ├── config.py           # 환경변수 (AGENT_TIMEOUT_SECONDS 포함)
│       └── agent_bridge.py     # agent/agent.py의 run_agent를 찾아 연결
├── frontend/
│   └── src/
│       ├── App.jsx             # 2단 레이아웃 (할 일 관리 + 채팅)
│       ├── ChatPanel.jsx       # AI 채팅 패널
│       └── api.js              # REST API · /agent/chat 호출
├── mcp_server/server.py        # get_tasks · upload_tasks · complete_tasks
├── mcp_client/client.py        # 대화형 CLI (CLI 버전과 동일)
├── agent/agent.py              # AI Agent (run_agent)
└── docs/
    ├── api_spec.md             # REST API 명세서
    └── images/                 # 조회·추가·완료 데모 GIF
```

---

## 2. 사전 준비

| 도구 | 확인 명령 | 비고 |
|------|-----------|------|
| Docker Desktop | `docker info` | **실행 중**이어야 함 |
| Python 3.11+ | `python --version` | |
| Node.js 18+ | `node --version` | npm 포함 |
| Ollama | `ollama list` | 실행 중이어야 하며 `qwen3.5:4b` 모델 필요 (`ollama pull qwen3.5:4b`) |

아래 명령은 모두 **Windows PowerShell** 기준이며, `taskflow_agent/`에서 시작합니다.

---

## 3. 환경변수 설정

### 3-1. 루트 `.env` (DB + 백엔드 공용)

```powershell
Copy-Item .env.example .env
```

| 변수 | 기본값 | 사용처 | 설명 |
|------|--------|--------|------|
| `POSTGRES_USER` | `taskflow` | Docker | DB 사용자 |
| `POSTGRES_PASSWORD` | `taskflow` | Docker | DB 비밀번호 |
| `POSTGRES_DB` | `taskflow` | Docker | DB 이름 |
| `POSTGRES_PORT` | `5434` | Docker | 호스트에 노출할 포트 (CLI 버전의 5433과 겹치지 않게 함) |
| `DATABASE_URL` | `postgresql://taskflow:taskflow@localhost:5434/taskflow` | Backend | 백엔드가 접속할 DB 주소 |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Backend | 허용할 프론트엔드 Origin (쉼표 구분) |
| `AGENT_TIMEOUT_SECONDS` | `60` | Backend | `run_agent` 응답을 기다리는 최대 시간(초). 초과 시 504. 로컬 LLM 응답이 30~80초 걸릴 수 있어 `180` 정도를 권장 |

> `POSTGRES_*` 값을 바꾸면 `DATABASE_URL`도 같은 값으로 맞춰야 합니다.

### 3-2. `frontend/.env`

```powershell
Copy-Item frontend\.env.example frontend\.env
```

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `VITE_API_BASE_URL` | `http://localhost:8000` | 백엔드 API 주소 |

> **LLM API Key를 프론트엔드 `.env`에 넣지 마세요.** `VITE_`로 시작하는 값은 빌드 결과물에 포함되어 브라우저에 그대로 노출됩니다. Agent에 필요한 키는 백엔드 쪽(루트 `.env` 등)에서만 다룹니다.

---

## 4. 실행 방법

### 4-1. Docker Desktop 실행

시작 메뉴에서 Docker Desktop을 실행하고, `docker info`가 오류 없이 출력될 때까지 기다립니다.

```powershell
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
```

### 4-2. 데이터베이스

```powershell
docker compose up -d --wait
```

- 최초 실행 시 `tasks` 테이블과 **초기 할 일 5건**이 생성됩니다.
- 데이터는 이 프로젝트 전용 Docker 볼륨에 저장되어 재시작해도 유지됩니다.
- 초기화: `docker compose down -v` 후 다시 `up`

### 4-3. 백엔드 (터미널 1)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

- Swagger UI: <http://localhost:8000/docs> — `agent` 태그에서 `POST /agent/chat`을 직접 호출할 수 있습니다.

### 4-4. 프론트엔드 (터미널 2)

```powershell
cd frontend
npm install
npm run dev
```

브라우저에서 <http://localhost:5173>에 접속합니다.

### 4-5. 실행 순서 요약

```powershell
# 0) 최초 1회
Copy-Item .env.example .env
Copy-Item frontend\.env.example frontend\.env

# 1) DB (Docker Desktop 실행 후)
docker compose up -d --wait

# 2) Backend (터미널 1)
cd backend; .\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000

# 3) Frontend (터미널 2)
cd frontend; npm run dev
```

---

## 5. 화면 구성

| 영역 | 기능 |
| --- | --- |
| 왼쪽: 할 일 관리 | 목록 조회, 추가, 완료 처리, 전체·완료·남은 일 통계, 로딩·오류 표시 |
| 오른쪽: AI 채팅 | 자연어 입력(`Enter` 전송, `Shift+Enter` 줄바꿈), 예시 문구, 사용자·Agent 말풍선, 응답 대기 표시, 오류 말풍선 |

- Agent 응답이 성공하면 `GET /tasks`로 왼쪽 할 일 목록을 자동으로 다시 불러옵니다.
- 화면 폭이 960px보다 좁으면 채팅 패널이 할 일 화면 아래로 이동합니다.
- Agent 응답은 마크다운으로 렌더링되어 표·굵게·목록이 그대로 보입니다. (`react-markdown` + `remark-gfm`)
- `agent/agent.py`가 없으면 채팅을 보낼 때 "AI Agent가 아직 연동되지 않았습니다…"라는 오류 말풍선이 표시됩니다.

---

## 6. API 요약

| Method | Endpoint | 설명 | 성공 코드 |
|--------|----------|------|-----------|
| `GET` | `/tasks` | 전체 할 일 조회 | 200 |
| `POST` | `/tasks` | 새로운 할 일 추가 | 201 |
| `PATCH` | `/tasks/{task_id}/complete` | 특정 할 일 완료 처리 | 200 |
| `POST` | `/agent/chat` | 자연어 요청을 AI Agent에 전달 | 200 |

---

## 7. AI Agent 연동

웹 채팅 → 백엔드 → Agent 흐름은 다음과 같습니다. 백엔드는 메시지를 그대로 전달하고 반환값을 그대로 응답할 뿐, Agent 동작을 흉내 내거나 기존 REST API를 대신 호출하지 않습니다.

```text
ChatPanel (React) ── POST /agent/chat {"message"} ──▶ FastAPI agent_chat
                                                        │ load_run_agent()  (backend/app/agent_bridge.py)
                                                        ▼
                                              agent/agent.py : await run_agent(message)
                                                        │ (str 반환)
ChatPanel ◀── 200 {"answer"} ───────────────────────────┘ → 성공 시 할 일 목록 자동 갱신
```

### 7-1. 신규 API: `POST /agent/chat`

| 항목 | 내용 |
|------|------|
| Request Body | `{"message": "오늘 할 일에 운동하기 추가해 줘"}` — 앞뒤 공백 제거 후 1~1000자, 다른 필드 불가 |
| 성공 응답 | `200 OK` `{"answer": "운동하기를 추가하였다."}` — `answer`는 `run_agent`의 반환값 |
| 오류 응답 | `{"detail": "..."}` 형식 (기존 API와 동일) |

| Status | 상황 |
|--------|------|
| `200` | `run_agent`가 문자열을 반환 |
| `422` | `message`가 비었거나, 1000자 초과, 누락, 문자열 아님, 허용되지 않은 필드 |
| `500` | `run_agent`가 async 함수가 아님 / `agent/agent.py` import 실패 / 실행 중 예외 / 반환값이 문자열이 아님 |
| `503` | **미연동**: `agent/agent.py`가 없거나 `run_agent`가 정의되지 않음 |
| `504` | `AGENT_TIMEOUT_SECONDS`(기본 60초) 안에 응답하지 않음 |

500 오류의 상세 원인(traceback)은 응답에 담지 않고 백엔드(uvicorn) 콘솔 로그에 남깁니다. 전체 명세는 [docs/api_spec.md](docs/api_spec.md#5-post-agentchat--ai-agent-채팅)를 참고하세요.

### 7-2. Agent 연동 인터페이스

| 항목 | 규약 |
|------|------|
| 파일 위치 | `taskflow_agent/agent/agent.py` (`backend/` 안이 아님) |
| 함수 | `async def run_agent(message: str) -> str` |
| 입력 | 사용자가 입력한 자연어 메시지 (앞뒤 공백이 제거된 1~1000자 문자열) |
| 반환 | 채팅창에 그대로 표시할 최종 응답 문자열 |
| 예외 | 예외를 던지면 백엔드가 500으로 변환하고 로그를 남김 |
| import 방식 | 백엔드가 요청마다 `taskflow_agent/`를 `sys.path`에 추가하고 `agent.agent` 모듈을 import (`agent/__init__.py`는 선택) |

- 위 규약만 지키면 **프론트엔드와 백엔드를 수정하지 않고** 연동됩니다.
- `agent/agent.py`를 처음 만든 경우 다음 요청부터 바로 인식됩니다. 한 번 불러온 뒤 내용을 수정했다면 백엔드를 재시작하세요. (`--reload`는 기본적으로 `backend/` 안의 변경만 감지합니다.)
- `agent/agent.py`는 **백엔드 프로세스(`backend/.venv`) 안에서** 실행됩니다. Agent가 사용하는 라이브러리(예: FastMCP)는 백엔드 가상환경에도 설치되어 있어야 합니다.
- LLM API Key는 백엔드 쪽 환경변수로만 다루고 프론트엔드에 두지 않습니다.

### 7-3. Agent 동작 방식 (`agent/agent.py`)

`run_agent`는 요청마다 MCP 서버(`mcp_server/server.py`)를 stdio 하위 프로세스로 띄워 연결하고, LLM을 두 번 호출합니다.

```text
사용자 메시지
  │
  ├─ 1) client.list_tools()        MCP 도구 목록·입력 스키마 조회
  │                                → Ollama 도구 형식({"type": "function", ...})으로 변환
  ├─ 2) chat(qwen3.5:4b, tools)    LLM이 실행할 도구와 인자를 선택
  ├─ 3) client.call_tool(...)      선택된 MCP 도구 실행 → REST API 호출
  ├─ 4) 도구 결과를 role="tool" 메시지로 대화 이력에 추가
  └─ 5) chat(qwen3.5:4b)           system 프롬프트에 맞춰 최종 답변 생성 → 문자열 반환
```

최종 답변의 형식은 system 프롬프트로 정합니다.

- 한국어로 간결하게 답하고 이모지는 쓰지 않음
- 완료 여부는 "완료" / "미완료" 글자로 표시
- 할 일 목록은 ID · 제목 · 상태 · 생성일 네 열의 마크다운 표, 생성일은 날짜만

---

## 8. MCP 서버와 CLI

`mcp_server/`와 `mcp_client/`는 CLI 버전의 코드를 그대로 가져왔습니다. 도구 구성과 CLI 사용법은 [TaskFlow MCP README](../taskflow_mcp/README.md#10-대화형-cli-실행)와 같습니다.

| MCP 도구 | 입력 | 연결하는 REST API | 역할 |
| --- | --- | --- | --- |
| `get_tasks` | 없음 | `GET /tasks` | 전체 할 일 조회 |
| `upload_tasks` | `title: str` | `POST /tasks` | 할 일 추가 |
| `complete_tasks` | `task_id: int` | `PATCH /tasks/{task_id}/complete` | 할 일 완료 처리 |

```powershell
# taskflow_agent/ 에서, DB와 백엔드 실행 후
uv sync --locked
uv run python .\mcp_client\client.py
```

---

## 9. 문제 해결

| 증상 | 확인할 것 |
|------|-----------|
| `docker compose up` 시 `failed to connect to the docker API ... dockerDesktopLinuxEngine` | Docker Desktop이 꺼져 있음 → 실행 후 `docker info`가 동작할 때까지 대기 |
| `docker compose up` 시 포트 사용 중 오류 | `.env`의 `POSTGRES_PORT`와 `DATABASE_URL` 포트를 같은 다른 값으로 변경 |
| 화면에 "서버에 연결할 수 없습니다" | 백엔드가 `8000` 포트에서 실행 중인지, `frontend/.env`의 `VITE_API_BASE_URL` 확인 |
| API가 `503 데이터베이스에 연결할 수 없습니다` 반환 | `docker compose ps`로 DB 상태 확인, `.env`의 `DATABASE_URL` 포트(`5434`) 확인 |
| 브라우저 콘솔에 CORS 오류 | 프론트엔드 주소가 `.env`의 `CORS_ORIGINS`에 포함되어 있는지 확인 후 백엔드 재시작 |
| 채팅에 "AI Agent가 아직 연동되지 않았습니다" | `agent/agent.py`와 `run_agent` 함수가 있는지 확인 (7-2 참고) |
| 채팅에 "Agent 모듈을 불러오지 못했습니다" | `agent/agent.py`의 문법 오류, 백엔드 가상환경에 Agent용 라이브러리가 설치되어 있는지 백엔드 로그로 확인 |
| 백엔드 로그에 `MCPError: Connection closed` | MCP 서버 하위 프로세스가 시작하자마자 종료된 것. `backend\.venv\Scripts\python mcp_server\server.py`로 직접 실행해 오류 확인 (예: `requests` 미설치 → `pip install -r backend\requirements.txt`) |
| `agent/agent.py`를 고쳤는데 응답이 그대로 | 백엔드가 이전 모듈을 그대로 쓰고 있음 → 백엔드 재시작 |
| 채팅에 "Agent 응답 시간이 …초를 초과했습니다" | Agent 처리 시간 확인, 필요하면 `.env`의 `AGENT_TIMEOUT_SECONDS`를 늘리고 백엔드 재시작 |
| 8000 / 5173 포트 사용 중 | CLI 버전(`taskflow_mcp`)의 백엔드·프론트엔드가 실행 중인지 확인 후 종료 |

---

## 10. 확인 기록

2026-12-17 AI Agent를 구현한 뒤 다음을 확인했습니다.

- 실제 DB·백엔드·Ollama(`qwen3.5:4b`)로 웹 채팅에서 조회·추가·완료 요청 → 각각 `get_tasks`, `upload_tasks`, `complete_tasks`가 실행되고 왼쪽 목록이 자동 갱신됨 (위 데모 GIF)
- Agent 응답이 이모지 없이 마크다운 표로 렌더링됨
- `npm run build`로 프론트엔드 빌드 성공

그 이전, Agent 연동 구조를 추가했을 때 다음을 확인했습니다.

- `npm run build`로 프론트엔드 빌드 성공
- `POST /agent/chat`의 분기를 백엔드에서 직접 검사 (가짜 Agent 모듈을 메모리에만 주입, 저장소에는 파일을 만들지 않음)
  - `agent/agent.py` 없음 → 503, `run_agent` 없음 → 503
  - 동기 함수 → 500, 실행 중 예외 → 500, 문자열이 아닌 반환 → 500
  - 정상 반환 → 200 (앞뒤 공백 제거된 메시지 전달 확인), 시간 초과 → 504
  - 빈 메시지·1000자 초과 → 422
- 실제 uvicorn 서버에 HTTP 요청 → 미연동 503 응답, `/agent/chat` CORS preflight 200

이 확인은 Docker Desktop이 꺼진 상태에서 진행해 DB가 필요한 `/tasks` 동작은 포함하지 않았습니다. 기존 `/tasks` 코드는 CLI 버전과 동일합니다.

실제 `.env`, 가상환경, `node_modules`, 빌드 결과물과 Python 캐시는 커밋에서 제외합니다.

[상위 MCP 프로젝트 목록](../README.md)
