"""Validate relative Markdown file links without external network requests."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
errors = []
for folder in (root / "course", root / "docs"):
    files = list(folder.rglob("*.md"))
    for path in files:
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8-sig")):
            if "://" in target or target.startswith("#"):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                errors.append(f"{path.relative_to(root)}: {target}")
for target in re.findall(r"\]\(([^)]+)\)", (root / "README.md").read_text(encoding="utf-8-sig")):
    if "://" not in target and not (root / target.split("#")[0]).exists():
        errors.append(f"README.md: {target}")
print("\n".join(errors) if errors else "All relative Markdown links resolve.")
raise SystemExit(bool(errors))
