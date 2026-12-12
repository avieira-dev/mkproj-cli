"""
FILE: tests/test_custom_strategy.py
DESCRIPTION: Tests for the custom structure strategy in languages/custom_strategy.py.
RESPONSIBILITIES:
  - Create the project directory, the custom directories and the custom files
  - Reject paths that point outside the project before writing anything
  - Never truncate files that already exist
"""

import pytest

from languages import setup_custom
from utils import UnsafePathError


def test_setup_custom_always_creates_project_directory(tmp_path):
    project = tmp_path / 'demo'

    setup_custom(str(project), [], [])

    assert project.is_dir()


def test_setup_custom_creates_declared_structure(tmp_path):
    project = tmp_path / 'demo'

    setup_custom(str(project), ['docs'], ['src/main.py', 'README.md'])

    assert (project / 'docs').is_dir()
    assert (project / 'src' / 'main.py').is_file()
    assert (project / 'README.md').is_file()


def test_setup_custom_returns_the_given_name(tmp_path):
    name = str(tmp_path / 'demo')

    assert setup_custom(name, [], ['a.txt']) == name


def test_setup_custom_does_not_truncate_file_outside_project(tmp_path):
    victim = tmp_path / 'victim.txt'
    victim.write_text('important')
    project = tmp_path / 'demo'

    with pytest.raises(UnsafePathError, match='Absolute paths'):
        setup_custom(str(project), [], [str(victim)])

    assert victim.read_text() == 'important'
    assert not project.exists()


def test_setup_custom_validates_everything_before_writing(tmp_path):
    project = tmp_path / 'demo'

    with pytest.raises(UnsafePathError, match='escapes'):
        setup_custom(str(project), ['src'], ['src/main.py', '../escape.txt'])

    assert not project.exists()
    assert not (tmp_path / 'escape.txt').exists()


def test_setup_custom_rejects_directory_that_escapes_project(tmp_path):
    with pytest.raises(UnsafePathError, match='escapes'):
        setup_custom(str(tmp_path / 'demo'), ['../outside'], [])

    assert not (tmp_path / 'outside').exists()


@pytest.mark.parametrize('user_path', ['.', 'src/..'])
def test_setup_custom_rejects_file_pointing_to_project_directory(tmp_path, user_path):
    project = tmp_path / 'demo'

    with pytest.raises(UnsafePathError, match='project directory itself'):
        setup_custom(str(project), [], [user_path])

    assert not project.exists()


def test_setup_custom_accepts_dot_as_directory(tmp_path):
    project = tmp_path / 'demo'

    setup_custom(str(project), ['.'], [])

    assert project.is_dir()


def test_setup_custom_keeps_content_of_existing_file(tmp_path):
    project = tmp_path / 'demo'
    project.mkdir()
    (project / 'keep.txt').write_text('important')

    setup_custom(str(project), [], ['keep.txt'])

    assert (project / 'keep.txt').read_text() == 'important'