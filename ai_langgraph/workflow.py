from typing import Dict, Any
from langgraph.graph import StateGraph, START, END
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from common import get_logger
from ai_langgraph.nodes import (
    document_loader,
    document_cleaner,
    content_understanding,
    plot_generator,
    storyboard_structurer,
    html_generator,
    video_renderer,
    output_node,
)

logger = get_logger(__name__)


def build_workflow():
    graph = StateGraph(dict)
    graph.add_node("document_loader", document_loader)
    graph.add_node("document_cleaner", document_cleaner)
    graph.add_node("content_understanding", content_understanding)
    graph.add_node("plot_generator", plot_generator)
    graph.add_node("storyboard_structurer", storyboard_structurer)
    graph.add_node("html_generator", html_generator)
    graph.add_node("video_renderer", video_renderer)
    graph.add_node("output_node", output_node)
    graph.add_edge(START, "document_loader")
    graph.add_edge("document_loader", "document_cleaner")
    graph.add_edge("document_cleaner", "content_understanding")
    graph.add_edge("content_understanding", "plot_generator")
    graph.add_edge("plot_generator", "storyboard_structurer")
    graph.add_edge("storyboard_structurer", "html_generator")
    graph.add_edge("html_generator", "video_renderer")
    graph.add_edge("video_renderer", "output_node")
    graph.add_edge("output_node", END)
    return graph.compile()


workflow_app = build_workflow()
