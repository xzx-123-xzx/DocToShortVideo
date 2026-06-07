from pydantic import BaseModel


class TaskStatusRequest(BaseModel):
    task_id: str
