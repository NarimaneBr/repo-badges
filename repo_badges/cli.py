import typer
from pathlib import Path
from typing import Optional
from repo_badges.scanner.repo_scanner import RepoScanner
from repo_badges.detectors.detectors import (
    CIDetector, TestDetector, LintDetector, LicenseDetector, DocsDetector, ReleaseDetector,
    CIRule, TestRule, LicenseRule, DocsRule, DockerRule, ReleaseRule
)
from repo_badges.reporters.reporters import ConsoleReporter, JSONReporter
from repo_badges.readme.readme_updater import BadgeGenerator, ReadmeUpdater
from repo_badges.scoring.score_engine import ScoreEngine
from repo_badges.core import ProjectContext

app = typer.Typer(help="Repo Badges: Automated Badge Discovery for Repositories")

@app.command()
def analyze(
    path: Path = typer.Argument(..., help="Path to the repository"),
    markdown: bool = typer.Option(False, "--markdown", help="Output badge markdown"),
    write_readme: bool = typer.Option(False, "--write-readme", help="Insert badges into README"),
    json_out: bool = typer.Option(False, "--json", help="Output machine readable results"),
    fail_missing: bool = typer.Option(False, "--fail-missing", help="Exit with error if badges missing")
):
    """Analyze a repository and determine which badges it deserves."""
    if not path.exists():
        typer.secho(f"Error: Path {path} does not exist.", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    # 1. Scan and Detect
    scanner = RepoScanner(path)
    ctx = scanner.scan()

    detectors = [CIDetector(), TestDetector(), LintDetector(), LicenseDetector(), DocsDetector(), ReleaseDetector()]
    for d in detectors:
        d.detect(ctx)

    # 2. Evaluate Rules
    rules = [CIRule(), TestRule(), LicenseRule(), DocsRule(), DockerRule(), ReleaseRule()]
    badges = [r.evaluate(ctx) for r in rules]

    score = ScoreEngine().calculate_score(badges)

    # 3. Report
    if json_out:
        JSONReporter().report(badges)
    else:
        ConsoleReporter().report(badges)

    # 4. Action: Markdown
    generator = BadgeGenerator()
    badge_md = generator.generate_all_markdown(badges)

    if markdown:
        print("\nGenerated Badge Markdown:")
        print(badge_md)

    # 5. Action: Write README
    if write_readme:
        readme_path = path / "README.md"
        updater = ReadmeUpdater(readme_path)
        updater.update_readme(badge_md)
        typer.secho(f"Successfully updated {readme_path}", fg=typer.colors.GREEN)

    # 6. Exit logic
    if fail_missing:
        missing = [b for b in badges if not b.earned]
        if missing:
              typer.secho(f"\nFailed: {len(missing)} required badges missing.", fg=typer.colors.RED)
              raise typer.Exit(code=1)

if __name__ == "__main__":
    app()
