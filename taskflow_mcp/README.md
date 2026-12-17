# TaskFlow

개인 할 일 관리 웹 서비스를 MCP 도구로 연결하는 실습 프로젝트입니다. 기존 웹 UI와 REST API를 기반으로 MCP 서버 도구를 직접 구현하며 학습 과정을 기록합니다.

- **Frontend**: React 18 + Vite (`http://localhost:5173`)
- **Backend**: Python 3.11 + FastAPI (`http://localhost:8000`)
- **Database**: PostgreSQL 16 (Docker Compose, 호스트 포트 `5433`)

API 상세 명세는 [docs/api_spec.md](docs/api_spec.md)를 참고하세요.

> 이 폴더는 **대화형 CLI 버전**입니다. 웹 채팅으로 자연어 요청을 처리하는 확장 버전은 [taskflow_agent](../taskflow_agent/README.md)에서 이어집니다.

## UI 미리보기

![TaskFlow 할 일 관리 UI: 전체 9건, 완료 6건, 남은 일 3건](docs/images/taskflow-ui.png)

2026-12-10 기준 UI 화면입니다. 전체 9건, 완료 6건, 남은 일 3건의 통계와 할 일 입력창, 완료 상태 및 목록을 확인할 수 있습니다.

## CLI 실행 데모

![TaskFlow MCP CLI: 목록 조회, 잘못된 메뉴와 ID 입력 처리, 정상 종료](docs/images/taskflow-cli.gif)

2026-12-10 실제 CLI를 실행해 기록한 입력과 표준 출력을 터미널 형태의 GIF로 재생한 것입니다. MCP 서버의 진단 로그(stderr)는 생략했습니다.

데모 순서: 서버 연결 → `1`로 할 일 9건 조회 → 잘못된 메뉴 `9` 처리 → 완료 메뉴에서 정수가 아닌 ID `abc` 처리 → `0`으로 정상 종료. 데모에서는 데이터를 추가하거나 변경하지 않았습니다.

## 현재 구현 단계

| 영역 | 현재 상태 |
| --- | --- |
| 웹 UI | 할 일 조회·추가·완료 처리, 통계 및 오류 표시 구현 |
| REST API | `GET /tasks`, `POST /tasks`, `PATCH /tasks/{task_id}/complete` 구현 |
| 데이터베이스 | PostgreSQL 테이블과 초기 데이터 5건 구성 |
| MCP 서버 | `get_tasks`, `upload_tasks`, `complete_tasks` 도구 구현 |
| CLI 클라이언트 | 메뉴로 조회·추가·완료·종료, 잘못된 메뉴·정수가 아닌 ID·ToolError 처리 |
| 서버 오류 처리 | HTTP 요청에 5초 timeout 적용, 상태 코드 검사 후 요청 오류를 ToolError로 전달 |

MCP 서버는 다음 세 도구로 할 일 REST API를 호출하고 JSON 응답을 반환합니다.

| MCP 도구 | 입력 | 연결하는 REST API | 역할 |
| --- | --- | --- | --- |
| `get_tasks` | 없음 | `GET /tasks` | 전체 할 일 조회 |
| `upload_tasks` | `title: str` | `POST /tasks` | 제목을 JSON 본문으로 전달해 할 일 추가 |
| `complete_tasks` | `task_id: int` | `PATCH /tasks/{task_id}/complete` | 지정한 할 일 완료 처리 |

백엔드 기본 주소는 `http://localhost:8000`입니다. 세 도구 모두 `timeout=5`와 `raise_for_status()`를 적용하고, requests의 요청 오류를 FastMCP `ToolError`로 전달합니다. 클라이언트는 이 오류를 받아 `Tool failed: ...` 형태로 출력합니다.


---

## 1. 프로젝트 구조

```text
taskflow_mcp/
├── docker-compose.yml          # PostgreSQL 컨테이너 정의
├── .env.example                # 환경변수 예시
├── pyproject.toml              # FastMCP와 requests 의존성
├── uv.lock                     # Python 의존성 잠금 파일
├── db/init/01_schema_and_seed.sql
├── backend/
│   ├── requirements.txt
│   └── app/                    # FastAPI 라우트, 모델, DB 연결
├── frontend/
│   ├── package.json
│   └── src/                    # React UI와 REST API 호출
├── mcp_server/
│   └── server.py               # 조회·추가·완료 도구 및 오류 처리
├── mcp_client/
│   └── client.py               # 비동기 대화형 CLI
├── src/taskflow_mcp/            # 프로젝트 기본 진입점
└── docs/
    ├── api_spec.md             # REST API 명세서
    └── images/
        ├── taskflow-ui.png     # 실제 UI 캡처
        └── taskflow-cli.gif    # 실제 CLI 입출력 데모
```

> MCP 서버는 `mcp_server/server.py`, 대화형 CLI는 `mcp_client/client.py`에 있습니다.

---

## 2. 사전 준비

| 도구 | 확인 명령 | 비고 |
|------|-----------|------|
| Docker Desktop | `docker compose version` | 실행 중이어야 함 |
| Python 3.11+ | `python --version` | |
| Node.js 18+ | `node --version` | npm 포함 |

아래 명령은 모두 **Windows PowerShell** 기준이며, 프로젝트 루트(`taskflow_mcp/`)에서 시작합니다.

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
| `POSTGRES_PORT` | `5433` | Docker | 호스트에 노출할 포트 (기본 5432와 충돌을 피하기 위해 5433 사용) |
| `DATABASE_URL` | `postgresql://taskflow:taskflow@localhost:5433/taskflow` | Backend | 백엔드가 접속할 DB 주소 |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Backend | 허용할 프론트엔드 Origin (쉼표 구분) |

> `POSTGRES_*` 값을 바꾸면 `DATABASE_URL`도 같은 값으로 맞춰야 합니다.

### 3-2. `frontend/.env`

```powershell
Copy-Item frontend\.env.example frontend\.env
```

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `VITE_API_BASE_URL` | `http://localhost:8000` | 백엔드 API 주소 |

---

## 4. 데이터베이스 실행

```powershell
docker compose up -d --wait
```

- 최초 실행 시 `db/init/01_schema_and_seed.sql`이 자동 실행되어 `tasks` 테이블과 **초기 할 일 5건**이 생성됩니다.
- 데이터는 Docker 볼륨 `taskflow_pgdata`에 저장되므로 컨테이너를 재시작(`docker compose restart`)하거나 중지 후 다시 실행(`docker compose down` → `up`)해도 **유지됩니다**.

자주 쓰는 명령:

```powershell
# 상태 확인
docker compose ps

# 데이터 직접 조회
docker exec taskflow-db psql -U taskflow -d taskflow -c "SELECT * FROM tasks ORDER BY id;"

# 중지 (데이터 유지)
docker compose down

# 데이터까지 초기화 (볼륨 삭제 → 다음 실행 시 초기 데이터 5건으로 재생성)
docker compose down -v
```

---

## 5. 백엔드 실행

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- API 기본 주소: `http://localhost:8000`
- PowerShell 실행 정책 때문에 `Activate.ps1`이 막히면 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`를 한 번 실행하거나, 활성화 없이 `.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000`으로 실행하세요.

### Swagger UI

백엔드 실행 후 브라우저에서 접속합니다.

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>
- OpenAPI JSON: <http://localhost:8000/openapi.json>

Swagger UI에서 각 API를 펼친 뒤 **Try it out → (값 입력) → Execute** 순서로 직접 호출할 수 있습니다.

---

## 6. 프론트엔드 실행

새 터미널에서:

```powershell
cd frontend
npm install
npm run dev
```

브라우저에서 <http://localhost:5173> 에 접속합니다.

주요 기능:

- 전체 할 일 목록 조회 (페이지 진입 및 새로고침 시 서버에서 최신 데이터 조회)
- 새로운 할 일 추가
- 할 일 완료 처리 (완료된 항목은 취소선 표시)
- 전체 / 완료 / 남은 할 일 개수 표시
- 로딩 상태 및 API 오류 메시지 표시

프로덕션 빌드: `npm run build` (결과물: `frontend/dist/`)

---

## 7. 전체 실행 순서 요약

```powershell
# 0) 환경변수 (최초 1회)
Copy-Item .env.example .env
Copy-Item frontend\.env.example frontend\.env

# 1) DB
docker compose up -d --wait

# 2) Backend (터미널 1)
cd backend; .\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000

# 3) Frontend (터미널 2)
cd frontend; npm run dev
```

---

## 8. API 요약

| Method | Endpoint | 설명 | 성공 코드 |
|--------|----------|------|-----------|
| `GET` | `/tasks` | 전체 할 일 조회 | 200 |
| `POST` | `/tasks` | 새로운 할 일 추가 | 201 |
| `PATCH` | `/tasks/{task_id}/complete` | 특정 할 일 완료 처리 | 200 |

요청/응답 형식, 오류 코드 등 상세 내용은 [docs/api_spec.md](docs/api_spec.md)를 참고하세요.

---

## 9. 문제 해결

| 증상 | 확인할 것 |
|------|-----------|
| 화면에 "서버에 연결할 수 없습니다" | 백엔드가 `8000` 포트에서 실행 중인지, `frontend/.env`의 `VITE_API_BASE_URL` 확인 |
| API가 `503 데이터베이스에 연결할 수 없습니다` 반환 | `docker compose ps`로 DB 상태 확인, `.env`의 `DATABASE_URL` 포트 확인 |
| 브라우저 콘솔에 CORS 오류 | 프론트엔드 주소가 `.env`의 `CORS_ORIGINS`에 포함되어 있는지 확인 후 백엔드 재시작 |
| `docker compose up` 시 포트 사용 중 오류 | `.env`의 `POSTGRES_PORT`와 `DATABASE_URL` 포트를 다른 값으로 변경 |
| 초기 데이터가 보이지 않음 | 초기화 SQL은 볼륨이 비어 있을 때만 실행됨 → `docker compose down -v` 후 다시 `up` |


---

## 10. 대화형 CLI 실행

DB와 백엔드를 실행한 뒤, **`taskflow_mcp/` 루트**에서 실행합니다. 클라이언트가 상대 경로 `mcp_server/server.py`를 사용하므로 실행 위치를 맞춰야 합니다.

```powershell
uv sync --locked
uv run python .\mcp_client\client.py
```

클라이언트가 stdio MCP 서버를 하위 프로세스로 시작하고 종료 시 연결을 닫습니다. MCP 서버를 별도로 켤 필요는 없습니다.

| 입력 | 동작 |
| --- | --- |
| `1` | 할 일 목록 조회 |
| `2` | 제목을 입력받아 할 일 추가 |
| `3` | 정수 ID를 입력받아 할 일 완료 처리 |
| `0` | 프로그램 종료 |
| 그 외 메뉴 | 잘못된 메뉴 안내 후 다시 선택 |
| 정수가 아닌 ID | 정수 입력 안내 후 메뉴로 복귀 |

추가 결과의 `id`를 완료 메뉴에 입력하면 방금 만든 할 일을 완료할 수 있습니다. 출력은 서버 응답을 JSON으로 읽은 Python 목록·딕셔너리 형식입니다.

### MCP Inspector로 도구 확인

DB와 백엔드를 먼저 실행한 뒤, `taskflow_mcp/` 루트에서 실행합니다. Python 3.11 이상, uv, Node.js/npm이 필요합니다.

```powershell
uv sync --locked
uv run fastmcp dev inspector .\mcp_server\server.py
```

MCP Inspector에서 서버에 연결한 뒤 **Tools**에서 도구를 선택하고 **Execute Tool**로 호출합니다.

1. `get_tasks`는 인자 없이 호출해 할 일 목록을 조회합니다.
2. `upload_tasks`는 `title`에 할 일 제목을 입력해 추가합니다.
3. `complete_tasks`는 추가 응답의 `id`를 `task_id`로 전달해 완료 처리합니다.

추가·완료 도구는 실제 데이터베이스의 할 일을 변경합니다. 서버만 실행하려면 `uv run python .\mcp_server\server.py`로 `mcp.run()` 진입점을 사용할 수 있습니다.

호출 흐름: `MCP 클라이언트 → 조회·추가·완료 도구 → FastAPI GET·POST·PATCH → PostgreSQL → JSON 응답 반환`.

## 11. 확인 기록

### 초기 UI·목록 조회 확인

2026-12-09 기준으로 다음을 확인했습니다.

- 실행 중인 웹 UI에서 초기 할 일 5건, 완료 2건, 남은 일 3건 표시
- `GET /tasks`의 정상 응답
- FastMCP 클라이언트를 통한 `get_tasks` 도구 등록과 호출, 실제 할 일 5건 반환
- `npm run build`를 통한 프론트엔드 빌드

### MCP 도구 확장 확인

2026-12-09 추가·완료 도구 구현 후 다음을 확인했습니다.

- FastMCP 클라이언트에서 세 도구 등록과 `title`·`task_id` 인자 스키마 확인
- `get_tasks`를 통해 실행 중인 백엔드의 할 일 6건 조회
- HTTP 응답을 대체한 검사에서 `upload_tasks`의 POST URL·JSON 본문 전달 및 응답 반환 확인
- HTTP 응답을 대체한 검사에서 `complete_tasks`의 PATCH URL·ID 전달 및 응답 반환 확인

추가·완료 검사는 실제 데이터베이스에 쓰지 않고 수행했습니다. 실제 DB에 대한 추가·완료 통합 검증은 별도로 진행할 수 있습니다.

### 대화형 CLI 확인 및 GIF 추가

2026-12-10 작성한 CLI를 실제 MCP 하위 프로세스와 실행 중인 백엔드에 연결해 다음 순서로 확인했습니다.

- `Client connected: True` 및 조회·추가·완료·종료 메뉴 표시
- 메뉴 `1`로 실제 할 일 9건 조회
- 메뉴 `9` 입력 시 `잘못된 메뉴입니다.` 표시
- 완료 메뉴에서 `abc` 입력 시 `정수를 입력해주세요.` 표시 후 메뉴 복귀
- 메뉴 `0`으로 종료 메시지 출력, 종료 코드 `0` 확인

이 실행의 입력·출력을 약 18초 GIF로 담았습니다. 추가·완료 성공 동작은 이 GIF의 확인 범위에 포함하지 않았습니다.

실제 `.env`, 가상환경, `node_modules`, 빌드 결과물과 Python 캐시는 커밋에서 제외합니다.

[상위 MCP 프로젝트 목록](../README.md)
