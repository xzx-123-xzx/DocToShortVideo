from typing import Dict, Any
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger

logger = get_logger(__name__)


def document_cleaner(state: Dict[str, Any]) -> Dict[str, Any]:
    logger.info("Node 2: Cleaning and splitting document")
    state["progress"] = 15
    state["current_node"] = "document_cleaner"
    state["message"] = "正在清洗和切分文档..."
    document_text = state.get("document_text", "")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        separators=["\n\n", "\n", "。", "！", "？", " ", ""],
    )
    chunks = text_splitter.split_text(document_text)
    state["chunks"] = chunks
    state["document_chunks"] = chunks  # 兼容两种字段名
    logger.info(f"Document split into {len(chunks)} chunks")
    return state
