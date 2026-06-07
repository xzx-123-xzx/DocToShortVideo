"""
节点7：视频渲染
调用 HyperFrames CLI 渲染，使用 Edge 浏览器（固定路径）
使用 --browser-executable 参数，开启 GPU 硬件编码加速
渲染后的 mp4 统一输出到 ./outputs/ 目录
"""
from typing import Dict, Any, List
from pathlib import Path
import subprocess
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger, get_videos_dir, get_tests_dir
from ai_langgraph.render_utils import EDGE_PATH, check_edge_browser, simple_render

logger = get_logger(__name__)


def video_renderer(state: Dict[str, Any]) -> Dict[str, Any]:
    """节点7：视频渲染"""
    logger.info("Node 7: Rendering video")
    state["progress"] = 85
    state["current_node"] = "video_renderer"
    state["message"] = "正在渲染视频..."

    try:
        task_id = state.get("task_id", "unknown")
        html_path = state.get("html_path", "")
        storyboard = state.get("storyboard", {})
        scenes = storyboard.get("scenes", [])
        total_duration = storyboard.get("total_duration", 45)

        if not html_path:
            raise ValueError("没有找到 HTML 文件")

        videos_dir = get_videos_dir()
        videos_dir.mkdir(parents=True, exist_ok=True)

        output_path = str(videos_dir / f"{task_id}.mp4")

        logger.info(f"HTML path: {html_path}")
        logger.info(f"Output path: {output_path}")
        logger.info(f"Edge browser: {EDGE_PATH}, exists: {check_edge_browser()}")

        # 先清理 HyperFrames 浏览器缓存，避免使用自带 chrome-headless-shell
        clear_hyperframes_cache()

        # 尝试使用 HyperFrames CLI
        success = render_with_hyperframes_cli(
            html_path=html_path,
            output_path=output_path
        )

        if not success:
            # 如果 HyperFrames 失败，使用简单渲染
            logger.warning("HyperFrames CLI 渲染失败，使用简单渲染方案")
            success = simple_render(
                html_path=html_path,
                output_path=output_path,
                duration=total_duration
            )

        if not success:
            raise RuntimeError("视频渲染失败")

        state["video_path"] = output_path
        state["progress"] = 95
        logger.info(f"Video rendered successfully: {output_path}")

        return state

    except Exception as e:
        logger.error(f"Error rendering video: {e}")
        import traceback
        traceback.print_exc()
        raise


def clear_hyperframes_cache() -> None:
    """清理 HyperFrames 浏览器缓存，避免使用自带 chrome-headless-shell"""
    npm_global_bin = get_npm_global_bin()
    if not npm_global_bin:
        logger.info("未找到 HyperFrames，跳过缓存清理")
        return

    try:
        cmd_str = f'"{npm_global_bin}" browser clear'
        logger.info(f"清理 HyperFrames 缓存: {cmd_str}")

        result = subprocess.run(
            cmd_str,
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=60
        )

        logger.info(f"缓存清理返回码: {result.returncode}")
        if result.stdout:
            logger.info(f"stdout: {result.stdout}")
        if result.stderr:
            logger.info(f"stderr: {result.stderr}")

        if result.returncode == 0:
            logger.info("HyperFrames 缓存清理成功")
        else:
            logger.warning("HyperFrames 缓存清理失败，但继续尝试渲染")

    except subprocess.TimeoutExpired:
        logger.warning("HyperFrames 缓存清理超时，但继续尝试渲染")
    except Exception as e:
        logger.warning(f"HyperFrames 缓存清理异常: {e}，但继续尝试渲染")


def get_npm_global_bin() -> Path:
    """获取 npm 全局安装路径"""
    # Windows 常见路径备选 - 优先检测用户已安装的路径
    if sys.platform == "win32":
        common_paths = [
            Path("D:/nodejs/node-v24.13.0-win-x64/hyperframes.cmd"),
            Path("D:/nodejs/hyperframes.cmd"),
            Path("C:/Program Files/nodejs/hyperframes.cmd"),
            Path("C:/Program Files/nodejs/node_modules/.bin/hyperframes.cmd"),
        ]
        for path in common_paths:
            if path.exists():
                logger.info(f"找到 hyperframes.cmd: {path}")
                return path

    return None


def render_with_hyperframes_cli(
    html_path: str,
    output_path: str
) -> bool:
    r"""
    使用 HyperFrames CLI 渲染视频

    正确命令格式：
    "D:\nodejs\node-v24.13.0-win-x64\hyperframes.cmd" capture "file:///D:\xxx.html" -o "D:\xxx.mp4" --browser-executable "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --no-sandbox --workers 4 --gpu

    Args:
        html_path: HTML 文件路径
        output_path: 输出 MP4 文件路径

    Returns:
        bool: 渲染是否成功
    """
    # 尝试获取 hyperframes 可执行文件
    npm_global_bin = get_npm_global_bin()

    if not npm_global_bin:
        logger.error("未找到 HyperFrames CLI")
        return False

    # Windows: 转换为正斜杠路径
    html_path_fs = html_path.replace("\\", "/")
    output_path_fs = output_path.replace("\\", "/")
    edge_path_fs = EDGE_PATH.replace("\\", "/")

    # 将 HTML 路径转换为 file:/// URL 格式（HyperFrames 要求）
    html_file_url = f"file:///{html_path_fs}"

    # 构建命令字符串，用引号包裹路径
    # 必须使用 capture 命令 + file:// 协议
    # 必须添加 --no-sandbox 禁用沙箱，避免下载浏览器问题
    # 必须使用 --browser-executable 指定本机 Edge 路径
    # 添加 --workers 4 --gpu 提升渲染速度 3-5 倍
    cmd_str = f'"{npm_global_bin}" capture "{html_file_url}" -o "{output_path_fs}" --browser-executable "{edge_path_fs}" --no-sandbox --workers 4 --gpu'

    logger.info(f"检测到 HyperFrames: {npm_global_bin}")
    logger.info(f"执行命令: {cmd_str}")

    try:
        result = subprocess.run(
            cmd_str,
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=120
        )

        logger.info(f"返回码: {result.returncode}")
        if result.stdout:
            logger.info(f"stdout: {result.stdout[:500]}")
        if result.stderr:
            logger.error(f"stderr: {result.stderr[:500]}")

        if result.returncode == 0:
            logger.info(f"HyperFrames 渲染成功: {output_path}")
            return True
        else:
            logger.error(f"HyperFrames 渲染失败")
            return False

    except subprocess.TimeoutExpired:
        logger.error("HyperFrames 渲染超时")
        return False
    except FileNotFoundError:
        logger.error("HyperFrames CLI 未找到")
        return False
    except Exception as e:
        logger.error(f"HyperFrames 渲染异常: {e}")
        return False


def render_with_playwright(
    html_path: str,
    output_path: str,
    duration: int = 45
) -> bool:
    """
    使用 Playwright 直接渲染视频（备选方案）

    Args:
        html_path: HTML 文件路径
        output_path: 输出 MP4 文件路径
        duration: 视频时长（秒）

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

            page = browser.new_page(
                viewport={"width": 1080, "height": 1920}
            )

            # 转换为 file URL
            html_url = f"file:///{html_path.replace(chr(92), '/')}"
            logger.info(f"打开页面: {html_url}")

            page.goto(html_url)
            page.wait_for_timeout(duration * 1000)

            # 截图
            page.screenshot(path=output_path, full_page=True)

            browser.close()

        logger.info(f"Playwright 截图成功: {output_path}")
        return True

    except Exception as e:
        logger.error(f"Playwright 渲染失败: {e}")
        return False


def concat_videos(video_paths: List[str], output_path: str) -> bool:
    """
    合并多个视频

    Args:
        video_paths: 视频路径列表
        output_path: 输出路径

    Returns:
        bool: 是否成功
    """
    if not video_paths:
        return False

    if len(video_paths) == 1:
        # 只有一个视频，直接复制
        import shutil
        shutil.copy(video_paths[0], output_path)
        return True

    # 创建文件列表
    videos_dir = Path(video_paths[0]).parent
    list_file = videos_dir / "concat_list.txt"

    with open(list_file, "w", encoding="utf-8") as f:
        for video in video_paths:
            f.write(f"file '{video}'\n")

    try:
        cmd = [
            "ffmpeg",
            "-f", "concat",
            "-safe", "0",
            "-i", str(list_file),
            "-c", "copy",
            "-y",
            output_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0:
            logger.info(f"视频合并成功: {output_path}")
            return True
        else:
            logger.error(f"视频合并失败: {result.stderr}")
            return False

    except Exception as e:
        logger.error(f"视频合并异常: {e}")
        return False
    finally:
        # 清理临时文件
        if list_file.exists():
            list_file.unlink()
