"""
FILE: utils/file_system.py
DESCRIPTION: Core utility for file and directory manipulation.
RESPONSIBILITIES:
  - Create project directory structures recursively
  - Resolve user-provided paths safely inside a base directory
  - Load and parse project templates using string substitution
  - Write final processed content to disk with UTF-8 encoding
  - Resolve absolute paths for templates regardless of execution context
  - Validate project names as single, plain directory names
"""

import os
from pathlib import Path
from string import Template


class UnsafePathError(ValueError):
    """A user-provided path would end up outside the project root."""

def create_directory(path):
    os.makedirs(path, exist_ok=True)

def create_file(file: str | Path) -> None:
    file_path = Path(file)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.touch(exist_ok=True)

def resolve_inside(base_dir: Path, user_path: str) -> Path:
    """Return the absolute path of user_path inside base_dir, or raise UnsafePathError."""

    base_resolved = base_dir.resolve()

    if Path(user_path).is_absolute():
        raise UnsafePathError(f'Absolute paths are not allowed: {user_path}')

    candidate = (base_resolved / user_path).resolve()

    if not candidate.is_relative_to(base_resolved):
        raise UnsafePathError(f'Path escapes the project directory: {user_path}')

    return candidate

def validate_project_name(name: str) -> None:
    """Raise UnsafePathError unless name is a single, plain directory name."""

    invalid_names = {'', '.', '..'}
    if name in invalid_names:
        raise UnsafePathError(f'Project name cannot be empty, "." or "..": {name}')

    if name != Path(name).name:
        raise UnsafePathError(f'Project name cannot contain path separators: {name}')

def create_from_template(template_rel_path, target_path, variables):
    base_dir = Path(__file__).resolve().parent.parent
    full_template_path = base_dir / "templates" / template_rel_path

    if not full_template_path.exists():
        raise FileNotFoundError(f"Template not found: {full_template_path}")

    content = full_template_path.read_text(encoding='utf-8')
    template = Template(content)  
    final_output = template.substitute(variables)

    with open(target_path, 'w', encoding='utf-8') as f:
        f.write(final_output)