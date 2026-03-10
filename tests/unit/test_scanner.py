import pytest
from pathlib import Path
from repo_badges.scanner.repo_scanner import RepoScanner
from repo_badges.core import ProjectContext

def test_repo_scanner_basic(tmp_path):
    # Setup test repo
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").touch()
    (tmp_path / "README.md").write_text("# My Project")
    (tmp_path / ".gitignore").write_text("node_modules/")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "some_lib.js").touch()

    scanner = RepoScanner(tmp_path)
    ctx = scanner.scan()

    assert "python" in ctx.languages
    assert any(f.name == "README.md" for f in ctx.files)

    # Check gitignore worked
    assert not any("node_modules" in str(f) for f in ctx.files)
