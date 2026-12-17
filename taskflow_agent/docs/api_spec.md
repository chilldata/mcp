# TaskFlow REST API 명세서

| 항목 | 값 |
|------|----|
| Base URL | `http://localhost:8000` |
| 데이터 형식 | `application/json; charset=utf-8` |
| 인증 | 없음 |
| 버전 | 1.0.0 |
| Swagger UI | <http://localhost:8000/docs> |
| OpenAPI 스키마 | <http://localhost:8000/openapi.json> |

---

## 목차

1. [공통 사항](#1-공통-사항)
2. [GET /tasks — 전체 할 일 조회](#2-get-tasks--전체-할-일-조회)
3. [POST /tasks — 새로운 할 일 추가](#3-post-tasks--새로운-할-일-추가)
4. [PATCH /tasks/{task_id}/complete — 할 일 완료 처리](#4-patch-taskstask_idcomplete--할-일-완료-처리)
5. [POST /agent/chat — AI Agent 채팅](#5-post-agentchat--ai-agent-채팅)
6. [HTTP Status Code 요약](#6-http-status-code-요약)
7. [Swagger UI 사용 방법](#7-swagger-ui-사용-방법)

---

## 1. 공통 사항

### 1-1. Task 객체

모든 API는 아래 형식의 Task 객체(또는 그 배열)를 반환합니다.

| 필드 | 타입 | 설명 | 예시 |
|------|------|------|------|
| `id` | integer | 할 일 고유 ID. 서버가 자동 부여하며 1부터 증가 | `1` |
| `title` | string | 할 일 제목 (1~200자, 앞뒤 공백 제거됨) | `"우유 사기"` |
| `completed` | boolean | 완료 여부. 생성 시 `false` | `false` |
| `created_at` | string (ISO 8601) | 생성 시각. 타임존 오프셋 포함 | `"2026-12-09T13:38:45.245452+09:00"` |

```json
{
  "id": 1,
  "title": "우유 사기",
  "completed": false,
  "created_at": "2026-12-09T13:38:45.245452+09:00"
}
```

### 1-2. 오류 응답 형식

오류 발생 시 모든 API는 아래와 같이 `detail` 문자열 하나를 가진 JSON 객체를 반환합니다.

```json
{
  "detail": "오류 메시지"
}
```

입력 검증 오류(422)의 경우 `detail`은 `"<필드명>: <사유>"` 형식이며, 여러 오류가 동시에 발생하면 `; `로 구분되어 이어집니다.

```json
{
  "detail": "title: 제목은 비어 있을 수 없습니다."
}
```

### 1-3. 요청 헤더

Request Body가 있는 요청(`POST /tasks`, `POST /agent/chat`)은 다음 헤더를 포함해야 합니다.

```
Content-Type: application/json
```

Body는 **UTF-8**로 인코딩해야 합니다. (한글 제목 사용 시 특히 주의)

---

## 2. GET /tasks — 전체 할 일 조회

등록된 모든 할 일을 조회합니다.

| 항목 | 내용 |
|------|------|
| Method | `GET` |
| URL | `/tasks` |
| Path Parameter | 없음 |
| Query Parameter | 없음 |
| Request Body | 없음 |
| 정렬 | `id` 오름차순 (먼저 등록한 항목이 앞) |

### 요청 예시

```bash
curl http://localhost:8000/tasks
```

### 응답

**200 OK** — Task 배열. 할 일이 하나도 없으면 빈 배열 `[]`.

```json
[
  {
    "id": 1,
    "title": "프로젝트 README 읽어보기",
    "completed": true,
    "created_at": "2026-12-05T13:37:10.592509+09:00"
  },
  {
    "id": 2,
    "title": "PostgreSQL 컨테이너 실행 확인",
    "completed": true,
    "created_at": "2026-12-06T13:37:10.592509+09:00"
  },
  {
    "id": 3,
    "title": "Swagger UI에서 API 테스트하기",
    "completed": false,
    "created_at": "2026-12-07T13:37:10.592509+09:00"
  }
]
```

| Status | 상황 |
|--------|------|
| `200 OK` | 조회 성공 |
| `503 Service Unavailable` | 데이터베이스 연결 실패 |

---

## 3. POST /tasks — 새로운 할 일 추가

새로운 할 일을 생성합니다. 생성된 할 일은 항상 `completed: false` 상태로 시작합니다.

| 항목 | 내용 |
|------|------|
| Method | `POST` |
| URL | `/tasks` |
| Path Parameter | 없음 |
| Query Parameter | 없음 |
| Content-Type | `application/json` |

### Request Body

| 필드 | 타입 | 필수 | 제약 조건 | 설명 |
|------|------|------|-----------|------|
| `title` | string | ✅ | 앞뒤 공백 제거 후 1자 이상 200자 이하 | 할 일 제목 |

- `title` 외의 다른 필드를 포함하면 422 오류가 발생합니다.
- 앞뒤 공백은 자동으로 제거되어 저장됩니다. (`"  우유 사기  "` → `"우유 사기"`)

```json
{
  "title": "우유 사기"
}
```

### 요청 예시

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "우유 사기"}'
```

### 응답

**201 Created** — 생성된 Task 객체

```json
{
  "id": 6,
  "title": "우유 사기",
  "completed": false,
  "created_at": "2026-12-09T13:38:45.245452+09:00"
}
```

### 오류 응답

| Status | 상황 | 응답 예시 |
|--------|------|-----------|
| `422` | `title`이 빈 문자열이거나 공백만 있음 | `{"detail": "title: 제목은 비어 있을 수 없습니다."}` |
| `422` | `title`이 200자 초과 | `{"detail": "title: 제목은 200자를 초과할 수 없습니다."}` |
| `422` | `title` 누락 | `{"detail": "title: 필수 값입니다."}` |
| `422` | `title`이 문자열이 아님 (예: `123`, `null`) | `{"detail": "title: 문자열이어야 합니다."}` |
| `422` | 허용되지 않은 필드 포함 (예: `{"title":"a","x":1}`) | `{"detail": "x: 허용되지 않은 필드입니다."}` |
| `422` | Body가 올바른 JSON이 아님 | `{"detail": "요청 본문이 올바른 JSON 형식이 아닙니다."}` |
| `422` | Body가 JSON 객체가 아님 (예: `"우유"`, `[]`) | `{"detail": "JSON 객체여야 합니다."}` |
| `422` | Body 없음 | `{"detail": "필수 값입니다."}` |
| `400` | Body를 UTF-8로 해석할 수 없음 | `{"detail": "There was an error parsing the body"}` |
| `503` | 데이터베이스 연결 실패 | `{"detail": "데이터베이스에 연결할 수 없습니다."}` |

---

## 4. PATCH /tasks/{task_id}/complete — 할 일 완료 처리

지정한 할 일을 완료 상태(`completed: true`)로 변경합니다.

| 항목 | 내용 |
|------|------|
| Method | `PATCH` |
| URL | `/tasks/{task_id}/complete` |
| Query Parameter | 없음 |
| Request Body | 없음 |

### Path Parameter

| 이름 | 타입 | 필수 | 제약 조건 | 설명 |
|------|------|------|-----------|------|
| `task_id` | integer | ✅ | 1 이상의 정수 | 완료 처리할 할 일의 `id` |

- 이미 완료된 할 일에 다시 요청해도 오류 없이 `200 OK`와 현재 Task를 반환합니다. (멱등)
- 완료를 취소(미완료로 되돌리기)하는 API는 제공하지 않습니다.

### 요청 예시

```bash
curl -X PATCH http://localhost:8000/tasks/3/complete
```

### 응답

**200 OK** — 수정된 Task 객체

```json
{
  "id": 3,
  "title": "Swagger UI에서 API 테스트하기",
  "completed": true,
  "created_at": "2026-12-07T13:37:10.592509+09:00"
}
```

### 오류 응답

| Status | 상황 | 응답 예시 |
|--------|------|-----------|
| `404` | 해당 ID의 할 일이 존재하지 않음 | `{"detail": "ID가 999인 할 일을 찾을 수 없습니다."}` |
| `422` | `task_id`가 정수가 아님 (예: `abc`) | `{"detail": "task_id: 정수여야 합니다."}` |
| `422` | `task_id`가 1 미만 (예: `0`, `-1`) | `{"detail": "task_id: 1 이상의 정수여야 합니다."}` |
| `503` | 데이터베이스 연결 실패 | `{"detail": "데이터베이스에 연결할 수 없습니다."}` |

---

## 5. POST /agent/chat — AI Agent 채팅

자연어 요청을 프로젝트 루트 `agent/agent.py`의 `async def run_agent(message: str) -> str`에 전달하고, 반환된 문자열을 `answer`로 돌려줍니다. 백엔드는 Agent 동작을 대신하지 않으며, Agent가 없으면 503을 반환합니다.

| 항목 | 내용 |
|------|------|
| Method | `POST` |
| URL | `/agent/chat` |
| Content-Type | `application/json` |
| 대기 시간 | 최대 `AGENT_TIMEOUT_SECONDS`초 (기본 60) |

### Request Body

| 필드 | 타입 | 필수 | 제약 조건 | 설명 |
|------|------|------|-----------|------|
| `message` | string | ✅ | 앞뒤 공백 제거 후 1자 이상 1000자 이하 | Agent에게 보낼 자연어 요청 |

- `message` 외의 다른 필드를 포함하면 422 오류가 발생합니다.
- 앞뒤 공백이 제거된 값이 `run_agent`에 전달됩니다.

```json
{
  "message": "오늘 할 일에 운동하기 추가해 줘"
}
```

### 요청 예시

```bash
curl -X POST http://localhost:8000/agent/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "오늘 할 일에 운동하기 추가해 줘"}'
```

### 응답

**200 OK** — `run_agent`의 반환 문자열

```json
{
  "answer": "운동하기를 추가하였다."
}
```

### 오류 응답

| Status | 상황 | 응답 예시 |
|--------|------|-----------|
| `422` | `message`가 빈 문자열이거나 공백만 있음 | `{"detail": "message: 메시지는 비어 있을 수 없습니다."}` |
| `422` | `message`가 1000자 초과 | `{"detail": "message: 메시지는 1000자를 초과할 수 없습니다."}` |
| `422` | `message` 누락 / 문자열 아님 / 허용되지 않은 필드 | `{"detail": "message: 필수 값입니다."}` 등 (`POST /tasks`와 동일 규칙) |
| `503` | `agent/agent.py`가 없음 | `{"detail": "AI Agent가 아직 연동되지 않았습니다. agent/agent.py에 run_agent(message) 함수를 구현해 주세요."}` |
| `503` | `agent/agent.py`에 `run_agent`가 없음 | `{"detail": "AI Agent가 아직 연동되지 않았습니다. agent/agent.py에 run_agent(message) 함수가 없습니다."}` |
| `500` | `run_agent`가 async 함수가 아님 | `{"detail": "agent/agent.py의 run_agent는 async def로 정의된 비동기 함수여야 합니다."}` |
| `500` | `agent/agent.py` import 중 오류 (문법 오류, 라이브러리 미설치 등) | `{"detail": "Agent 모듈을 불러오지 못했습니다. 백엔드 로그를 확인해 주세요."}` |
| `500` | `run_agent` 실행 중 예외 | `{"detail": "Agent 실행 중 오류가 발생했습니다. 백엔드 로그를 확인해 주세요."}` |
| `500` | `run_agent`가 문자열이 아닌 값을 반환 | `{"detail": "Agent 응답 형식이 올바르지 않습니다. run_agent는 문자열을 반환해야 합니다."}` |
| `504` | 제한 시간 초과 | `{"detail": "Agent 응답 시간이 60초를 초과했습니다."}` |

---

## 6. HTTP Status Code 요약

| Code | 의미 | 발생 API |
|------|------|----------|
| `200 OK` | 조회/수정 성공, Agent 응답 성공 | `GET /tasks`, `PATCH /tasks/{task_id}/complete`, `POST /agent/chat` |
| `201 Created` | 생성 성공 | `POST /tasks` |
| `400 Bad Request` | Body를 해석할 수 없음 (UTF-8 아님) | `POST /tasks` |
| `404 Not Found` | 존재하지 않는 할 일 ID | `PATCH /tasks/{task_id}/complete` |
| `405 Method Not Allowed` | 지원하지 않는 HTTP Method (예: `DELETE /tasks`) | 전체 |
| `422 Unprocessable Entity` | 입력값 검증 실패 (빈 제목·메시지, 잘못된 JSON, 잘못된 ID 형식 등) | `POST /tasks`, `PATCH /tasks/{task_id}/complete`, `POST /agent/chat` |
| `500 Internal Server Error` | Agent 로드·실행 오류 또는 잘못된 반환 형식 | `POST /agent/chat` |
| `503 Service Unavailable` | 데이터베이스 연결 실패 (약 5초 대기 후 응답) / Agent 미연동 | 할 일 API 전체 / `POST /agent/chat` |
| `504 Gateway Timeout` | Agent 응답 시간 초과 | `POST /agent/chat` |

---

## 7. Swagger UI 사용 방법

1. 데이터베이스와 백엔드를 실행합니다. (README의 실행 방법 참고)
2. 브라우저에서 <http://localhost:8000/docs> 에 접속합니다.
3. 테스트할 API(예: `POST /tasks`)를 클릭해 펼칩니다.
4. 우측의 **Try it out** 버튼을 클릭합니다.
5. Request Body 또는 Path Parameter 값을 입력합니다.
   - `POST /tasks`: `{"title": "Swagger에서 추가한 할 일"}`
   - `PATCH /tasks/{task_id}/complete`: `task_id`에 `4` 입력
6. **Execute** 버튼을 클릭하면 아래에 실제 요청 URL, Status Code, Response Body가 표시됩니다.

각 API의 요청/응답 스키마는 Swagger UI 하단의 **Schemas** 영역(`Task`, `TaskCreate`, `AgentChatRequest`, `AgentChatResponse`, `ErrorResponse`)에서도 확인할 수 있습니다.
