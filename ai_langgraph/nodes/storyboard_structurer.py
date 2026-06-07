"""
节点5：分镜脚本结构化
输出结构化分镜JSON（镜头序号、画面内容、开始时间start、持续时长duration、字幕文案、运镜方式）
"""
from typing import Dict, Any
from pathlib import Path
import json
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger, get_llm, get_scripts_dir
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser

logger = get_logger(__name__)

# 分镜JSON的Pydantic模型
STORYBOARD_SCHEMA = {
    "title": "短剧标题",
    "total_duration": 45,
    "scenes": [
        {
            "shot_id": 1,
            "description": "画面内容描述",
            "start": 0,
            "duration": 15,
            "subtitle": "字幕文案",
            "camera_move": "运镜方式（如：固定、推镜头、拉镜头、摇镜头）"
        }
    ]
}


def storyboard_structurer(state: Dict[str, Any]) -> Dict[str, Any]:
    """节点5：分镜脚本结构化"""
    logger.info("Node 5: Structuring storyboard")
    state["progress"] = 60
    state["current_node"] = "storyboard_structurer"
    state["message"] = "正在生成分镜脚本..."
    
    try:
        task_id = state.get("task_id", "unknown")
        
        # 优先使用 Node 4 已经解析好的 storyboard
        existing_storyboard = state.get("storyboard")
        
        if existing_storyboard and isinstance(existing_storyboard, dict) and "scenes" in existing_storyboard:
            logger.info("使用 Node 4 已有分镜数据")
            storyboard = existing_storyboard
        else:
            # 如果没有，则从 plot 字段解析
            plot = state.get("plot", "")
            logger.info(f"输入剧情长度: {len(plot)}")
            
            if not plot:
                raise ValueError("分镜脚本为空")
            
            # 构建提示词
            prompt = build_storyboard_prompt(plot)
            
            # 调用 LLM
            result = get_llm().invoke(prompt)
            content = result.content if hasattr(result, 'content') else str(result)
            
            logger.info(f"LLM 返回内容长度: {len(content)}")
            
            # 解析 JSON
            storyboard = parse_storyboard_json(content)
            
            if not storyboard:
                raise ValueError("无法解析分镜脚本JSON")
        
        # 计算开始时间
        storyboard = calculate_start_times(storyboard)
        
        # 保存到文件
        scripts_dir = get_scripts_dir()
        script_path = scripts_dir / f"{task_id}.json"
        
        with open(script_path, "w", encoding="utf-8") as f:
            json.dump(storyboard, f, ensure_ascii=False, indent=2)
        
        state["storyboard"] = storyboard
        state["script_path"] = str(script_path)
        
        logger.info(f"Storyboard saved to {script_path}")
        logger.info(f"共 {len(storyboard.get('scenes', []))} 个镜头")
        
        return state
        
    except Exception as e:
        logger.error(f"Error in storyboard structuring: {e}")
        import traceback
        traceback.print_exc()
        raise


def build_storyboard_prompt(plot: str) -> str:
    """构建分镜脚本提示词"""
    return f"""基于以下剧情，生成一个专业的分镜脚本。必须输出有效的JSON格式。

剧情：
{plot}

要求：
1. 生成4-5个镜头
2. 每个镜头包含：shot_id(序号), description(画面内容), start(开始时间), duration(持续时长), subtitle(字幕文案), camera_move(运镜方式)
3. 总时长控制在45秒左右
4. 只输出JSON，不要其他文字

JSON格式：
{{
    "title": "短剧标题",
    "total_duration": 45,
    "scenes": [
        {{
            "shot_id": 1,
            "description": "咖啡厅内，苏轻雪将合同推到叶帆面前",
            "start": 0,
            "duration": 10,
            "subtitle": "这是男友租用合同",
            "camera_move": "固定镜头"
        }},
        {{
            "shot_id": 2,
            "description": "叶帆仔细阅读合同内容",
            "start": 10,
            "duration": 10,
            "subtitle": "让我看看条款...",
            "camera_move": "推镜头"
        }}
    ]
}}

重要：只输出JSON，不要任何其他文字！"""


def parse_storyboard_json(content: str) -> Dict:
    """解析JSON，尝试多种提取方式"""
    import re
    
    # 清理内容
    content = content.strip()
    
    # 尝试直接解析
    try:
        return json.loads(content)
    except:
        pass
    
    # 尝试提取 ```json ... ```
    match = re.search(r'```json\s*(\{.*?\})\s*```', content, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except:
            pass
    
    # 尝试提取 ``` ... ```
    match = re.search(r'```\s*(\{.*?\})\s*```', content, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except:
            pass
    
    # 尝试提取 { ... }
    match = re.search(r'(\{[\s\S]*\})', content)
    if match:
        try:
            return json.loads(match.group(1))
        except:
            pass
    
    return None


def calculate_start_times(storyboard: Dict) -> Dict:
    """计算每个镜头的开始时间"""
    scenes = storyboard.get("scenes", [])
    current_time = 0
    
    for scene in scenes:
        scene["start"] = current_time
        duration = scene.get("duration", 15)
        current_time += duration
    
    # 更新总时长
    storyboard["total_duration"] = current_time
    
    return storyboard
