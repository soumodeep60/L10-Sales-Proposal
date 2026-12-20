"""Day 3 · loads your tools from projects/<id>/tools.py.

That file must define TOOLS (a list of @tool functions, the risky one last) and may define mock_plan().
"""
import importlib.util
from functools import lru_cache

from . import config
from .project import load_project


@lru_cache(maxsize=None)
def load_tools(project_id: str | None = None):
    project = load_project(project_id)
    path = config.PROJECTS_DIR / project.id / "tools.py"
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing: add the L10 tools.py project module")
    spec = importlib.util.spec_from_file_location(f"project_tools_{project.id.replace('-', '_')}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    tools = list(module.TOOLS)
    names = [t.name for t in tools]
    if project.risky_action not in names:
        raise ValueError(f"risky_action '{project.risky_action}' in project.yaml is not one of the tools {names}")
    return project, tools, getattr(module, "mock_plan", None)
