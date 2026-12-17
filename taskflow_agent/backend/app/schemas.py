from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

TITLE_MAX_LENGTH = 200


class TaskCreate(BaseModel):
    title: str = Field(
        ...,
        description="할 일 제목 (앞뒤 공백 제거 후 1~200자)",
        examples=["우유 사기"],
    )

    model_config = ConfigDict(extra="forbid")

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("제목은 비어 있을 수 없습니다.")
        if len(value) > TITLE_MAX_LENGTH:
            raise ValueError(f"제목은 {TITLE_MAX_LENGTH}자를 초과할 수 없습니다.")
        return value


class Task(BaseModel):
    id: int = Field(..., description="할 일 고유 ID", examples=[1])
    title: str = Field(..., description="할 일 제목", examples=["우유 사기"])
    completed: bool = Field(..., description="완료 여부", examples=[False])
    created_at: datetime = Field(
        ..., description="생성 시각 (ISO 8601, 타임존 포함)"
    )


class ErrorResponse(BaseModel):
    detail: str = Field(..., examples=["ID가 999인 할 일을 찾을 수 없습니다."])


MESSAGE_MAX_LENGTH = 1000


class AgentChatRequest(BaseModel):
    message: str = Field(
        ...,
        description="Agent에게 보낼 자연어 요청 (앞뒤 공백 제거 후 1~1000자)",
        examples=["오늘 할 일에 운동하기 추가해 줘"],
    )

    model_config = ConfigDict(extra="forbid")

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("메시지는 비어 있을 수 없습니다.")
        if len(value) > MESSAGE_MAX_LENGTH:
            raise ValueError(f"메시지는 {MESSAGE_MAX_LENGTH}자를 초과할 수 없습니다.")
        return value


class AgentChatResponse(BaseModel):
    answer: str = Field(
        ..., description="Agent의 최종 응답", examples=["운동하기를 추가하였다."]
    )
