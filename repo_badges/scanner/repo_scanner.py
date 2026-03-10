import os
from pathlib import Path
from typing import Set, List, Optional
import pathspec
from repo_badges.core import ProjectContext

class RepoScanner:
    """Fast, gitignore-aware scanner for repository analysis."""

    def __init__(self, root: Path):
        self.root = root.resolve()
        self.default_ignores = [".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache", ".ruff_cache"]

    def load_gitignore(self) -> Optional[pathspec.PathSpec]:
        """Loads and parses .gitignore from the root folder."""
        gitignore_path = self.root / ".gitignore"
        if gitignore_path.exists():
            with open(gitignore_path) as f:
                  return pathspec.PathSpec.from_lines("gitwildmatch", f)
        return None

    def scan(self) -> ProjectContext:
        """Performed a recursive scan of the project root, respecting gitignores and defaults."""
        ctx = ProjectContext(root_path=self.root)
        spec = self.load_gitignore()

        for root, dirs, files in os.walk(self.root):
            path_root = Path(root)

            # Prune directories starting from top (for performance)
            dirs[:] = [d for d in dirs if d not in self.default_ignores]

            # Relative path to current dir for ignore specification
            rel_dir = path_root.relative_to(self.root)

            # Filter dirs and files with gitignore
            if spec:
                dirs[:] = [d for d in dirs if not spec.match_file(str(rel_dir / d) + "/")]
                files = [f for f in files if not spec.match_file(str(rel_dir / f))]

            # Collecting project metadata during single-pass scan
            for d in dirs:
                ctx.directories.add(path_root / d)
            for f in files:
                file_path = path_root / f
                ctx.files.add(file_path)

                # Basic lang detection during pass
                if file_path.suffix == ".py": ctx.languages.add("python")
                if file_path.name == "package.json": ctx.languages.add("javascript")
                if file_path.name == "pom.xml": ctx.languages.add("java")
                if file_path.name == "Dockerfile": ctx.docker = True
                if "LICENSE" in file_path.name.upper(): ctx.license = file_path.name
                if "release" in file_path.name.lower() or file_path.suffix in [".yml", ".yaml"] and "release" in file_path.name:
                    ctx.tools.add("release-automation")

        return ctx
