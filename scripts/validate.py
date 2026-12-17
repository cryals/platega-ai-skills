"""Validate skill structure and links without third-party dependencies."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
INDEX = ROOT / "references" / "source-index.md"
errors = []

if not INDEX.exists():
    errors.append("references/source-index.md is missing")
else:
    index = INDEX.read_text(encoding="utf-8")
    urls = re.findall(r"\]\((https://docs\.platega\.com/[^)]+\.md)\)", index)
    if len(urls) != 60:
        errors.append(f"source index has {len(urls)} documentation links; expected 60")
    if len(urls) != len(set(urls)):
        errors.append("source index contains duplicate URLs")

skill_files = sorted(SKILLS.glob("*/SKILL.md"))
if len(skill_files) != 9:
    errors.append(f"found {len(skill_files)} skills; expected 9")

for path in skill_files:
    content = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\n(.*?)\n---\n", content, re.S)
    if not match:
        errors.append(f"{path}: missing YAML frontmatter")
        continue
    name = re.search(r"^name: (.+)$", match.group(1), re.M)
    description = re.search(r"^description: (.+)$", match.group(1), re.M)
    if not name or name.group(1).strip() != path.parent.name:
        errors.append(f"{path}: name does not match directory")
    if not description or len(description.group(1).strip()) < 50:
        errors.append(f"{path}: description is missing or too short")
    elif ": " in description.group(1) and not description.group(1).startswith(('"', "'")):
        errors.append(f"{path}: description needs YAML quotes around a colon")
    sources = path.parent / "references" / "sources.md"
    if not sources.exists() or "references/sources.md" not in content:
        errors.append(f"{path}: missing skill-local source links")
    elif len(re.findall(r"https://docs\.platega\.com/[^)]+\.md", sources.read_text(encoding="utf-8"))) < 3:
        errors.append(f"{path}: too few official source links")

for path in [ROOT / "README.md", *skill_files, *SKILLS.glob("*/references/sources.md")]:
    content = path.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)#]+)(?:#[^)]+)?\)", content):
        if target.startswith(("https://", "http://", "mailto:")):
            continue
        if not (path.parent / target).exists():
            errors.append(f"{path}: broken local link: {target}")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"Validated {len(skill_files)} skills and {len(urls)} source links.")
