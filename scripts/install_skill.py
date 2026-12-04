#!/usr/bin/env python3
"""Sync the ppt-agent skill from this repository into the user's local ~/.agents/skills/ppt-agent.

Usage:
    python scripts/install_skill.py
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def install_all_skills(repo_root: Path, target_root: Path) -> None:
    themes_src = repo_root / "palettes" / "themes.json"
    ppt_skill = repo_root / "skills" / "ppt-agent"
    if not ppt_skill.exists():
        raise FileNotFoundError(f"Skill source not found: {ppt_skill}")
    if not themes_src.exists():
        raise FileNotFoundError(f"themes.json not found: {themes_src}")

    shutil.copy2(themes_src, ppt_skill / "scripts" / "themes.json")

    for skill_name in ("ppt-agent", "paper-figure"):
        src_skill = repo_root / "skills" / skill_name
        if not src_skill.exists():
            continue
        dst = target_root / skill_name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(
            src_skill,
            dst,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        print(f"Installed {skill_name} skill -> {dst}")
    print(f"Bundled palettes/themes.json -> {target_root / 'ppt-agent' / 'scripts' / 'themes.json'}")


def install_skill(repo_root: Path, target_dir: Path) -> None:
    install_all_skills(repo_root, target_dir.parent)


def main() -> None:
    parser = argparse.ArgumentParser(description="Install/sync ppt-agent & paper-figure skills to ~/.agents/skills/")
    parser.add_argument(
        "--target",
        type=Path,
        default=Path.home() / ".agents" / "skills" / "ppt-agent",
        help="Destination ppt-agent skill directory (sibling skills sync alongside it)",
    )
    args = parser.parse_args()
    repo_root = Path(__file__).resolve().parent.parent
    install_skill(repo_root, args.target)


if __name__ == "__main__":
    main()
