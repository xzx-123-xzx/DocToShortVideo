"""
HyperFrames 渲染工具模块
提供基于 Edge 浏览器的视频渲染功能
"""
import subprocess
from pathlib import Path
from typing import List, Optional
import sys
import os

sys.path.append(str(Path(__file__).parent.parent))
from common.config import get_config

# 从配置中读取 Edge 浏览器路径，支持 .env 自定义
_config = get_config()
EDGE_PATH = _config.edge_browser_path


def check_edge_browser() -> bool:
    """检查 Edge 浏览器是否存在"""
    return Path(EDGE_PATH).exists()


def render_html_to_video(
    html_path: str,
    output_path: str,
    duration: int = 5,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    gpu: bool = True
) -> bool:
    """
    使用 HyperFrames CLI 渲染 HTML 为 MP4 视频
    
    Args:
        html_path: HTML 文件路径
        output_path: 输出 MP4 文件路径
        duration: 视频时长（秒）
        width: 视频宽度
        height: 视频高度
        fps: 帧率
        gpu: 是否启用 GPU 硬件加速
    
    Returns:
        bool: 渲染是否成功
    """
    if not check_edge_browser():
        print(f"警告: Edge 浏览器未找到: {EDGE_PATH}")
        return False
    
    # 构建 HyperFrames 命令
    cmd = [
        "npx", "hyperframes",
        "--input", html_path,
        "--output", output_path,
        "--duration", str(duration),
        "--width", str(width),
        "--height", str(height),
        "--fps", str(fps),
        "--browser-executable", EDGE_PATH,
    ]
    
    if gpu:
        cmd.append("--gpu")
    
    try:
        print(f"执行命令: {' '.join(cmd)}")
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=duration + 30
        )
        
        if result.returncode == 0:
            print(f"渲染成功: {output_path}")
            return True
        else:
            print(f"渲染失败: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"渲染超时: {html_path}")
        return False
    except Exception as e:
        print(f"渲染异常: {e}")
        return False


def render_html_with_playwright(
    html_path: str,
    output_path: str,
    duration: int = 5,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30
) -> bool:
    """
    使用 Playwright 直接渲染 HTML 为视频（备选方案）
    
    Args:
        html_path: HTML 文件路径
        output_path: 输出 MP4 文件路径
        duration: 视频时长（秒）
        width: 视频宽度
        height: 视频高度
        fps: 帧率
    
    Returns:
        bool: 渲染是否成功
    """
    try:
        from playwright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            browser = p.chromium.launch(
                executable_path=EDGE_PATH,
                headless=True
            )
            page = browser.new_page(viewport={"width": width, "height": height})
            page.goto(f"file:///{html_path.replace(chr(92), '/')}")
            page.wait_for_timeout(duration * 1000)
            
            # 截图序列
            frames = []
            for i in range(duration * fps):
                page.screenshot()
                page.wait_for_timeout(1000 // fps)
            
            browser.close()
            
        # 使用 FFmpeg 将图片合成为视频
        return convert_frames_to_video(frames, output_path, fps)
        
    except Exception as e:
        print(f"Playwright 渲染失败: {e}")
        return False


def convert_frames_to_video(
    frames: List[str],
    output_path: str,
    fps: int = 30
) -> bool:
    """
    将图片帧合成为视频
    
    Args:
        frames: 图片路径列表
        output_path: 输出视频路径
        fps: 帧率
    
    Returns:
        bool: 是否成功
    """
    if not frames:
        return False
    
    # 创建临时目录存储帧
    import tempfile
    import shutil
    temp_dir = Path(tempfile.mkdtemp())
    
    try:
        # 复制帧到临时目录
        for i, frame in enumerate(frames):
            shutil.copy(frame, temp_dir / f"frame_{i:04d}.png")
        
        # 使用 FFmpeg 合成视频
        cmd = [
            "ffmpeg",
            "-framerate", str(fps),
            "-i", str(temp_dir / "frame_%04d.png"),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-y",
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0
        
    except Exception as e:
        print(f"视频合成失败: {e}")
        return False
    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir, ignore_errors=True)


def simple_render(
    html_path: str,
    output_path: str,
    duration: int = 5,
    width: int = 1080,
    height: int = 1920
) -> bool:
    """
    简单渲染方案：直接用 FFmpeg 生成纯色视频（无浏览器依赖）
    
    Args:
        html_path: HTML 文件路径（实际不使用）
        output_path: 输出 MP4 文件路径
        duration: 视频时长（秒）
        width: 视频宽度
        height: 视频高度
    
    Returns:
        bool: 是否成功
    """
    try:
        # 从 HTML 提取背景颜色
        bg_color = extract_bg_color_from_html(html_path)
        
        cmd = [
            "ffmpeg",
            "-f", "lavfi",
            "-i", f"color=c={bg_color}:s={width}x{height}:r=30",
            "-f", "lavfi",
            "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-t", str(duration),
            "-c:v", "libx264",
            "-c:a", "aac",
            "-shortest",
            "-y",
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0
        
    except Exception as e:
        print(f"简单渲染失败: {e}")
        return False


def extract_bg_color_from_html(html_path: str) -> str:
    """从 HTML 文件提取背景颜色"""
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        import re
        # 匹配 background-color: #xxx 或 background: #xxx
        patterns = [
            r'background-color:\s*#?([0-9a-fA-F]{6})',
            r'background:\s*#?([0-9a-fA-F]{6})',
            r'bg-color:\s*#?([0-9a-fA-F]{6})'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1)
                
    except:
        pass
    
    return "1a1a2e"  # 默认深蓝色


if __name__ == "__main__":
    # 测试代码
    print(f"Edge 浏览器路径: {EDGE_PATH}")
    print(f"Edge 存在: {check_edge_browser()}")
