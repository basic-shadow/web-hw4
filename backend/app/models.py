from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship
from app.database import Base


def now():
    return datetime.now(timezone.utc)


# link table for the many-to-many relation between tasks and tags
task_tags = Table(
    "task_tags", Base.metadata,
    Column("task_id", ForeignKey("tasks.id"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=now)
    # one-to-one: a user has one profile
    profile = relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    # one-to-many: a user has many tasks
    tasks = relationship("Task", back_populates="user", cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"
    id = Column(Integer, primary_key=True)
    user_id = Column(ForeignKey("users.id"), unique=True, nullable=False)
    bio = Column(String(500))
    user = relationship("User", back_populates="profile")


class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    title = Column(String(150), nullable=False)
    status = Column(String(20), nullable=False, default="todo")
    user_id = Column(ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=now)
    user = relationship("User", back_populates="tasks")
    # many-to-many: a task has many tags, a tag is on many tasks
    tags = relationship("Tag", secondary=task_tags, back_populates="tasks")


class Tag(Base):
    __tablename__ = "tags"
    id = Column(Integer, primary_key=True)
    name = Column(String(30), nullable=False)
    tasks = relationship("Task", secondary=task_tags, back_populates="tags")
