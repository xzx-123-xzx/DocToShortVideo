from pydantic import BaseModel
from typing import Optional


class UploadResponse(BaseModel):
    task_id: str
    status: str
    message: str


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    progress: int
    current_node: str
    message: str
    error: Optional[str] = None
    video_path: Optional[str] = None
