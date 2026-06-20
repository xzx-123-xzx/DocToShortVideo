import os
from dotenv import load_dotenv
from dataclasses import dataclass
from .path_utils import get_project_root


@dataclass
class Config:
    # LLM 模型配置
    llm_provider: str = "deepseek"
    deepseek_api_key: str = ""
    minmax_api_key: str = ""

    # FastAPI 服务配置
    fastapi_host: str = "0.0.0.0"
    fastapi_port: int = 8000

    # HyperFrames 渲染配置
    hyperframes_bin: str = "npx hyperframes"
    edge_browser_path: str = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    hyperframes_workers: int = 4
    hyperframes_gpu: bool = True

    # 输出目录配置
    output_base_dir: str = ""

    # 视频输出规格
    video_width: int = 1080
    video_height: int = 1920
    video_fps: int = 30
    video_max_duration: int = 60

    # 日志与调试
    log_level: str = "INFO"
    debug_mode: bool = False


_config: Config | None = None


def _parse_bool(value: str, default: bool) -> bool:
    """将字符串解析为布尔值"""
    if value is None:
        return default
    value = str(value).strip().lower()
    return value in ("true", "1", "yes", "on", "y")


def load_config() -> Config:
    global _config
    if _config is not None:
        return _config
    env_path = get_project_root() / ".env"
    load_dotenv(env_path)
    _config = Config(
        # LLM 模型配置
        llm_provider=os.getenv("LLM_PROVIDER", "deepseek"),
        deepseek_api_key=os.getenv("DEEPSEEK_API_KEY", ""),
        minmax_api_key=os.getenv("MINMAX_API_KEY", ""),

        # FastAPI 服务配置
        fastapi_host=os.getenv("FASTAPI_HOST", "0.0.0.0"),
        fastapi_port=int(os.getenv("FASTAPI_PORT", "8000")),

        # HyperFrames 渲染配置
        hyperframes_bin=os.getenv("HYPERFRAMES_BIN_PATH", "npx hyperframes"),
        edge_browser_path=os.getenv("EDGE_BROWSER_PATH", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        hyperframes_workers=int(os.getenv("HYPERFRAMES_WORKERS", "4")),
        hyperframes_gpu=_parse_bool(os.getenv("HYPERFRAMES_GPU"), True),

        # 输出目录配置
        output_base_dir=os.getenv("OUTPUT_BASE_DIR", ""),

        # 视频输出规格
        video_width=int(os.getenv("VIDEO_WIDTH", "1080")),
        video_height=int(os.getenv("VIDEO_HEIGHT", "1920")),
        video_fps=int(os.getenv("VIDEO_FPS", "30")),
        video_max_duration=int(os.getenv("VIDEO_MAX_DURATION", "60")),

        # 日志与调试
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        debug_mode=_parse_bool(os.getenv("DEBUG_MODE"), False),
    )
    return _config


def get_config() -> Config:
    return load_config()
