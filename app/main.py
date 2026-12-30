import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app import agent, auth
from app.db import pool

logging.basicConfig(level=logging.INFO)
INDEX = Path(__file__).resolve().parent.parent / "static" / "index.html"


@asynccontextmanager
async def lifespan(_: FastAPI):
    pool.open(wait=True)
    yield
    pool.close()


app = FastAPI(title="RBAC Chatbot", lifespan=lifespan)


class Login(BaseModel):
    username: str = Field(max_length=50)
    password: str = Field(max_length=72)


class Chat(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@app.get("/")
def index():
    return FileResponse(INDEX)


@app.post("/login")
def login(body: Login):
    return {"access_token": auth.login(body.username, body.password)}


@app.post("/chat")
def chat(body: Chat, user: dict = Depends(auth.current_user)):
    return {"answer": agent.answer(user, body.message)}
