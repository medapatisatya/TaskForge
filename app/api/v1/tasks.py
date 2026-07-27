from ...models.task import Task, CreateTask, UpdateTask, ReadTask
from fastapi import APIRouter, HTTPException, status, Response

tasks = {}


def tasks_router():
    router = APIRouter(prefix="/task", tags=["Tasks"])

    @router.post("/create", response_model=CreateTask)
    def create_task(task: Task):
        created_task = CreateTask(**task.model_dump())
        tasks[created_task.id] = created_task
        return created_task

    @router.get("/read/{id}", response_model=ReadTask)
    def read_task(id: int):
        if id in tasks:
            return tasks[id]
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="Task Id Not found"
        )

    @router.put("/update/{id}", response_model=ReadTask)
    def update_task(id: int, task: Task):
        if id in tasks and not tasks[id].is_deleted:
            existing_task = tasks[id].model_dump()
            existing_task["version"] = existing_task["version"] + 1
            updated_task = UpdateTask(**task.model_dump()).model_dump()
            tasks[id] = CreateTask(**{**existing_task, **updated_task})
            return tasks[id]
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="Task Id Not found"
        )

    @router.delete("/delete/{id}")
    def delete_task(id: int):
        if id in tasks:
            tasks[id].is_deleted = True
            return {
                "id": id,
                "message": "Deleted"
            }
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="Task Id Not found"
        ) 

    return router