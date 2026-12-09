from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Path, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from psycopg import OperationalError

from .config import CORS_ORIGINS
from .database import pool
from .schemas import ErrorResponse, Task, TaskCreate


@asynccontextmanager
async def lifespan(_: FastAPI):
    pool.open()
    try:
        yield
    finally:
        pool.close()


app = FastAPI(
    title="TaskFlow API",
    description="개인 할 일 관리 REST API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type"],
)


ERROR_MESSAGES = {
    "missing": "필수 값입니다.",
    "string_type": "문자열이어야 합니다.",
    "int_parsing": "정수여야 합니다.",
    "greater_than_equal": "1 이상의 정수여야 합니다.",
    "extra_forbidden": "허용되지 않은 필드입니다.",
    "model_attributes_type": "JSON 객체여야 합니다.",
    "dict_type": "JSON 객체여야 합니다.",
}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError):
    """요청 검증 오류를 {"detail": "..."} 형태의 단일 메시지로 통일한다."""
    messages = []
    for error in exc.errors():
        error_type = error.get("type", "")
        if error_type == "json_invalid":
            messages.append("요청 본문이 올바른 JSON 형식이 아닙니다.")
            continue
        location = ".".join(
            str(part) for part in error.get("loc", []) if part not in ("body", "path")
        )
        message = ERROR_MESSAGES.get(error_type) or error.get(
            "msg", "잘못된 요청입니다."
        ).removeprefix("Value error, ")
        messages.append(f"{location}: {message}" if location else message)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "; ".join(messages) or "잘못된 요청입니다."},
    )


@app.exception_handler(OperationalError)
async def database_exception_handler(_: Request, __: OperationalError):
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": "데이터베이스에 연결할 수 없습니다."},
    )


@app.get(
    "/tasks",
    response_model=list[Task],
    summary="전체 할 일 조회",
    tags=["tasks"],
)
def list_tasks():
    with pool.connection() as conn:
        rows = conn.execute(
            "SELECT id, title, completed, created_at FROM tasks ORDER BY id"
        ).fetchall()
    return rows


@app.post(
    "/tasks",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    summary="새로운 할 일 추가",
    tags=["tasks"],
    responses={422: {"model": ErrorResponse, "description": "빈 제목 또는 잘못된 요청"}},
)
def create_task(payload: TaskCreate):
    with pool.connection() as conn:
        row = conn.execute(
            "INSERT INTO tasks (title) VALUES (%s) "
            "RETURNING id, title, completed, created_at",
            (payload.title,),
        ).fetchone()
    return row


@app.patch(
    "/tasks/{task_id}/complete",
    response_model=Task,
    summary="특정 할 일 완료 처리",
    tags=["tasks"],
    responses={
        404: {"model": ErrorResponse, "description": "존재하지 않는 ID"},
        422: {"model": ErrorResponse, "description": "잘못된 ID 형식"},
    },
)
def complete_task(task_id: int = Path(..., ge=1, description="완료 처리할 할 일 ID")):
    with pool.connection() as conn:
        row = conn.execute(
            "UPDATE tasks SET completed = TRUE WHERE id = %s "
            "RETURNING id, title, completed, created_at",
            (task_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID가 {task_id}인 할 일을 찾을 수 없습니다.",
        )
    return row
