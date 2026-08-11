"""
节点7：视频渲染
调用 HyperFrames CLI 渲染，使用 Edge 浏览器（固定路径）
使用 --browser-executable 参数，开启 GPU 硬件编码加速
渲染后的 mp4 统一输出到 ./outputs/ 目录
"""
from typing import Dict, Any, List
from pathlib import Path
import os
import subprocess
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger, get_videos_dir, get_tests_dir
from ai_langgraph.render_utils import EDGE_PATH, check_edge_browser, simple_render

logger = get_logger(__name__)


def get_hyperframes_project_dir(html_path: str, output_path: str) -> Path:
    """
    计算 HyperFrames 项目目录（需同时包含 composition HTML 和输出文件）

    HyperFrames CLI 要求 -c 指定的 entry 文件必须位于"项目目录"内，
    而项目目录默认是进程的工作目录（cwd）。应用若从其他目录启动
    （如 IDE、服务管理器），会导致 "Invalid composition path" 错误。
    因此渲染时显式将 cwd 设置为包含 HTML 与输出文件的最近公共目录。
    """
    try:
        common = Path(os.path.commonpath([
            Path(html_path).resolve(),
            Path(output_path).resolve(),
        ]))
        if common.is_file():
            common = common.parent
        return common
    except (ValueError, OSError):
        # 不同盘符等无法求公共路径时，退回 HTML 所在目录
        return Path(html_path).resolve().parent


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

        # 渲染前确保 HyperFrames 浏览器缓存可用（不再每次清空缓存，
        # 避免反复重新下载浏览器导致缓存损坏/渲染超时）
        ensure_hyperframes_browser()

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


def ensure_hyperframes_browser() -> None:
    """确保 HyperFrames 浏览器（chrome-headless-shell）缓存可用。

    注意：不要在每次渲染前执行 `browser clear`！
    HyperFrames 渲染只能使用其自行管理的 chrome-headless-shell，
    每次清空缓存都会强制重新下载约 100MB 的浏览器；若下载/解压
    被渲染超时打断，会留下不完整的缓存（只有 exe、缺少 pak/dll），
    后续渲染将报 "Failed to launch the browser process:
    Code: 3221225595 (0xC000007B)" 错误。
    正确做法：渲染前执行 `browser ensure`（缓存完好时几乎瞬时返回），
    仅当检测到缓存不完整时才强制重新下载。
    """
    npm_global_bin = get_npm_global_bin()
    if not npm_global_bin:
        logger.info("未找到 HyperFrames，跳过浏览器检查")
        return

    # 1) 查询浏览器路径，检查缓存是否完整（exe 同目录应有 pak/dll/dat 资源）
    need_force = False
    try:
        result = subprocess.run(
            f'"{npm_global_bin}" browser path',
            shell=True, capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=30
        )
        if result.returncode == 0 and result.stdout.strip():
            exe_path = Path(result.stdout.strip().splitlines()[-1].strip())
            if exe_path.exists():
                siblings = (
                    list(exe_path.parent.glob("*.pak"))
                    + list(exe_path.parent.glob("*.dll"))
                    + list(exe_path.parent.glob("*.dat"))
                )
                if not siblings:
                    need_force = True
                    logger.warning("HyperFrames 浏览器缓存不完整（缺少 pak/dll 资源），将强制重新下载")
    except Exception as e:
        logger.warning(f"查询 HyperFrames 浏览器路径失败: {e}")

    # 2) ensure（缓存完好时为快速空操作）；缓存损坏时用 --force 重新下载
    cmd_str = f'"{npm_global_bin}" browser ensure' + (" --force" if need_force else "")
    # 强制重新下载可能耗时较长（网络慢时 10 分钟以上），超时设置要足够大，
    # 否则中途打断又会留下不完整缓存
    ensure_timeout = 1800 if need_force else 300

    try:
        logger.info(f"确保 HyperFrames 浏览器可用: {cmd_str}")
        result = subprocess.run(
            cmd_str,
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=ensure_timeout
        )

        logger.info(f"browser ensure 返回码: {result.returncode}")
        if result.stdout:
            logger.info(f"stdout: {result.stdout[:1000]}")
        if result.stderr:
            logger.info(f"stderr: {result.stderr[:1000]}")

        if result.returncode == 0:
            logger.info("HyperFrames 浏览器就绪")
        else:
            logger.warning("HyperFrames browser ensure 失败，继续尝试渲染")

    except subprocess.TimeoutExpired:
        logger.warning("HyperFrames browser ensure 超时，继续尝试渲染")
    except Exception as e:
        logger.warning(f"HyperFrames browser ensure 异常: {e}，继续尝试渲染")


def get_npm_global_bin() -> Path:
    """获取 HyperFrames 可执行文件路径"""
    # 1) 优先通过 PATH 动态查找（where / which）
    try:
        if sys.platform == "win32":
            result = subprocess.run(
                "where hyperframes.cmd",
                shell=True, capture_output=True, text=True,
                encoding='utf-8', errors='replace', timeout=10
            )
        else:
            result = subprocess.run(
                "which hyperframes",
                shell=True, capture_output=True, text=True,
                timeout=10
            )
        if result.returncode == 0 and result.stdout.strip():
            found_path = Path(result.stdout.strip().splitlines()[0])
            if found_path.exists():
                logger.info(f"通过 PATH 找到 hyperframes: {found_path}")
                return found_path
    except Exception as e:
        logger.debug(f"通过 PATH 查找 hyperframes 失败: {e}")

    # 2) 通过 npm prefix -g 获取全局安装目录
    try:
        result = subprocess.run(
            "npm prefix -g",
            shell=True, capture_output=True, text=True,
            encoding='utf-8', errors='replace', timeout=10
        )
        if result.returncode == 0 and result.stdout.strip():
            npm_prefix = Path(result.stdout.strip())
            candidates = [
                npm_prefix / "hyperframes.cmd",
                npm_prefix / "hyperframes",
                npm_prefix / "node_modules" / ".bin" / "hyperframes.cmd",
            ]
            for path in candidates:
                if path.exists():
                    logger.info(f"通过 npm prefix 找到 hyperframes: {path}")
                    return path
    except Exception as e:
        logger.debug(f"通过 npm prefix 查找 hyperframes 失败: {e}")

    # 3) Windows 常见路径备选
    if sys.platform == "win32":
        common_paths = [
            Path("D:/OpenClaw/npm/hyperframes.cmd"),
            Path("D:/nodejs/node-v24.13.0-win-x64/hyperframes.cmd"),
            Path("D:/nodejs/hyperframes.cmd"),
            Path("C:/Program Files/nodejs/hyperframes.cmd"),
            Path("C:/Program Files/nodejs/node_modules/.bin/hyperframes.cmd"),
        ]
        for path in common_paths:
            if path.exists():
                logger.info(f"通过常见路径找到 hyperframes: {path}")
                return path

    return None


def render_with_hyperframes_cli(
    html_path: str,
    output_path: str
) -> bool:
    r"""
    使用 HyperFrames CLI 渲染视频

    正确命令格式（hyperframes render v0.7.104）：
    hyperframes render -c "<html_path>" -o "<output_path>" --workers 4 

    说明：
    - 使用 render 子命令（不存在 capture 命令）
    - -c 指定 composition HTML 文件路径
    - -o 指定输出 MP4 路径
    - --workers 4 并行渲染 worker 数
    - 不支持 --browser-executable 和 --no-sandbox（HyperFrames 自行管理浏览器）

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

    # 项目目录：同时包含 HTML 与输出文件的最近公共目录。
    # HyperFrames 把进程 cwd 当作项目目录，并要求 entry 文件位于其内部；
    # 若 cwd 不对，会报 "Invalid composition path: Entry file must stay
    # inside the project directory"
    project_dir = get_hyperframes_project_dir(html_path, output_path)

    # HyperFrames 会把 -c/-o 的值直接拼接到项目目录下解析，
    # 传绝对路径会被错误拼接成 "<项目目录>\D:\..." 导致 Entry file not found，
    # 因此必须使用相对于项目目录的路径（统一正斜杠）
    try:
        html_rel = Path(html_path).resolve().relative_to(project_dir).as_posix()
        output_rel = Path(output_path).resolve().relative_to(project_dir).as_posix()
    except ValueError:
        logger.error(f"HTML 或输出路径不在项目目录 {project_dir} 内，无法渲染")
        return False

    # 构建命令字符串
    # 使用 render 子命令，-c 指定 composition HTML 文件，-o 指定输出
    cmd_str = f'"{npm_global_bin}" render -c "{html_rel}" -o "{output_rel}" --workers 4'

    logger.info(f"检测到 HyperFrames: {npm_global_bin}")
    logger.info(f"项目目录: {project_dir}")
    logger.info(f"执行命令: {cmd_str}")

    try:
        result = subprocess.run(
            cmd_str,
            shell=True,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=900,
            cwd=str(project_dir)
        )

        logger.info(f"返回码: {result.returncode}")
        if result.stdout:
            logger.info(f"stdout: {result.stdout[:2000]}")
        if result.stderr:
            logger.error(f"stderr: {result.stderr[:2000]}")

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
