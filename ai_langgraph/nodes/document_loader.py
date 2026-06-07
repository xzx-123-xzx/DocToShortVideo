from typing import Dict, Any
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from common import get_logger, DocumentLoadError

logger = get_logger(__name__)


def document_loader(state: Dict[str, Any]) -> Dict[str, Any]:
    logger.info("Node 1: Loading document")
    state["progress"] = 5
    state["current_node"] = "document_loader"
    state["message"] = "正在加载文档..."
    try:
        # 兼容两种键名：document_path（API传入）和 file_path
        document_path = state.get("document_path", "") or state.get("file_path", "")
        if not document_path:
            raise DocumentLoadError("No document path provided")

        path = Path(document_path)

        if not path.exists():
            raise DocumentLoadError(f"Document not found: {document_path}")

        if path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(path))
            docs = loader.load()
            full_text = "\n".join([doc.page_content for doc in docs])
        elif path.suffix.lower() in (".docx", ".doc"):
            loader = Docx2txtLoader(str(path))
            docs = loader.load()
            full_text = "\n".join([doc.page_content for doc in docs])
        else:
            # 直接读取文本文件，更可靠
            with open(path, "r", encoding="utf-8") as f:
                full_text = f.read()

        state["document_text"] = full_text
        logger.info(f"Document loaded successfully, length: {len(full_text)} characters")
        return state

    except Exception as e:
        logger.error(f"Error loading document: {e}")
        import traceback
        traceback.print_exc()
        raise DocumentLoadError(str(e))
