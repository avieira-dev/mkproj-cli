"""
FILE: tests/test_file_system.py
DESCRIPTION: Tests for the path and file helpers in utils/file_system.py.
RESPONSIBILITIES:
  - Validate project names (single, plain directory names)
  - Resolve user-provided paths safely inside a base directory
  - Create files without truncating them and with their parent directories
"""

import pytest

from utils import (
    UnsafePathError,
    create_file,
    resolve_inside,
    validate_project_name,
)


# --- validate_project_name ---
@pytest.mark.parametrize('name', ['demo', 'my-app', 'my_app', 'App2'])
def test_validate_project_name_accepts_plain_names(name):
    validate_project_name(name)


@pytest.mark.parametrize('name', ['', '.', '..'])
def test_validate_project_name_rejects_special_names(name):
    with pytest.raises(UnsafePathError, match='cannot be empty'):
        validate_project_name(name)


@pytest.mark.parametrize('name', ['a/b', '../x', '/tmp/x', 'demo/'])
def test_validate_project_name_rejects_path_separators(name):
    with pytest.raises(UnsafePathError, match='path separators'):
        validate_project_name(name)


# --- resolve_inside ---
@pytest.mark.parametrize('user_path, expected', [
    ('src/main.py', 'src/main.py'),
    ('src/../README.md', 'README.md'),
])
def test_resolve_inside_returns_normalized_path(tmp_path, user_path, expected):
    result = resolve_inside(tmp_path, user_path)

    assert result == tmp_path.resolve() / expected


def test_resolve_inside_accepts_the_base_directory_itself(tmp_path):
    assert resolve_inside(tmp_path, '.') == tmp_path.resolve()


def test_resolve_inside_rejects_absolute_path_inside_base(tmp_path):
    absolute_inside = str(tmp_path / 'src' / 'a')

    with pytest.raises(UnsafePathError, match='Absolute paths'):
        resolve_inside(tmp_path, absolute_inside)


def test_resolve_inside_rejects_absolute_path_outside_base(tmp_path):
    with pytest.raises(UnsafePathError, match='Absolute paths'):
        resolve_inside(tmp_path, '/etc/x')


@pytest.mark.parametrize('user_path', ['../x', 'a/../../x', '../proj-evil/x'])
def test_resolve_inside_rejects_paths_that_escape_base(tmp_path, user_path):
    base = tmp_path / 'proj'

    with pytest.raises(UnsafePathError, match='escapes'):
        resolve_inside(base, user_path)


# --- create_file ---
def test_create_file_creates_missing_parent_directories(tmp_path):
    target = tmp_path / 'a' / 'b' / 'c.txt'

    create_file(target)

    assert target.is_file()


def test_create_file_does_not_truncate_existing_file(tmp_path):
    target = tmp_path / 'keep.txt'
    target.write_text('important')

    create_file(target)

    assert target.read_text() == 'important'