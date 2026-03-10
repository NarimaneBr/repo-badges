import re
from pathlib import Path
from typing import List, Optional
from repo_badges.core import BadgeInfo

class BadgeGenerator:
    """Generates markdown for badges (shields.io)."""

    def generate_markdown(self, badge: BadgeInfo) -> str:
        """Standard Markdown for a Shields.io badge."""
        url = f"https://img.shields.io/badge/{badge.label}-{badge.message}-{badge.color}"
        return f"![{badge.label}]({url})\n"

    def generate_all_markdown(self, badges: List[BadgeInfo]) -> str:
        """Combine all earned badges into markdown block."""
        return "".join(self.generate_markdown(b) for b in badges if b.earned)

class ReadmeUpdater:
    """Safely updates a repository's README file."""

    START_BLOCK = "<!-- repo-badges:start -->"
    END_BLOCK = "<!-- repo-badges:end -->"

    def __init__(self, readme_path: Path):
        self.readme_path = readme_path

    def update_readme(self, badge_markdown: str):
        """Updates or inserts badge block into README.md."""
        if not self.readme_path.exists():
            with open(self.readme_path, "w") as f:
                  f.write(f"# Repository\n\n{self.START_BLOCK}\n{badge_markdown}\n{self.END_BLOCK}\n")
            return

        content = self.readme_path.read_text()
        pattern = re.compile(f"{re.escape(self.START_BLOCK)}.*?{re.escape(self.END_BLOCK)}", re.DOTALL)
        new_block = f"{self.START_BLOCK}\n{badge_markdown}{self.END_BLOCK}"

        if pattern.search(content):
            new_content = pattern.sub(new_block, content)
        else:
            # If no existing block, append under first H1 header
            h1_pattern = re.compile(r"^(# .+)$", re.MULTILINE)
            if h1_match := h1_pattern.search(content):
                new_content = content[:h1_match.end()] + f"\n\n{new_block}\n" + content[h1_match.end():]
            else:
                new_content = f"{new_block}\n\n" + content

        self.readme_path.write_text(new_content)
