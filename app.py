from fastapi import FastAPI, APIRouter, Path, HTTPException, status, Request, Depends, Form
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional

class Todo(BaseModel):
    id: Optional[int] = None
    item: str

    @classmethod
    def as_form(cls, item: str = Form(...)):
        return cls(item=item)

app = FastAPI()
templates = Jinja2Templates(directory="templates/")

todo_router = APIRouter()
todo_list = []

@todo_router.post("/tasks")
async def add_todo(request: Request, todo: Todo = Depends(Todo.as_form)):
    todo.id = len(todo_list) + 1
    todo_list.append(todo)
    return templates.TemplateResponse(
        request=request,
        name="todo.html",
        context={"todos": todo_list}
    )

@todo_router.get("/tasks")
async def retrieve_todos(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="todo.html",
        context={"todos": todo_list}
    )

@todo_router.get("/tasks/{todo_id}")
async def get_single_todo(request: Request, todo_id: int = Path(..., title="The ID of the todo to retrieve.")):
    for todo in todo_list:
        if todo.id == todo_id:
            return templates.TemplateResponse(
                request=request,
                name="todo.html",
                context={"todo": todo}
            )
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Todo with supplied ID doesn't exist",
    )

app.include_router(todo_router)

@app.get("/")
async def welcome() -> dict:
    return {"message": "Привет! Это мое персональное приложение."}