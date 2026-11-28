from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

Status = Literal["todo", "in_progress", "done"]


class Read(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=72)


class Login(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserRead(Read):
    id: int
    username: str
    created_at: datetime


class UsernameUpdate(BaseModel):
    username: str = Field(min_length=3, max_length=50)


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=6, max_length=72)


class ProfileBody(BaseModel):
    bio: str | None = Field(default=None, max_length=500)


class ProfileRead(Read):
    id: int
    user_id: int
    bio: str | None


class TagBody(BaseModel):
    name: str = Field(min_length=1, max_length=30)


class TagRead(Read):
    id: int
    name: str


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    status: Status = "todo"
    tag_ids: list[int] = []


class TaskUpdate(BaseModel):  # every field optional (used by PATCH)
    title: str | None = Field(default=None, min_length=1, max_length=150)
    status: Status | None = None
    tag_ids: list[int] | None = None


class TaskRead(Read):
    id: int
    title: str
    status: Status
    user_id: int
    tags: list[TagRead]
    created_at: datetime
