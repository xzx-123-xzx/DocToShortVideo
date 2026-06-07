from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger, join_project_path, ensure_dir_exists
from ai_fastapi.models import UploadResponse, TaskStatusResponse
from ai_fastapi.services import create_task, get_task_status

router = APIRouter()
logger = get_logger(__name__)


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    try:
        uploads_dir = ensure_dir_exists(join_project_path("uploads"))
        file_location = uploads_dir / file.filename
        with open(file_location, "wb") as f:
            f.write(await file.read())
        task_id = await create_task(str(file_location))
        logger.info(f"Document uploaded, task created: {task_id}")
        return UploadResponse(
            task_id=task_id,
            status="pending",
            message="文档上传成功，任务已开始处理",
        )
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/task/{task_id}", response_model=TaskStatusResponse)
async def get_task(task_id: str):
    task = get_task_status(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskStatusResponse(
        task_id=task.get("task_id", task_id),
        status=task.get("status", "unknown"),
        progress=task.get("progress", 0),
        current_node=task.get("current_node", ""),
        message=task.get("message", ""),
        error=task.get("error"),
        video_path=task.get("video_path"),
    )
