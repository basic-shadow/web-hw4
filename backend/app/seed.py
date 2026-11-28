from sqlalchemy import select
from app.auth import hash_password
from app.models import Profile, Tag, Task, User

NAMES = ["alice", "bob", "carol", "dave", "erin", "frank", "grace", "heidi", "ivan", "judy"]
TAGS = ["bug", "feature", "urgent", "backend", "frontend", "docs", "testing", "devops", "design", "research"]
STATUSES = ["todo", "in_progress", "done"]


def seed(db):
    """Fill the empty database: 10 users, 10 profiles, 10 tags, 20 tasks, 40 task-tag links."""
    if db.scalar(select(User)):
        return
    password_hash = hash_password("password123")  # every demo user has this password
    users = [User(username=n, password_hash=password_hash, profile=Profile(bio=f"Hi, I am {n}."))
             for n in NAMES]
    tags = [Tag(name=t) for t in TAGS]
    tasks = [Task(title=f"Sample task {i + 1}", status=STATUSES[i % 3], user=users[i % 10],
                  tags=[tags[i % 10], tags[(i + 3) % 10]]) for i in range(20)]
    db.add_all(users + tags + tasks)
    db.commit()
