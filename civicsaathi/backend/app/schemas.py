from datetime import datetime
from pydantic import BaseModel, Field

class ClassifyRequest(BaseModel):
    text: str = Field(min_length=3, max_length=2000)

class ReportCreate(BaseModel):
    description: str = Field(min_length=5, max_length=2000)
    category: str = Field(min_length=2, max_length=100)
    location: str = Field(min_length=2, max_length=300)
    language: str = Field(default="English", max_length=30)

class EventOut(BaseModel):
    status: str
    note: str
    created_at: datetime
    class Config: from_attributes = True

class ReportOut(BaseModel):
    id: str
    category: str
    description: str
    location: str
    language: str
    status: str
    created_at: datetime
    events: list[EventOut] = []
    class Config: from_attributes = True

class StatusUpdate(BaseModel):
    status: str = Field(pattern="^(Submitted|Under review|Resolved)$")
    note: str = Field(default="Status updated", max_length=250)
