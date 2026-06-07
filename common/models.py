from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4
from pydantic import BaseModel, Field


class Dialogue(BaseModel):
    speaker: str = Field(description="说话的角色名")
    text: str = Field(description="台词内容")


class Content(BaseModel):
    subtitle: str = Field(description="场景字幕描述")
    dialogue: Optional[Dialogue] = Field(default=None, description="对话内容")


class Background(BaseModel):
    type: str = Field(default="color", description="背景类型")
    value: str = Field(default="#1a1a2e", description="背景颜色值")


class Scene(BaseModel):
    scene_id: int = Field(description="场景编号")
    duration: float = Field(description="场景时长（秒）")
    type: str = Field(default="dialogue", description="场景类型")
    background: Background = Field(default_factory=Background)
    content: Content = Field(description="场景内容")


class GlobalConfig(BaseModel):
    font_family: str = Field(default="Noto Sans SC")
    font_size: int = Field(default=48)
    subtitle_color: str = Field(default="#ffffff")


class StoryboardSchema(BaseModel):
    title: str = Field(description="短剧标题")
    total_duration: float = Field(description="总时长（秒）")
    resolution: str = Field(default="1080x1920")
    aspect_ratio: str = Field(default="9:16")
    scenes: List[Scene] = Field(description="场景列表")
    global_config: GlobalConfig = Field(default_factory=GlobalConfig)


@dataclass
class StoryboardScene:
    scene_id: int
    duration: float
    scene_type: str = "dialogue"
    background: dict = field(default_factory=dict)
    characters: list = field(default_factory=list)
    content: dict = field(default_factory=dict)


@dataclass
class Storyboard:
    title: str
    total_duration: float
    resolution: str = "1080x1920"
    aspect_ratio: str = "9:16"
    scenes: List[StoryboardScene] = field(default_factory=list)
    global_config: dict = field(default_factory=dict)


@dataclass
class TaskState:
    task_id: str
    status: str
    progress: int = 0
    current_node: str = ""
    message: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    error: Optional[str] = None
    document_path: str = ""
    storyboard: Optional[Storyboard] = None
    html_paths: List[str] = field(default_factory=list)
    video_path: str = ""


def create_task_state() -> TaskState:
    return TaskState(
        task_id=str(uuid4()),
        status="pending",
        progress=0,
    )
