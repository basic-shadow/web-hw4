from contextlib import asynccontextmanager
from fastapi import APIRouter, Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.auth import create_token, get_current_user, hash_password, verify_password
from app.database import Base, SessionLocal, engine, get_db
from app.models import Profile, Tag, Task, User
from app.schemas import (Login, PasswordChange, ProfileBody, ProfileRead, TagBody, TagRead,
                         TaskCreate, TaskRead, TaskUpdate, Token, UsernameUpdate, UserCreate, UserRead)
from app.seed import seed


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed(db)
    yield

app = FastAPI(title="Task Tracker API", lifespan=lifespan)
api = APIRouter(prefix="/api/v1")


def find(db: Session, model, item_id: int):
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(404, f"{model.__name__} not found")
    return item


def find_tags(db: Session, ids: list[int]) -> list[Tag]:
    tags = list(db.scalars(select(Tag).where(Tag.id.in_(ids))))
    if len(tags) != len(set(ids)):
        raise HTTPException(422, "Unknown tag id")
    return tags


def save(db: Session, item):
    db.commit()
    db.refresh(item)
    return item


# ---------------- Auth (public) ----------------
@api.post("/auth/signup", response_model=UserRead, status_code=201, tags=["Auth"])
def signup(data: UserCreate, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.username == data.username)):
        raise HTTPException(409, "Username already taken")
    user = User(username=data.username, password_hash=hash_password(data.password), profile=Profile())
    db.add(user)
    return save(db, user)


@api.post("/auth/login", response_model=Token, tags=["Auth"])
def login(data: Login, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == data.username))
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Wrong username or password")
    return Token(access_token=create_token(user.id))


# ---------------- Users ----------------
# /users/me routes come first so "me" is not read as a user id.
@api.get("/users/me", response_model=UserRead, tags=["Users"])
def read_me(user: User = Depends(get_current_user)):
    return user


@api.patch("/users/me", response_model=UserRead, tags=["Users"])
def update_username(data: UsernameUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.username == data.username, User.id != user.id)):
        raise HTTPException(409, "Username already taken")
    user.username = data.username
    return save(db, user)


@api.put("/users/me/password", status_code=204, tags=["Users"])
def change_password(data: PasswordChange, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(data.current_password, user.password_hash):
        raise HTTPException(400, "Current password is wrong")
    user.password_hash = hash_password(data.new_password)
    db.commit()


@api.delete("/users/me", status_code=204, tags=["Users"])
def delete_me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(user)
    db.commit()


@api.get("/users", response_model=list[UserRead], tags=["Users"])
def list_users(db: Session = Depends(get_db)):
    return list(db.scalars(select(User).order_by(User.id)))


@api.get("/users/{user_id}", response_model=UserRead, tags=["Users"])
def get_user(user_id: int, db: Session = Depends(get_db)):
    return find(db, User, user_id)


# ---------------- Profiles (one-to-one with user) ----------------
@api.get("/profiles", response_model=list[ProfileRead], tags=["Profiles"])
def list_profiles(db: Session = Depends(get_db)):
    return list(db.scalars(select(Profile).order_by(Profile.id)))


@api.get("/profiles/{profile_id}", response_model=ProfileRead, tags=["Profiles"])
def get_profile(profile_id: int, db: Session = Depends(get_db)):
    return find(db, Profile, profile_id)


@api.post("/profiles/me", response_model=ProfileRead, status_code=201, tags=["Profiles"])
def create_profile(data: ProfileBody, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile:
        raise HTTPException(409, "Profile already exists")
    profile = Profile(user_id=user.id, bio=data.bio)
    db.add(profile)
    return save(db, profile)


@api.put("/profiles/me", response_model=ProfileRead, tags=["Profiles"])
def update_profile(data: ProfileBody, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile is None:
        raise HTTPException(404, "Profile not found")
    user.profile.bio = data.bio
    return save(db, user.profile)


@api.delete("/profiles/me", status_code=204, tags=["Profiles"])
def delete_profile(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.profile is None:
        raise HTTPException(404, "Profile not found")
    db.delete(user.profile)
    db.commit()


# ---------------- Tags ----------------
@api.get("/tags", response_model=list[TagRead], tags=["Tags"])
def list_tags(db: Session = Depends(get_db)):
    return list(db.scalars(select(Tag).order_by(Tag.id)))


@api.get("/tags/{tag_id}", response_model=TagRead, tags=["Tags"])
def get_tag(tag_id: int, db: Session = Depends(get_db)):
    return find(db, Tag, tag_id)


@api.post("/tags", response_model=TagRead, status_code=201, tags=["Tags"])
def create_tag(data: TagBody, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tag = Tag(name=data.name)
    db.add(tag)
    return save(db, tag)


@api.put("/tags/{tag_id}", response_model=TagRead, tags=["Tags"])
def update_tag(tag_id: int, data: TagBody, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tag = find(db, Tag, tag_id)
    tag.name = data.name
    return save(db, tag)


@api.delete("/tags/{tag_id}", status_code=204, tags=["Tags"])
def delete_tag(tag_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(find(db, Tag, tag_id))
    db.commit()


# ---------------- Tasks ----------------
@api.get("/tasks", response_model=list[TaskRead], tags=["Tasks"])
def list_tasks(db: Session = Depends(get_db)):
    return list(db.scalars(select(Task).order_by(Task.id)))


@api.get("/tasks/mine", response_model=list[TaskRead], tags=["Tasks"])
def my_tasks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list(db.scalars(select(Task).where(Task.user_id == user.id).order_by(Task.id)))


@api.get("/tasks/{task_id}", response_model=TaskRead, tags=["Tasks"])
def get_task(task_id: int, db: Session = Depends(get_db)):
    return find(db, Task, task_id)


@api.post("/tasks", response_model=TaskRead, status_code=201, tags=["Tasks"])
def create_task(data: TaskCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = Task(title=data.title, status=data.status, user_id=user.id, tags=find_tags(db, data.tag_ids))
    db.add(task)
    return save(db, task)


@api.put("/tasks/{task_id}", response_model=TaskRead, tags=["Tasks"])
def replace_task(task_id: int, data: TaskCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = find(db, Task, task_id)
    task.title, task.status, task.tags = data.title, data.status, find_tags(db, data.tag_ids)
    return save(db, task)


@api.patch("/tasks/{task_id}", response_model=TaskRead, tags=["Tasks"])
def update_task(task_id: int, data: TaskUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    task = find(db, Task, task_id)
    changes = data.model_dump(exclude_none=True)
    if "tag_ids" in changes:
        task.tags = find_tags(db, changes.pop("tag_ids"))
    for field, value in changes.items():
        setattr(task, field, value)
    return save(db, task)


@api.delete("/tasks/{task_id}", status_code=204, tags=["Tasks"])
def delete_task(task_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db.delete(find(db, Task, task_id))
    db.commit()


app.include_router(api)
