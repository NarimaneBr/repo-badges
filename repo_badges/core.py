from pathlib import Path
from pydantic import BaseModel, Field
from typing import Set, List, Optional
from abc import ABC, abstractmethod

class ProjectContext(BaseModel):
    """Encapsulates all discovered information about a repository."""
    root_path: Path
    files: Set[Path] = Field(default_factory=set)
    directories: Set[Path] = Field(default_factory=set)
    languages: Set[str] = Field(default_factory=set)
    tools: Set[str] = Field(default_factory=set)
    ci: Set[str] = Field(default_factory=set)
    tests: Set[str] = Field(default_factory=set)
    lint: Set[str] = Field(default_factory=set)
    docker: bool = False
    license: Optional[str] = None
    docs: bool = False

    def has_file(self, pattern: str) -> bool:
        """Helper to check if any file matches a simple suffix or name."""
        return any(f.name == pattern or f.suffix == f".{pattern}" for f in self.files)

    def has_directory(self, pattern: str) -> bool:
        """Helper to check if any directory matches a name."""
        return any(d.name == pattern for d in self.directories)

class BadgeInfo(BaseModel):
    name: str
    label: str
    message: str
    color: str
    earned: bool
    description: str

class BadgeRule(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for the rule."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Helpful description for the report."""
        pass

    @abstractmethod
    def evaluate(self, ctx: ProjectContext) -> BadgeInfo:
        """Evaluate the project context and return badge information."""
        pass
