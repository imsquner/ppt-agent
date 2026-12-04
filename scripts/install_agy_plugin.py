#!/usr/bin/env python3
"""Install/sync the complete ppt-agent AGY Plugin and standalone skills.

Syncs:
  1. palettes/themes.json -> skills/ppt-agent/scripts/themes.json
  2. skills/ppt-agent + skills/paper-figure -> ~/.agents/skills/
  3. plugins/ppt-agent + bundled skills -> ~/.gemini/config/plugins/ppt-agent/
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from install_skill import install_all_skills


def install_agy_plugin(repo_root: Path, plugin_target: Path, skill_target_root: Path) -> None:
    plugin_src = repo_root / "plugins" / "ppt-agent"
    if not plugin_src.exists():
        raise FileNotFoundError(f"Plugin source not found: {plugin_src}")

    # 1. Sync standalone skills (~/.agents/skills/*) & refresh bundled themes.json
    install_all_skills(repo_root, skill_target_root)

    # 2. Assemble AGY plugin directory (~/.gemini/config/plugins/ppt-agent/)
    if plugin_target.exists():
        shutil.rmtree(plugin_target)
    shutil.copytree(
        plugin_src,
        plugin_target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )

    skills_dst = plugin_target / "skills"
    skills_dst.mkdir(parents=True, exist_ok=True)
    for skill_name in ("ppt-agent", "paper-figure"):
        s_src = repo_root / "skills" / skill_name
        if s_src.exists():
            shutil.copytree(
                s_src,
                skills_dst / skill_name,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )

    print(f"Installed AGY plugin -> {plugin_target}")
    print("  Included skills: ppt-agent, paper-figure")
    print("  Included agent:  figure-critic")


def main() -> None:
    parser = argparse.ArgumentParser(description="Install/sync ppt-agent AGY plugin and skills")
    parser.add_argument(
        "--plugin-target",
        type=Path,
        default=Path.home() / ".gemini" / "config" / "plugins" / "ppt-agent",
    )
    parser.add_argument(
        "--skills-target",
        type=Path,
        default=Path.home() / ".agents" / "skills",
    )
    args = parser.parse_args()
    repo_root = Path(__file__).resolve().parent.parent
    install_agy_plugin(repo_root, args.plugin_target, args.skills_target)


if __name__ == "__main__":
    main()
