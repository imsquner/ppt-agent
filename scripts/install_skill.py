#!/usr/bin/env python3
"""Sync the ppt-agent skill from this repository into the user's local ~/.agents/skills/ppt-agent.

Usage:
    python scripts/install_skill.py
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def install_skill(repo_root: Path, target_dir: Path) -> None:
    src_skill = repo_root / "skills" / "ppt-agent"
    themes_src = repo_root / "palettes" / "themes.json"
    if not src_skill.exists():
        raise FileNotFoundError(f"Skill source not found: {src_skill}")
    if not themes_src.exists():
        raise FileNotFoundError(f"themes.json not found: {themes_src}")

    # Keep bundled themes.json inside repo skill scripts synced as well
    shutil.copy2(themes_src, src_skill / "scripts" / "themes.json")

    if target_dir.exists():
        shutil.rmtree(target_dir)
    shutil.copytree(
        src_skill,
        target_dir,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    print(f"Installed ppt-agent skill -> {target_dir}")
    print(f"Bundled palettes/themes.json -> {target_dir / 'scripts' / 'themes.json'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Install/sync ppt-agent skill to ~/.agents/skills/ppt-agent")
    parser.add_argument(
        "--target",
        type=Path,
        default=Path.home() / ".agents" / "skills" / "ppt-agent",
        help="Destination skill directory",
    )
    args = parser.parse_args()
    repo_root = Path(__file__).resolve().parent.parent
    install_skill(repo_root, args.target)


if __name__ == "__main__":
    main()
