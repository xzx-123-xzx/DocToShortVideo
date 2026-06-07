"""
节点8：最终输出
读取输出MP4路径，保存文件信息、更新任务状态，打包元数据
"""
from typing import Dict, Any
from pathlib import Path
import json
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger, get_outputs_dir
from datetime import datetime

logger = get_logger(__name__)


def output_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """节点8：最终输出"""
    logger.info("Node 8: Final output")
    state["progress"] = 100
    state["current_node"] = "output_node"
    state["message"] = "正在完成最终输出..."
    
    try:
        task_id = state.get("task_id", "unknown")
        video_path = state.get("video_path", "")
        html_path = state.get("html_path", "")
        script_path = state.get("script_path", "")
        storyboard = state.get("storyboard", {})
        
        # 验证视频文件
        video_file = Path(video_path)
        if not video_file.exists():
            raise FileNotFoundError(f"视频文件不存在: {video_path}")
        
        # 获取文件信息
        file_size = video_file.stat().st_size
        file_size_mb = file_size / (1024 * 1024)
        
        # 构建元数据
        metadata = {
            "task_id": task_id,
            "status": "completed",
            "created_at": datetime.now().isoformat(),
            "video": {
                "path": video_path,
                "size_mb": round(file_size_mb, 2),
                "exists": True
            },
            "html": {
                "path": html_path,
                "exists": Path(html_path).exists() if html_path else False
            },
            "script": {
                "path": script_path,
                "exists": Path(script_path).exists() if script_path else False
            },
            "storyboard": {
                "title": storyboard.get("title", ""),
                "total_duration": storyboard.get("total_duration", 0),
                "scene_count": len(storyboard.get("scenes", []))
            }
        }
        
        # 保存元数据到 outputs 目录
        outputs_dir = get_outputs_dir()
        metadata_path = outputs_dir / f"{task_id}_metadata.json"
        
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        # 更新状态
        state["status"] = "completed"
        state["metadata_path"] = str(metadata_path)
        state["file_size_mb"] = round(file_size_mb, 2)
        state["message"] = "任务完成！"
        
        logger.info(f"=" * 60)
        logger.info(f"✅ 任务完成!")
        logger.info(f"=" * 60)
        logger.info(f"视频路径: {video_path}")
        logger.info(f"文件大小: {round(file_size_mb, 2)} MB")
        logger.info(f"元数据: {metadata_path}")
        logger.info(f"=" * 60)
        
        return state
        
    except Exception as e:
        logger.error(f"Error in output node: {e}")
        import traceback
        traceback.print_exc()
        state["status"] = "failed"
        state["error"] = str(e)
        raise
