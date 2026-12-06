"""
FILE: utils/project_context.py
DESCRIPTION: Immutable data container for the choices collected during project creation.
RESPONSIBILITIES:
  - Group every user choice (name, author, license, Docker...) in a single object
  - Force keyword-only construction to prevent positional argument mistakes
  - Block changes after creation, so generators cannot alter user choices
"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class ProjectContext:
    name: str
    author: str
    email: str
    license: str
    year: str
    docker: bool
    readme_title: str
    readme_description: str
    readme_overview: str
    go_module: str | None = None
    java_domain: str | None = None
    java_gui_choice: str | None = None