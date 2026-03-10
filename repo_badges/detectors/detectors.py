from abc import ABC, abstractmethod
from typing import List
from repo_badges.core import ProjectContext, BadgeRule, BadgeInfo

class ProjectDetector(ABC):
    @abstractmethod
    def detect(self, ctx: ProjectContext):
        """Enrich ProjectContext with discovered tools or configurations."""
        pass

class CIDetector(ProjectDetector):
    def detect(self, ctx: ProjectContext):
        if ctx.has_directory(".github/workflows"):
            ctx.ci.add("github-actions")
        if ctx.has_file(".travis.yml"):
            ctx.ci.add("travis")
        if ctx.has_file(".gitlab-ci.yml"):
            ctx.ci.add("gitlab")

class TestDetector(ProjectDetector):
    def detect(self, ctx: ProjectContext):
        if ctx.has_file("pytest.ini") or ctx.has_directory("tests"):
            ctx.tests.add("pytest")
        if ctx.has_file("conftest.py"):
            ctx.tests.add("pytest")
        if ctx.has_file("jest.config.js"):
            ctx.tests.add("jest")

class LintDetector(ProjectDetector):
    def detect(self, ctx: ProjectContext):
        if ctx.has_file(".flake8") or ctx.has_file("pyproject.toml"):
            ctx.lint.add("ruff/flake8")
        if ctx.has_file(".eslintrc.js"):
            ctx.lint.add("eslint")

class LicenseDetector(ProjectDetector):
    def detect(self, ctx: ProjectContext):
        if ctx.license:
            # Already picked up filename, but check if non-empty
            pass

class DocsDetector(ProjectDetector):
    def detect(self, ctx: ProjectContext):
        if ctx.has_directory("docs") or ctx.has_file("README.md") or ctx.has_directory("doc"):
            ctx.docs = True

class ReleaseDetector(ProjectDetector):
    def detect(self, ctx: ProjectContext):
        if "release-automation" in ctx.tools:
            # Already picked up, but can add detailed checks
            pass
        if ctx.has_file(".releaserc") or ctx.has_file(".releaserc.json"):
             ctx.tools.add("semantic-release")

# Concrete Rules
class CIRule(BadgeRule):
    @property
    def name(self) -> str: return "ci"

    @property
    def description(self) -> str: return "Continuous Integration configured"

    def evaluate(self, ctx: ProjectContext) -> BadgeInfo:
        earned = len(ctx.ci) > 0
        return BadgeInfo(
            name=self.name,
            label="build",
            message="passing" if earned else "missing",
            color="brightgreen" if earned else "red",
            earned=earned,
            description=self.description
        )

class TestRule(BadgeRule):
    @property
    def name(self) -> str: return "tests"

    @property
    def description(self) -> str: return "Tests present"

    def evaluate(self, ctx: ProjectContext) -> BadgeInfo:
        earned = len(ctx.tests) > 0
        return BadgeInfo(
            name=self.name,
            label="tests",
            message="passing" if earned else "missing",
            color="brightgreen" if earned else "red",
            earned=earned,
            description=self.description
        )

class LicenseRule(BadgeRule):
    @property
    def name(self) -> str: return "license"

    @property
    def description(self) -> str: return "License detected"

    def evaluate(self, ctx: ProjectContext) -> BadgeInfo:
        earned = ctx.license is not None
        return BadgeInfo(
            name=self.name,
            label="license",
            message=ctx.license if earned else "missing",
            color="blue" if earned else "red",
            earned=earned,
            description=self.description
        )

class DocsRule(BadgeRule):
    @property
    def name(self) -> str: return "docs"

    @property
    def description(self) -> str: return "Documentation present"

    def evaluate(self, ctx: ProjectContext) -> BadgeInfo:
        earned = ctx.docs
        return BadgeInfo(
            name=self.name,
            label="docs",
            message="present" if earned else "missing",
            color="brightgreen" if earned else "red",
            earned=earned,
            description=self.description
        )

class DockerRule(BadgeRule):
    @property
    def name(self) -> str: return "docker"

    @property
    def description(self) -> str: return "Dockerized"

    def evaluate(self, ctx: ProjectContext) -> BadgeInfo:
        earned = ctx.docker
        return BadgeInfo(
            name=self.name,
            label="docker",
            message="containerized" if earned else "missing",
            color="blue" if earned else "red",
            earned=earned,
            description=self.description
        )

class ReleaseRule(BadgeRule):
    @property
    def name(self) -> str: return "release"

    @property
    def description(self) -> str: return "Release automation"

    def evaluate(self, ctx: ProjectContext) -> BadgeInfo:
        earned = "release-automation" in ctx.tools or "semantic-release" in ctx.tools
        return BadgeInfo(
            name=self.name,
            label="release",
            message="automated" if earned else "missing",
            color="brightgreen" if earned else "red",
            earned=earned,
            description=self.description
        )
