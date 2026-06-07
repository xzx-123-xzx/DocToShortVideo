import os
from dotenv import load_dotenv
from dataclasses import dataclass
from .path_utils import get_project_root


@dataclass
class Config:
    llm_provider: str = "deepseek"
    deepseek_api_key: str = ""
    minmax_api_key: str = ""
    fastapi_host: str = "0.0.0.0"
    fastapi_port: int = 8000
    hyperframes_bin: str = "npx hyperframes"
    output_base_dir: str = ""


_config: Config | None = None


def load_config() -> Config:
    global _config
    if _config is not None:
        return _config
    env_path = get_project_root() / ".env"
    load_dotenv(env_path)
    _config = Config(
        llm_provider=os.getenv("LLM_PROVIDER", "deepseek"),
        deepseek_api_key=os.getenv("DEEPSEEK_API_KEY", ""),
        minmax_api_key=os.getenv("MINMAX_API_KEY", ""),
        fastapi_host=os.getenv("FASTAPI_HOST", "0.0.0.0"),
        fastapi_port=int(os.getenv("FASTAPI_PORT", "8000")),
        hyperframes_bin=os.getenv("HYPERFRAMES_BIN_PATH", "npx hyperframes"),
        output_base_dir=os.getenv("OUTPUT_BASE_DIR", ""),
    )
    return _config


def get_config() -> Config:
    return load_config()
