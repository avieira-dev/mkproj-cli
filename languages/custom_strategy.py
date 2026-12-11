"""
FILE: languages/custom_strategy.py
DESCRIPTION: Strategy for bootstrapping projects with custom directory and file structures.
RESPONSIBILITIES:
  - Validate every custom path inside the project directory before writing anything
  - Reject files that resolve to the project directory itself
  - Create the project directory, the custom directories and the custom files
"""

from pathlib import Path
from utils import (
    create_directory, 
    create_file,
    resolve_inside,
    UnsafePathError
)


def setup_custom(name, dirs, files) -> str:
    base_dir = Path(name)

    resolved_dirs = [resolve_inside(base_dir, item) for item in dirs]
    resolved_files = [resolve_inside(base_dir, item) for item in files]

    project_resolved = base_dir.resolve()

    for item, path in zip(files, resolved_files):
        if path == project_resolved:
            raise UnsafePathError(f'File path points to the project directory itself: {item}')

    create_directory(project_resolved)

    for path in resolved_dirs:
        create_directory(path)

    for path in resolved_files:
        create_file(path)

    return name