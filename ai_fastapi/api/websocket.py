from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger
from ai_fastapi.services import get_task_status

router = APIRouter()
logger = get_logger(__name__)


@router.websocket("/ws/{task_id}")
async def websocket_endpoint(websocket: WebSocket, task_id: str):
    await websocket.accept()
    try:
        while True:
            task = get_task_status(task_id)
            if task:
                await websocket.send_json(task)
                if task.get("status") in ["success", "failed"]:
                    break
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for task {task_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        try:
            await websocket.close()
        except:
            pass
