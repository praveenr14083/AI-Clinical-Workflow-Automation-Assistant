from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=2,
        max_length=500,
        example="What treatment was given to patient 1?",
    )


class ChatResponse(BaseModel):
    answer: str
