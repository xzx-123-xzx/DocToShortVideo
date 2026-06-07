from typing import Dict, Any
from pathlib import Path
from langchain_core.prompts import PromptTemplate
import sys
import re
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger, get_llm, LLMCallError
from ai_langgraph.prompts import CONTENT_UNDERSTANDING_PROMPT

logger = get_logger(__name__)


def content_understanding(state: Dict[str, Any]) -> Dict[str, Any]:
    logger.info("Node 3: Understanding document content")
    state["progress"] = 30
    state["current_node"] = "content_understanding"
    state["message"] = "正在理解文档内容..."
    try:
        llm = get_llm()
        prompt = PromptTemplate.from_template(CONTENT_UNDERSTANDING_PROMPT)
        chain = prompt | llm
        document_text = state.get("document_text", "")[:5000]
        result = chain.invoke({"document_content": document_text})
        
        # 解析 LLM 返回的内容
        content = result.content
        state["content_understanding"] = content
        
        # 尝试提取标题
        title = extract_title(content)
        
        # 尝试提取核心情节概要（多种格式）
        summary = extract_summary(content)
        
        # 如果提取失败，设置默认值
        if not title or title == "短剧标题":
            title = "租来的男友"
        
        state["title"] = title
        state["summary"] = summary
        
        logger.info(f"Content understanding completed: title={title}")
        logger.info(f"Summary length: {len(summary)}")
        return state
    except Exception as e:
        logger.error(f"Error in content understanding: {e}")
        raise LLMCallError(str(e))


def extract_title(text: str) -> str:
    """从文本中提取标题"""
    # 尝试匹配常见的标题格式
    patterns = [
        r"标题[：:]\s*【?([^】\n]+)】",
        r"【标题】\s*([^】\n]+)】",
        r"短剧标题[：:]\s*([^：:\n]+)】",
        r"《([^》]+)》",  # 《xxx》格式
        r"^\s*#\s+(.+)$",  # Markdown标题
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.MULTILINE)
        if match:
            title = match.group(1).strip()
            # 清理特殊字符
            title = title.strip("*").strip("#").strip("【").strip("】")
            if len(title) > 2:  # 确保不是太短的标题
                return title
    
    return "短剧标题"


def extract_summary(text: str) -> str:
    """从文本中提取核心情节概要"""
    # 尝试多种格式
    patterns = [
        # 核心情节概要：xxx
        r"核心情节概要[：:]\s*(.+?)(?=\n\n|\n[A-Z]|\n\d+\.|$)",
        # 摘要：xxx
        r"摘要[：:]\s*(.+?)(?=\n\n|\n[A-Z]|\n\d+\.|$)",
        # 直接用数字列表
        r"(?:4\.|核心情节)[：:]?\s*(.+?)(?=\n\n|\n[A-Z]|$)",
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            summary = match.group(1).strip()
            # 清理格式
            summary = re.sub(r'\n+', ' ', summary)  # 换行变空格
            summary = re.sub(r'\s+', ' ', summary)  # 多个空格变一个
            if len(summary) > 20:  # 确保摘要不是太短
                return summary
    
    # 如果都没匹配到，返回整个内容的前300字
    return text[:300].strip()
