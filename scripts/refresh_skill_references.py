#!/usr/bin/env python3
"""Refresh the unified template's supporting files from the pinned source trees."""

import os
import re
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from urllib.parse import unquote
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "unity-skills"
OFFICIAL = ROOT / "upstream" / "unity-technologies-skills"
BESTY = ROOT / "upstream" / "besty-unity-skills"
NICE_WOLF = ROOT / "upstream" / "nice-wolf-studio-unity-claude-skills"
GAMEDEV = ROOT / "upstream" / "gamedev-agent-skills"
BESTY_TEMPLATE = BESTY / "SkillsForUnity" / "unity-skills~"
PACKAGE_ARCHIVE = BESTY_TEMPLATE.with_name("workbench-skill~") / "template.zip"
REVISION = "workbench-revision.txt"
GENERATED_FOLDERS = ("agents", "references", "scripts", "skills")
# Any other file in a generated folder without an upstream source is deleted; list new hand-written guides here.
HAND_WRITTEN = {
    TEMPLATE / "references" / name for name in ("workflows.md", "coding-review.md", "asset-integrity.md")
}
LINK = re.compile(r"(\]\()([^\s)#]+)(?=[)#\s])")
TEXT_SUFFIXES = {
    ".cs", ".gd", ".hlsl", ".json", ".md", ".meta", ".py", ".sh",
    ".txt", ".uss", ".uxml", ".xml", ".yaml", ".yml",
}


def archive_content(source):
    """Keep the package archive stable across LF and CRLF worktrees."""
    content = source.read_bytes()
    if source.suffix.lower() in TEXT_SUFFIXES or source.name == "LICENSE":
        return content.replace(b"\r\n", b"\n")
    return content


def remove_stale(template, keep):
    """Delete generated files that no longer have an upstream source, then the folders left empty."""
    for folder in GENERATED_FOLDERS:
        for path in sorted((template / folder).rglob("*"), reverse=True):
            if path.is_dir():
                if not any(path.iterdir()):
                    path.rmdir()
            elif path not in keep and "__pycache__" not in path.parts and path.name != "agent_config.json":
                path.unlink()


def refresh():
    copies = {}
    nice_wolf_reference = TEMPLATE / "references" / "nice-wolf-studio"
    gamedev_reference = TEMPLATE / "references" / "gamedev-agent-skills"
    for source_root, destination_root in (
        (BESTY_TEMPLATE, TEMPLATE),
        (OFFICIAL / "skills", TEMPLATE / "references" / "unity-technologies"),
        (NICE_WOLF / "skills", nice_wolf_reference),
        (NICE_WOLF / "unity-ops" / "skills", nice_wolf_reference),
        (GAMEDEV / "skills", gamedev_reference),
    ):
        if not source_root.is_dir():
            raise FileNotFoundError(f"Missing upstream source: {source_root}")
        for source in source_root.rglob("*"):
            if not source.is_file() or "__pycache__" in source.parts or source.name == "agent_config.json":
                continue
            destination = destination_root / source.relative_to(source_root)
            if source == BESTY_TEMPLATE / "SKILL.md":
                destination = TEMPLATE / "EDITOR.md"
            elif source.name == "SKILL.md":
                destination = destination.with_name("GUIDE.md")
            copies[source] = destination

    copies[BESTY / "LICENSE"] = TEMPLATE / "LICENSE"
    copies[OFFICIAL / "LICENSE.md"] = TEMPLATE / "references" / "unity-technologies" / "LICENSE.md"
    copies[NICE_WOLF / "LICENSE"] = nice_wolf_reference / "LICENSE"
    copies[GAMEDEV / "scripts" / "check_unity_project.py"] = TEMPLATE / "scripts" / "check_unity_project.py"
    copies[GAMEDEV / "LICENSE"] = gamedev_reference / "LICENSE"
    copies[GAMEDEV / "NOTICE"] = gamedev_reference / "NOTICE"

    missing = [source for source in copies if not source.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing upstream source: {missing[0]}")
    remove_stale(TEMPLATE, HAND_WRITTEN | set(copies.values()))

    for source, destination in copies.items():
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix != ".md":
            copyfile(source, destination)
            continue

        def link_to_reference(match):
            url = match[2]
            if ":" in url or url.startswith("/"):
                return match[0]
            target = copies.get((source.parent / unquote(url)).resolve())
            if target is None:
                return match[0]
            relative = Path(os.path.relpath(target, destination.parent)).as_posix()
            return match[1] + relative.replace(" ", "%20")

        text = source.read_text(encoding="utf-8")
        destination.write_bytes(LINK.sub(link_to_reference, text).encode("utf-8"))

    PACKAGE_ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    revision = sha256()
    with ZipFile(PACKAGE_ARCHIVE, "w") as archive:
        for source in sorted(TEMPLATE.rglob("*"), key=lambda path: path.relative_to(TEMPLATE).as_posix()):
            if not source.is_file() or "__pycache__" in source.parts or source.name in ("agent_config.json", REVISION):
                continue
            name = source.relative_to(TEMPLATE).as_posix()
            content = archive_content(source)
            revision.update(name.encode("utf-8") + b"\0" + sha256(content).digest())
            archive.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)

        revision_text = revision.hexdigest() + "\n"
        archive.writestr(ZipInfo(REVISION), revision_text, compress_type=ZIP_DEFLATED)
    (TEMPLATE / REVISION).write_bytes(revision_text.encode("ascii"))


if __name__ == "__main__":
    refresh()
