#!/usr/bin/env python3
"""
测试完整的工作流
包括文档处理、内容理解、剧情生成、分镜脚本、HTML 生成、视频渲染
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import uuid
import json
from common import (
    get_logger, get_config, path_utils,
    Storyboard, StoryboardScene
)
from ai_langgraph.workflow import build_workflow

logger = get_logger(__name__)


def test_load_document(file_path: str):
    """测试文档加载节点"""
    logger.info("=" * 60)
    logger.info("测试 1: 文档加载")
    logger.info("=" * 60)
    
    try:
        from ai_langgraph.nodes.document_loader import document_loader
        
        state = {
            "task_id": str(uuid.uuid4()),
            "file_path": file_path,
            "progress": 0,
            "current_node": "document_loader",
            "message": "正在加载文档...",
        }
        
        result = document_loader(state)
        logger.info(f"✅ 文档加载成功！")
        logger.info(f"文档内容长度: {len(result.get('document_text', ''))}")
        
        # 保存测试结果
        _save_test_result(state["task_id"], "1_document_loaded.txt", 
                         result.get('document_text', ''))
        
        return result
        
    except Exception as e:
        logger.error(f"❌ 文档加载失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_clean_document(state: dict):
    """测试文档清洗节点"""
    if not state:
        return None
        
    logger.info("\n" + "=" * 60)
    logger.info("测试 2: 文档清洗与切分")
    logger.info("=" * 60)
    
    try:
        from ai_langgraph.nodes.document_cleaner import document_cleaner
        
        state["current_node"] = "document_cleaner"
        state["progress"] = 12
        
        result = document_cleaner(state)
        logger.info(f"✅ 文档清洗成功！")
        logger.info(f"切分为 {len(result.get('chunks', []))} 个段落")
        
        _save_test_result(state["task_id"], "2_cleaned_chunks.txt", 
                         "\n---\n".join(result.get('chunks', [])))
        
        return result
        
    except Exception as e:
        logger.error(f"❌ 文档清洗失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_content_understanding(state: dict):
    """测试内容理解节点（需要 LLM）"""
    if not state:
        return None
        
    logger.info("\n" + "=" * 60)
    logger.info("测试 3: 内容理解")
    logger.info("=" * 60)
    
    try:
        from ai_langgraph.nodes.content_understanding import content_understanding
        
        state["current_node"] = "content_understanding"
        state["progress"] = 25
        
        result = content_understanding(state)
        logger.info(f"✅ 内容理解成功！")
        logger.info(f"标题: {result.get('title', '')}")
        logger.info(f"摘要: {result.get('summary', '')[:100]}...")
        
        _save_test_result(state["task_id"], "3_understanding.txt", 
                         f"标题: {result.get('title', '')}\n\n摘要: {result.get('summary', '')}")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ 内容理解失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_plot_generation(state: dict):
    """测试剧情生成节点（需要 LLM）"""
    if not state:
        return None
        
    logger.info("\n" + "=" * 60)
    logger.info("测试 4: 剧情生成")
    logger.info("=" * 60)
    
    try:
        from ai_langgraph.nodes.plot_generator import plot_generator
        
        state["current_node"] = "plot_generator"
        state["progress"] = 50
        
        result = plot_generator(state)
        logger.info(f"✅ 剧情生成成功！")
        logger.info(f"剧情: {result.get('plot', '')[:200]}...")
        
        _save_test_result(state["task_id"], "4_plot.txt", result.get('plot', ''))
        
        return result
        
    except Exception as e:
        logger.error(f"❌ 剧情生成失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_storyboard_generation(state: dict):
    """测试分镜脚本生成节点（需要 LLM）"""
    if not state:
        return None
        
    logger.info("\n" + "=" * 60)
    logger.info("测试 5: 分镜脚本生成")
    logger.info("=" * 60)
    
    try:
        from ai_langgraph.nodes.storyboard_structurer import storyboard_structurer
        
        state["current_node"] = "storyboard_structurer"
        state["progress"] = 65
        
        result = storyboard_structurer(state)
        logger.info(f"✅ 分镜脚本生成成功！")
        storyboard = result.get('storyboard', {})
        scenes = storyboard.get('scenes', [])
        logger.info(f"共 {len(scenes)} 个分镜")
        
        for i, scene in enumerate(scenes[:2]):  # 只显示前两个
            logger.info(f"场景 {i+1}: {scene.get('content', {}).get('subtitle', '')}")
        
        _save_test_result(state["task_id"], "5_storyboard.json", 
                         json.dumps(storyboard, ensure_ascii=False, indent=2))
        
        return result
        
    except Exception as e:
        logger.error(f"❌ 分镜脚本生成失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_html_generation(state: dict):
    """测试 HTML 生成节点"""
    if not state:
        return None
        
    logger.info("\n" + "=" * 60)
    logger.info("测试 6: HTML 生成")
    logger.info("=" * 60)
    
    try:
        from ai_langgraph.nodes.html_generator import html_generator
        
        state["current_node"] = "html_generator"
        state["progress"] = 75
        
        result = html_generator(state)
        logger.info(f"✅ HTML 生成成功！")
        logger.info(f"共 {len(result.get('html_paths', []))} 个 HTML 文件")
        
        for html_path in result.get('html_paths', []):
            logger.info(f"  - {html_path}")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ HTML 生成失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_video_rendering(state: dict):
    """测试视频渲染节点"""
    if not state:
        return None
        
    logger.info("\n" + "=" * 60)
    logger.info("测试 7: 视频渲染")
    logger.info("=" * 60)
    
    try:
        from ai_langgraph.nodes.video_renderer import video_renderer
        
        state["current_node"] = "video_renderer"
        state["progress"] = 90
        
        result = video_renderer(state)
        logger.info(f"✅ 视频渲染成功！")
        logger.info(f"最终视频: {result.get('video_path', '')}")
        
        return result
        
    except Exception as e:
        logger.error(f"❌ 视频渲染失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def _save_test_result(task_id: str, filename: str, content: str):
    """保存测试结果"""
    test_dir = Path(__file__).parent / "outputs" / "tests" / task_id
    test_dir.mkdir(parents=True, exist_ok=True)
    
    with open(test_dir / filename, "w", encoding="utf-8") as f:
        f.write(content)
    
    logger.info(f"结果已保存: {test_dir / filename}")


def main():
    print("🎬 完整工作流测试")
    print("=" * 60)
    
    # 测试文件路径
    test_file = r"D:\pycharm\daima\DocToShortVideo\uploads\text.txt"
    
    if not Path(test_file).exists():
        logger.error(f"❌ 测试文件不存在: {test_file}")
        return
    
    # 逐个节点测试
    state = test_load_document(test_file)
    if not state:
        return
    
    state = test_clean_document(state)
    state = test_content_understanding(state)
    state = test_plot_generation(state)
    state = test_storyboard_generation(state)
    state = test_html_generation(state)
    state = test_video_rendering(state)
    
    # 最终输出
    logger.info("\n" + "=" * 60)
    logger.info("测试总结")
    logger.info("=" * 60)
    logger.info(f"任务 ID: {state.get('task_id', 'N/A') if state else 'N/A'}")
    logger.info(f"最终视频: {state.get('video_path', '未生成') if state else '未生成'}")
    logger.info(f"所有步骤完成！")


if __name__ == "__main__":
    main()
