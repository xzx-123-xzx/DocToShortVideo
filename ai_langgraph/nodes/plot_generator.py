"""
节点4：剧情/分镜生成
直接输出结构化分镜JSON（节点5期望的格式）
字段：镜头序号、画面内容、开始时间start、持续时长duration、字幕文案、运镜方式
"""
from typing import Dict, Any
from pathlib import Path
import json
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger, get_llm, LLMCallError
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser

logger = get_logger(__name__)


# 分镜脚本JSON格式
STORYBOARD_FORMAT = """
必须输出有效的JSON格式，字段说明：
- title: 短剧标题
- total_duration: 总时长（秒），控制在45秒左右
- scenes: 镜头数组，每个镜头包含：
  - shot_id: 镜头序号（从1开始）
  - description: 画面内容描述
  - start: 开始时间（秒）
  - duration: 持续时长（秒）
  - subtitle: 字幕文案
  - camera_move: 运镜方式（如：固定、推镜头、拉镜头、摇镜头）
"""


def plot_generator(state: Dict[str, Any]) -> Dict[str, Any]:
    """节点4：生成剧情和分镜脚本（直接输出JSON格式）"""
    logger.info("Node 4: Generating plot and storyboard")
    state["progress"] = 45
    state["current_node"] = "plot_generator"
    state["message"] = "正在生成剧情和分镜脚本..."
    
    try:
        llm = get_llm()
        content_understanding = state.get("content_understanding", "")[:3000]
        
        # 构建提示词
        prompt_text = build_plot_prompt(content_understanding)
        
        logger.info(f"调用 LLM 生成剧情和分镜...")
        
        # 直接调用 LLM
        result = llm.invoke(prompt_text)
        content = result.content if hasattr(result, 'content') else str(result)
        
        logger.info(f"LLM 返回内容长度: {len(content)}")
        logger.info(f"LLM 返回内容前500字:\n{content[:500]}")
        
        # 尝试解析 JSON
        storyboard = parse_storyboard_json(content)
        
        if not storyboard:
            logger.warning("无法解析 LLM 返回的 JSON，尝试生成模拟数据")
            # 生成模拟分镜数据
            storyboard = generate_mock_storyboard(content)
        
        # 确保 scenes 数组存在
        if "scenes" not in storyboard:
            storyboard["scenes"] = []
        
        # 计算开始时间
        storyboard = calculate_start_times(storyboard)
        
        # 更新总时长
        if "total_duration" not in storyboard:
            storyboard["total_duration"] = sum(s.get("duration", 15) for s in storyboard.get("scenes", []))
        
        state["plot"] = json.dumps(storyboard, ensure_ascii=False)
        state["storyboard"] = storyboard
        
        logger.info(f"分镜脚本生成成功，共 {len(storyboard.get('scenes', []))} 个镜头")
        
        return state
        
    except Exception as e:
        logger.error(f"Error in plot generation: {e}")
        import traceback
        traceback.print_exc()
        raise LLMCallError(str(e))


def build_plot_prompt(content_understanding: str) -> str:
    """构建剧情和分镜提示词"""
    return f"""基于以下文档，生成2个镜头的分镜脚本。

文档：{content_understanding[:300]}

输出完整JSON：
{{
    "title": "标题",
    "total_duration": 30,
    "scenes": [
        {{
            "shot_id": 1,
            "description": "描述",
            "start": 0,
            "duration": 15,
            "subtitle": "字幕",
            "camera_move": "固定"
        }},
        {{
            "shot_id": 2,
            "description": "描述",
            "start": 15,
            "duration": 15,
            "subtitle": "字幕",
            "camera_move": "推"
        }}
    ]
}}

只输出JSON！"""


def parse_storyboard_json(content: str):
    """解析JSON"""
    import re
    
    # 清理内容
    content = content.strip()
    
    # 尝试直接解析
    try:
        return json.loads(content)
    except:
        pass
    
    # 尝试提取 ```json ... ``` 之间的内容
    match = re.search(r'```json\s*(\{.*\})\s*```', content, re.DOTALL)
    if match:
        try:
            result = json.loads(match.group(1))
            logger.info(f"成功从 ```json 块解析")
            return result
        except:
            pass
    
    # 尝试提取 ``` ... ``` 之间的内容
    match = re.search(r'```\s*(\{.*\})\s*```', content, re.DOTALL)
    if match:
        try:
            result = json.loads(match.group(1))
            logger.info(f"成功从 ``` 块解析")
            return result
        except:
            pass
    
    # 尝试使用括号计数提取 JSON
    json_str = extract_json_by_brace(content)
    if json_str:
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            # 尝试修复不完整的 JSON
            fixed_json = fix_incomplete_json(json_str)
            if fixed_json:
                try:
                    return json.loads(fixed_json)
                except:
                    pass
    
    return None


def extract_json_by_brace(content: str) -> str:
    """使用括号计数提取 JSON"""
    start = content.find('{')
    if start == -1:
        return None
    
    # 从 start 开始找，括号计数
    count = 0
    for i in range(start, len(content)):
        if content[i] == '{':
            count += 1
        elif content[i] == '}':
            count -= 1
            if count == 0:
                return content[start:i+1]
    
    return None


def fix_incomplete_json(json_str: str) -> str:
    """尝试修复不完整的 JSON"""
    try:
        # 尝试补全缺失的括号
        count = 0
        in_string = False
        escape_next = False
        
        for i, char in enumerate(json_str):
            if escape_next:
                escape_next = False
                continue
            if char == '\\':
                escape_next = True
                continue
            if char == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if char == '{':
                count += 1
            elif char == '}':
                count -= 1
        
        # 如果有多余的开放括号，补上对应的闭合括号
        if count > 0:
            json_str += '}' * count
        
        # 验证修复后的 JSON
        json.loads(json_str)
        return json_str
    except:
        return None


def calculate_start_times(storyboard):
    """计算每个镜头的开始时间"""
    scenes = storyboard.get("scenes", [])
    current_time = 0
    
    for scene in scenes:
        scene["start"] = current_time
        duration = scene.get("duration", 15)
        current_time += duration
    
    storyboard["total_duration"] = current_time
    return storyboard


def generate_mock_storyboard(plot_text: str) -> Dict:
    """生成模拟分镜数据（当LLM返回格式错误时使用）"""
    # 从plot_text中提取关键信息作为标题
    title = "短剧"
    if "《" in plot_text and "》" in plot_text:
        import re
        match = re.search(r'《([^》]+)》', plot_text)
        if match:
            title = match.group(1)
    
    return {
        "title": title,
        "total_duration": 45,
        "scenes": [
            {
                "shot_id": 1,
                "description": "场景一",
                "start": 0,
                "duration": 15,
                "subtitle": "开始",
                "camera_move": "固定镜头"
            },
            {
                "shot_id": 2,
                "description": "场景二",
                "start": 15,
                "duration": 15,
                "subtitle": "发展",
                "camera_move": "推镜头"
            },
            {
                "shot_id": 3,
                "description": "场景三",
                "start": 30,
                "duration": 15,
                "subtitle": "结尾",
                "camera_move": "拉镜头"
            }
        ]
    }
