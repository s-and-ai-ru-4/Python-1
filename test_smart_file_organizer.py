import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import smart_file_organizer as sfo


def test_create_folder_smallest_valid_input(tmp_path):
    # Precondition: smart_file_organizer.py line 44 (`if not os.path.exists(folder_path):` /
    # `if _folder_needs_creation(folder_path):`) and line 45 (`os.makedirs(folder_path)`)
    target = str(tmp_path / "a")
    assert not os.path.exists(target)

    result = sfo.create_folder(target)

    assert result is None
    assert os.path.isdir(target)


def test_create_folder_ordinary_input(tmp_path):
    # Precondition: smart_file_organizer.py line 44 (`if not os.path.exists(folder_path):`)
    # and line 45 (`os.makedirs(folder_path)`) creating nested directories
    target = str(tmp_path / "Documents" / "2026")
    assert not os.path.exists(target)

    result = sfo.create_folder(target)

    assert result is None
    assert os.path.isdir(target)


def test_create_folder_already_exists_noop(tmp_path):
    # Precondition: smart_file_organizer.py line 44 (`os.path.exists(folder_path)` evaluates True,
    # skipping os.makedirs)
    target = str(tmp_path / "existing")
    os.makedirs(target)
    assert os.path.exists(target)

    result = sfo.create_folder(target)

    assert result is None
    assert os.path.isdir(target)


def test_create_folder_returns_none_for_current_dir():
    # Precondition: smart_file_organizer.py line 44 (`os.path.exists(".")` is True)
    result = sfo.create_folder(".")
    assert result is None


def test_folder_needs_creation_helper(tmp_path):
    # Precondition: helper function accurately checks non-existence before creation
    target = str(tmp_path / "check_dir")
    assert sfo._folder_needs_creation(target) is True
    os.makedirs(target)
    assert sfo._folder_needs_creation(target) is False
