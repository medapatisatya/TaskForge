from datetime import datetime
from ...models.task import TaskCreate, TaskUpdate, TaskRead, TaskDB
from fastapi import APIRouter, HTTPException, status, Response

tasks = {}


def tasks_router():
    router = APIRouter(prefix="/task", tags=["Tasks"])

    @router.get("/all", response_model=list[TaskRead])
    def all_tasks():
        return list(tasks.values())
    
    @router.get("/read/{id}", response_model=TaskRead)
    def read_task(id: int):
        if id in tasks:
            return tasks[id]
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail="Task Id Not found"
        )
    
    @router.post("/create", response_model=TaskRead)
    def create_task(task: TaskCreate):
        task_db = TaskDB(**task.model_dump())
        tasks[task_db.id] = task_db
        return task_db

    @router.put("/update/{id}", response_model=TaskRead)
    def update_task(id: int, task: TaskUpdate):
        if id in tasks and not tasks[id].is_deleted:
            updates = task.model_dump(exclude_unset=True)
            tasks[id] = tasks[id].model_copy(
                update={
                    **updates,
                    "version": tasks[id].version + 1,
                    "updated_at": datetime.now(),
                }
            )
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