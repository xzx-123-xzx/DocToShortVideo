import asyncio
import uuid
import json
from pathlib import Path
from typing import Optional, Dict, Any

from common import get_logger, get_tests_dir

logger = get_logger(__name__)

_tasks: Dict[str, Dict[str, Any]] = {}


async def create_task(file_path: str) -> str:
    task_id = str(uuid.uuid4())
    _tasks[task_id] = {
        "task_id": task_id,
        "status": "pending",
        "progress": 0,
        "current_node": "",
        "message": "任务已创建，等待处理...",
        "error": None,
        "video_path": None,
        "file_path": file_path,
    }

    asyncio.create_task(_run_workflow(task_id, file_path))
    logger.info(f"Task created: {task_id}, file: {file_path}")
    return task_id


def get_task_status(task_id: str) -> Optional[Dict[str, Any]]:
    """同步读取任务状态（仅读取内存字典，无需 async）"""
    return _tasks.get(task_id)


async def _run_workflow(task_id: str, file_path: str):
    try:
        from ai_langgraph.workflow import workflow_app

        state = {
            "task_id": task_id,
            "file_path": file_path,
            "progress": 0,
            "current_node": "",
            "message": "开始处理...",
        }

        _tasks[task_id]["status"] = "processing"
        _tasks[task_id]["message"] = "开始处理..."

        result = await workflow_app.ainvoke(state)

        _tasks[task_id]["status"] = result.get("status", "completed")
        _tasks[task_id]["progress"] = result.get("progress", 100)
        _tasks[task_id]["current_node"] = result.get("current_node", "")
        _tasks[task_id]["message"] = result.get("message", "任务完成")
        _tasks[task_id]["video_path"] = result.get("video_path")
        _tasks[task_id]["error"] = result.get("error")

        logger.info(f"Task {task_id} completed: {_tasks[task_id]['status']}")

    except Exception as e:
        logger.error(f"Task {task_id} failed: {e}")
        import traceback
        traceback.print_exc()
        _tasks[task_id]["status"] = "failed"
        _tasks[task_id]["error"] = str(e)
        _tasks[task_id]["message"] = f"任务失败: {str(e)}"
