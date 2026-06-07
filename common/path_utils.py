import os
from pathlib import Path


def get_project_root() -> Path:
    return Path(__file__).parent.parent


def join_project_path(*paths: str) -> Path:
    return get_project_root().joinpath(*paths)


def ensure_dir_exists(path: Path | str) -> Path:
    path_obj = Path(path)
    path_obj.mkdir(parents=True, exist_ok=True)
    return path_obj


def get_outputs_dir() -> Path:
    return ensure_dir_exists(join_project_path("outputs"))


def get_videos_dir() -> Path:
    return ensure_dir_exists(join_project_path("outputs", "videos"))


def get_scripts_dir() -> Path:
    return ensure_dir_exists(join_project_path("outputs", "scripts"))


def get_htmls_dir() -> Path:
    return ensure_dir_exists(join_project_path("outputs", "htmls"))


def get_templates_dir() -> Path:
    return ensure_dir_exists(join_project_path("templates"))


def get_task_dir(task_id: str) -> Path:
    task_dir = join_project_path("outputs", "tasks", task_id)
    ensure_dir_exists(task_dir)
    return task_dir


def get_tests_dir() -> Path:
    return ensure_dir_exists(join_project_path("outputs", "tests"))
