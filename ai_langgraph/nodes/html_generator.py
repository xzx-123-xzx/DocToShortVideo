"""
节点6：HTML生成
接收节点5分镜数据，自动生成标准HyperFrames渲染HTML字符串
保存html文件到项目tests/目录，命名规则：task_{任务id}.html
"""
from typing import Dict, Any, List
from pathlib import Path
import json
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger, get_htmls_dir, get_tests_dir
from common.path_utils import get_project_root

logger = get_logger(__name__)


def html_generator(state: Dict[str, Any]) -> Dict[str, Any]:
    """节点6：生成 HyperFrames HTML"""
    logger.info("Node 6: Generating HyperFrames HTML")
    state["progress"] = 75
    state["current_node"] = "html_generator"
    state["message"] = "正在生成 HyperFrames HTML..."

    try:
        task_id = state.get("task_id", "unknown")
        storyboard = state.get("storyboard", {})
        scenes = storyboard.get("scenes", [])

        if not scenes:
            raise ValueError("没有找到分镜数据")

        # 生成单个HTML文件（包含所有镜头）
        html_content = generate_combined_html(storyboard, task_id)

        # 保存到 htmls 目录
        htmls_dir = get_htmls_dir()
        htmls_dir.mkdir(parents=True, exist_ok=True)
        html_path = htmls_dir / f"task_{task_id}.html"

        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        state["html_path"] = str(html_path)
        state["html_paths"] = [str(html_path)]

        logger.info(f"HTML saved to {html_path}")

        return state

    except Exception as e:
        logger.error(f"Error generating HTML: {e}")
        import traceback
        traceback.print_exc()
        raise


def generate_combined_html(storyboard: Dict, task_id: str) -> str:
    """生成包含所有镜头的HTML"""
    title = storyboard.get("title", "短剧")
    scenes = storyboard.get("scenes", [])
    total_duration = storyboard.get("total_duration", 30)

    # 背景颜色列表
    bg_colors = ["#1a1a2e", "#2d3748", "#1e3a5f", "#4a1a55", "#1a4a3e"]

    # 生成每个镜头的div
    # HyperFrames 要求带时序的元素声明 class="clip" 和 data-start/data-duration，
    # data-start 为各镜头时长的累加偏移
    scene_divs = []
    start_time = 0
    for idx, scene in enumerate(scenes):
        bg_color = bg_colors[idx % len(bg_colors)]
        description = scene.get("description", "")
        subtitle = scene.get("subtitle", "")
        duration = scene.get("duration", 10)
        camera_move = scene.get("camera_move", "固定镜头")

        scene_div = f'''
        <div class="scene clip" id="scene-{idx+1}" data-start="{start_time}" data-duration="{duration}">
            <div class="scene-content" style="background-color: {bg_color};">
                <div class="camera-info">{camera_move}</div>
                <div class="description">{description}</div>
                <div class="subtitle">{subtitle}</div>
            </div>
        </div>'''
        scene_divs.append(scene_div)
        start_time += duration

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        /* 系统字体声明：满足 HyperFrames 字体检查（无需字体文件） */
        @font-face {{
            font-family: 'Microsoft YaHei';
            src: local('Microsoft YaHei');
        }}

        @font-face {{
            font-family: 'PingFang SC';
            src: local('PingFang SC');
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            width: 1080px;
            height: 1920px;
            overflow: hidden;
            background-color: #000;
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
        }}

        .scene {{
            width: 1080px;
            height: 1920px;
            position: absolute;
            top: 0;
            left: 0;
            opacity: 0;
            transition: opacity 0.5s ease;
        }}

        .scene.active {{
            opacity: 1;
        }}

        .scene-content {{
            width: 100%;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            position: relative;
        }}

        .camera-info {{
            position: absolute;
            top: 100px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 28px;
            color: rgba(255, 255, 255, 0.4);
            text-transform: uppercase;
            letter-spacing: 4px;
        }}

        .description {{
            font-size: 42px;
            color: white;
            text-align: center;
            max-width: 900px;
            padding: 0 40px;
            line-height: 1.6;
            text-shadow: 2px 2px 8px rgba(0,0,0,0.5);
        }}

        .subtitle {{
            position: absolute;
            bottom: 300px;
            left: 50%;
            transform: translateX(-50%);
            font-size: 52px;
            color: #ffd700;
            text-align: center;
            max-width: 900px;
            padding: 20px 40px;
            background: rgba(0, 0, 0, 0.6);
            border-radius: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.8);
        }}

        /* 动画效果 */
        @keyframes fadeInLeft {{
            from {{ opacity: 0; transform: translateX(-50px); }}
            to {{ opacity: 1; transform: translateX(0); }}
        }}

        @keyframes fadeInRight {{
            from {{ opacity: 0; transform: translateX(50px); }}
            to {{ opacity: 1; transform: translateX(0); }}
        }}

        @keyframes zoomIn {{
            from {{ opacity: 0; transform: scale(0.9); }}
            to {{ opacity: 1; transform: scale(1); }}
        }}

        @keyframes fadeInUp {{
            from {{ opacity: 0; transform: translateY(50px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        .scene.active .description {{
            animation: fadeInUp 1s ease forwards;
        }}

        .scene.active .subtitle {{
            animation: fadeInUp 1s ease 0.5s forwards;
            opacity: 0;
        }}

        .scene.active .camera-info {{
            animation: fadeInLeft 0.8s ease forwards;
        }}

        /* 水印 */
        .watermark {{
            position: absolute;
            bottom: 50px;
            right: 50px;
            font-size: 24px;
            color: rgba(255, 255, 255, 0.3);
        }}
    </style>
</head>
<body data-composition-id="video" data-width="1080" data-height="1920" data-duration="{total_duration}" data-fps="30" data-start="0" data-no-timeline>
    {''.join(scene_divs)}

    <div class="watermark">DocToShortVideo AI</div>

    <script>
        const scenes = document.querySelectorAll('.scene');
        let currentScene = 0;

        function showScene(index) {{
            scenes.forEach((scene, i) => {{
                scene.classList.remove('active');
                if (i === index) {{
                    scene.classList.add('active');
                }}
            }});
        }}

        function play() {{
            if (currentScene < scenes.length) {{
                showScene(currentScene);
                const duration = parseInt(scenes[currentScene].dataset.duration) * 1000;
                currentScene++;
                setTimeout(play, duration);
            }}
        }}

        // 自动播放
        play();
    </script>
</body>
</html>'''

    return html


def generate_single_html(scene: Dict, scene_idx: int, task_id: str) -> str:
    """为单个镜头生成HTML"""
    description = scene.get("description", "")
    subtitle = scene.get("subtitle", "")
    camera_move = scene.get("camera_move", "固定镜头")
    duration = scene.get("duration", 10)

    bg_colors = ["#1a1a2e", "#2d3748", "#1e3a5f", "#4a1a55", "#1a4a3e"]
    bg_color = bg_colors[scene_idx % len(bg_colors)]

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>镜头 {scene_idx + 1}</title>
    <style>
        /* 系统字体声明：满足 HyperFrames 字体检查（无需字体文件） */
        @font-face {{
            font-family: 'Microsoft YaHei';
            src: local('Microsoft YaHei');
        }}

        @font-face {{
            font-family: 'PingFang SC';
            src: local('PingFang SC');
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            width: 1080px;
            height: 1920px;
            overflow: hidden;
            background-color: {bg_color};
            font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
        }}

        .container {{
            width: 100%;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }}

        .camera-info {{
            position: absolute;
            top: 100px;
            font-size: 28px;
            color: rgba(255, 255, 255, 0.4);
            letter-spacing: 4px;
        }}

        .description {{
            font-size: 42px;
            color: white;
            text-align: center;
            max-width: 900px;
            padding: 0 40px;
            line-height: 1.6;
            text-shadow: 2px 2px 8px rgba(0,0,0,0.5);
            animation: fadeInUp 1s ease forwards;
        }}

        .subtitle {{
            position: absolute;
            bottom: 300px;
            font-size: 52px;
            color: #ffd700;
            text-align: center;
            max-width: 900px;
            padding: 20px 40px;
            background: rgba(0, 0, 0, 0.6);
            border-radius: 10px;
            animation: fadeInUp 1s ease 0.5s forwards;
            opacity: 0;
        }}

        @keyframes fadeInUp {{
            from {{ opacity: 0; transform: translateY(50px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
    </style>
</head>
<body data-composition-id="video" data-width="1080" data-height="1920" data-duration="{duration}" data-fps="30" data-start="0" data-no-timeline>
    <div class="container">
        <div class="camera-info">{camera_move}</div>
        <div class="description">{description}</div>
        <div class="subtitle">{subtitle}</div>
    </div>
</body>
</html>'''

    return html
