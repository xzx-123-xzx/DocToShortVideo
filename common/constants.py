class TaskStatus:
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"


class NodeNames:
    DOCUMENT_LOADER = "document_loader"
    DOCUMENT_CLEANER = "document_cleaner"
    CONTENT_UNDERSTANDING = "content_understanding"
    PLOT_GENERATOR = "plot_generator"
    STORYBOARD_STRUCTURER = "storyboard_structurer"
    HTML_GENERATOR = "html_generator"
    VIDEO_RENDERER = "video_renderer"
    OUTPUT_NODE = "output_node"
