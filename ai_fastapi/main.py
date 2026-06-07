from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from common import get_logger, get_config, get_videos_dir, get_htmls_dir, get_scripts_dir
from ai_fastapi.api import api_router, ws_router

logger = get_logger(__name__)
config = get_config()

app = FastAPI(title="DocToShortVideo API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")
app.include_router(ws_router, prefix="/api/v1")

try:
    get_videos_dir()
    app.mount("/static/videos", StaticFiles(directory=str(get_videos_dir())), name="videos")
    get_htmls_dir()
    app.mount("/static/htmls", StaticFiles(directory=str(get_htmls_dir())), name="htmls")
    get_scripts_dir()
    app.mount("/static/scripts", StaticFiles(directory=str(get_scripts_dir())), name="scripts")
except Exception as e:
    logger.warning(f"Could not mount static directories: {e}")


@app.get("/")
async def root():
    return {"message": "DocToShortVideo API", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.fastapi_host, port=config.fastapi_port)
