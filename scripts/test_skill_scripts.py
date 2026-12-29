"""Behavior checks for template refresh cleanup and previous-install detection."""

import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest import mock

import install_skills
import refresh_skill_references


def write(path, text="x"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class SkillScriptTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="unity-skills-test-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def test_remove_stale_keeps_sources_and_files_outside_generated_folders(self):
        keep = {
            write(self.root / "skills" / "ui" / "MODULE.md"),
            write(self.root / "references" / "workflows.md"),
        }
        outside = write(self.root / "SKILL.md")
        config = write(self.root / "scripts" / "agent_config.json")
        write(self.root / "skills" / "ui" / "GUIDE.md")
        write(self.root / "skills" / "urp" / "reference" / "old.md")
        refresh_skill_references.remove_stale(self.root, keep)
        self.assertEqual(
            {path for path in self.root.rglob("*") if path.is_file()}, keep | {outside, config}
        )
        self.assertFalse((self.root / "skills" / "urp").exists())

    def test_install_backs_up_previous_layouts(self):
        template = self.root / "template" / "unity-skills"
        official = self.root / "official"
        besty = self.root / "besty"
        write(template / "SKILL.md", "new")
        write(template / "EDITOR.md")
        write(template / "scripts" / "unity_skills.py")
        write(template / "skills" / "INDEX.md")
        write(official / "LICENSE.md", "license\n")
        write(official / "retired-skills.json", '{"retired": {"ui-ugui": ["create-ui"]}}')
        write(official / "skills" / "create-ui" / "SKILL.md")
        write(besty / "SkillsForUnity" / "package.json", '{"version": "3.5.2"}')
        layouts = {
            "plain Besty 3.0.0": ("SKILL.md", "scripts/unity_skills.py", "skills/SKILL.md"),
            "Workbench 3.0.0": ("SKILL.md", "EDITOR.md", "scripts/unity_skills.py", "skills/GUIDE.md"),
        }
        with mock.patch.multiple(install_skills, TEMPLATE=template, OFFICIAL=official, BESTY=besty):
            for number, (name, files) in enumerate(layouts.items()):
                with self.subTest(name):
                    project = self.root / f"project{number}"
                    write(project / "Packages" / "manifest.json", "{}")
                    (project / "Assets").mkdir()
                    skills = project / ".agents" / "skills"
                    for file in files:
                        write(skills / "unity-skills" / file, "old")
                    write(skills / "ui-ugui" / "SKILL.md", "old")
                    (skills / "ui-ugui" / "LICENSE.md").write_bytes(b"license\r\n")
                    write(skills / "user-skill" / "SKILL.md")
                    with self.assertRaises(FileExistsError):
                        install_skills.install(project, "codex")
                    install_skills.install(project, "codex", migrate=True)
                    self.assertEqual({path.name for path in skills.iterdir()}, {"unity-skills", "user-skill"})
                    self.assertEqual((skills / "unity-skills" / "SKILL.md").read_text(), "new")
                    self.assertEqual(install_skills.legacy_skills(skills), [])
                    manifest = json.loads((skills / "unity-skills" / "scripts" / "install_manifest.json").read_text())
                    self.assertEqual(manifest["files"]["SKILL.md"], sha256(b"new").hexdigest())
                    # A 3.0.0 module doc left by an earlier update makes the copy count as a previous install.
                    guide = write(skills / "unity-skills" / "skills" / "ui" / "GUIDE.md")
                    self.assertEqual(install_skills.legacy_skills(skills), [skills / "unity-skills"])
                    guide.unlink()
                    # A stale nested entry point makes the same version count as a previous install.
                    write(skills / "unity-skills" / "skills" / "ui" / "SKILL.md")
                    self.assertEqual(install_skills.legacy_skills(skills), [skills / "unity-skills"])


if __name__ == "__main__":
    unittest.main()
