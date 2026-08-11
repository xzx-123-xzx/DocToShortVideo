try:
    from ai_fastapi.api.routes import router as api_router
except ImportError:
    api_router = None

try:
    from ai_fastapi.api.websocket import router as ws_router
except ImportError:
    ws_router = None
