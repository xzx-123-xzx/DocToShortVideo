class DocToVideoError(Exception):
    pass


class DocumentLoadError(DocToVideoError):
    pass


class TaskNotFoundError(DocToVideoError):
    pass


class LLMCallError(DocToVideoError):
    pass


class VideoRenderError(DocToVideoError):
    pass
