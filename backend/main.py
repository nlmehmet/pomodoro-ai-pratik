from contextlib import contextmanager
import os
from pathlib import Path
import sqlite3

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(max_length=200)

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Task title must not be blank")
        return value


class Task(TaskCreate):
    model_config = ConfigDict(extra="ignore")

    id: int
    completed: bool = False


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    completed: bool = Field(strict=True)


def create_app(database_path: str | Path | None = None) -> FastAPI:
    db_path = Path(database_path or os.environ.get(
        "POMODORO_DB", str(Path(__file__).resolve().parent / "tasks.sqlite3")
    ))
    app = FastAPI(title="Pomodoro Task API")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_methods=["GET", "POST", "PATCH"],
        allow_headers=["Content-Type"],
    )

    @contextmanager
    def database():
        db = sqlite3.connect(db_path, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            with db:
                db.execute(
                    "CREATE TABLE IF NOT EXISTS tasks ("
                    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                    "title TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0 "
                    "CHECK (completed IN (0, 1)))"
                )
                yield db
        finally:
            db.close()

    def as_task(row: sqlite3.Row) -> Task:
        return Task(id=row["id"], title=row["title"], completed=bool(row["completed"]))

    @app.get("/tasks", response_model=list[Task])
    def get_tasks() -> list[Task]:
        with database() as db:
            return [as_task(row) for row in db.execute("SELECT * FROM tasks ORDER BY id")]

    @app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
    def create_task(task_data: TaskCreate) -> Task:
        with database() as db:
            cursor = db.execute("INSERT INTO tasks (title) VALUES (?)", (task_data.title,))
            return Task(id=cursor.lastrowid, title=task_data.title)

    @app.patch("/tasks/{task_id}", response_model=Task)
    def update_task(task_id: int, task_data: TaskUpdate) -> Task:
        if not 1 <= task_id <= 2**63 - 1:
            raise HTTPException(status_code=404, detail="Task not found")
        with database() as db:
            cursor = db.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?",
                (int(task_data.completed), task_id),
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Task not found")
            return as_task(db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone())

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
