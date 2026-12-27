import importlib
import pkgutil
import shutil
from pathlib import Path

import pytest

import marking
from marking.contracts import ROOT


@pytest.fixture
def desk(tmp_path, monkeypatch):
    """A copy of the saved files, without the images and the marked papers.

    Every path in the code points to it, so a test cannot change the real files.
    """
    skip = shutil.ignore_patterns("*.png", "*.webp", "runs", "tidiness")
    root = tmp_path / "desk"
    for folder in ("data", "docs", "web/public/data"):
        shutil.copytree(ROOT / folder, root / folder, ignore=skip)
    for info in pkgutil.iter_modules(marking.__path__):
        module = importlib.import_module(f"marking.{info.name}")
        for name, value in list(vars(module).items()):
            if isinstance(value, Path) and any(
                value.is_relative_to(ROOT / folder) for folder in ("data", "docs", "web/public")
            ):
                monkeypatch.setattr(module, name, root / value.relative_to(ROOT))
    return root


@pytest.fixture
def same(desk):
    """Compares files that a test made again with the real ones."""

    def check(*names):
        for name in names:
            assert (desk / name).read_bytes() == (ROOT / name).read_bytes(), name

    return check
