"""Repository paths and README format shared by installation and verification."""

CONFIG = ".fiddycent/release.json"
BADGE = "assets/fiddycent-badge.svg"
BEGIN = "<!-- fiddycent:begin -->"
END = "<!-- fiddycent:end -->"
BADGE_LINK = f"[![FiddyCent · source-available]({BADGE})](LICENSE)"


def with_badge(snippet: str) -> str:
    return snippet.rstrip() + "\n\n" + BADGE_LINK + "\n"


def block(snippet: str, badge: bool = False) -> str:
    """Enclose just the generated text, leaving surrounding Markdown to the project."""
    body = (with_badge(snippet) if badge else snippet).strip()
    return f"{BEGIN}\n{body}\n{END}"
