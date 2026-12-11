import os
import sqlite3
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field


DATA_DIR = os.getenv("DATA_DIR", "./data")
DATABASE_PATH = os.path.join(DATA_DIR, "todo.db")


def get_connection():
    os.makedirs(DATA_DIR, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0
            )"""
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="ToDo Service", lifespan=lifespan)


class ItemCreate(BaseModel):
    title: str = Field(min_length=1)
    description: Optional[str] = None
    completed: bool = False


class ItemReplace(BaseModel):
    title: str = Field(min_length=1)
    description: Optional[str] = None
    completed: bool = False


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    completed: bool


def serialize_item(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }


@app.post("/items", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(item: ItemCreate):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, int(item.completed)),
        )
        row = connection.execute("SELECT * FROM items WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return serialize_item(row)


@app.get("/items", response_model=list[ItemRead])
def list_items():
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM items ORDER BY id").fetchall()
    return [serialize_item(row) for row in rows]


@app.get("/items/{item_id}", response_model=ItemRead)
def get_item(item_id: int):
    with get_connection() as connection:
        row = connection.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return serialize_item(row)


@app.put("/items/{item_id}", response_model=ItemRead)
def update_item(item_id: int, item: ItemReplace):
    with get_connection() as connection:
        existing = connection.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Item not found")
        connection.execute(
            "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
            (item.title, item.description, int(item.completed), item_id),
        )
        row = connection.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    return serialize_item(row)


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int):
    with get_connection() as connection:
        cursor = connection.execute("DELETE FROM items WHERE id = ?", (item_id,))
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Item not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
