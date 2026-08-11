from langchain_openai import ChatOpenAI
from .config import get_config
from .logger import get_logger
import os

logger = get_logger(__name__)


def get_llm(provider: str | None = None):
    config = get_config()
    provider = provider or config.llm_provider
    
    logger.info(f"Initializing LLM with provider: {provider}")
    
    # 禁用系统代理（如果配置了
    os.environ['NO_PROXY'] = 'api.deepseek.com,api.minimax.chat,api.minimaxi.com'
    os.environ['no_proxy'] = 'api.deepseek.com,api.minimax.chat,api.minimaxi.com'
    
    if provider == "deepseek":
        api_key = config.deepseek_api_key
        if not api_key or api_key == "your_deepseek_api_key_here":
            raise ValueError(
                "DeepSeek API Key 未配置！请在 .env 文件中设置 DEEPSEEK_API_KEY\n"
                "获取方式：访问 https://platform.deepseek.com/ 注册并获取 API Key"
            )
        logger.info("Using DeepSeek API")
        return ChatOpenAI(
            model="deepseek-v4-pro",
            api_key=api_key,
            base_url="https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
            temperature=0.7,
            timeout=30,
            max_retries=2,
        )
    elif provider == "minmax":
        api_key = config.minmax_api_key
        if not api_key or api_key == "your_minmax_api_key_here":
            raise ValueError(
                "Minmax API Key 未配置！请在 .env 文件中设置 MINMAX_API_KEY\n"
                "获取方式：访问 https://api.minimax.chat/ 注册并获取 API Key"
            )
        logger.info("Using Minmax API")
        return ChatOpenAI(
            model="abab6.5s-chat",
            api_key=api_key,
            base_url="https://api.minimax.chat/v1",
            temperature=0.7,
            timeout=30,
            max_retries=2,
        )
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")