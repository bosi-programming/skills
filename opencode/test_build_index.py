import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "build-index.py"
SPEC = importlib.util.spec_from_file_location("build_index", SCRIPT)
build_index = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_index)


def make_skill(root):
    skill = Path(root) / "sample"
    (skill / "scripts").mkdir(parents=True)
    (skill / "SKILL.md").write_text("---\nname: sample\n---\n")
    (skill / "scripts" / "check.py").write_text("print(1)\n")
    return skill


def add_cache(skill):
    cache = skill / "scripts" / "__pycache__"
    cache.mkdir()
    (cache / "check.cpython-312.pyc").write_bytes(b"\x00\x01")


class FilesOf(unittest.TestCase):
    def test_skips_pycache(self):
        with tempfile.TemporaryDirectory() as root:
            skill = make_skill(root)
            add_cache(skill)
            self.assertEqual(build_index.files_of(skill), ["SKILL.md", "scripts/check.py"])

    def test_version_ignores_pycache(self):
        with tempfile.TemporaryDirectory() as root:
            skill = make_skill(root)
            before = build_index.version_of(skill)
            add_cache(skill)
            self.assertEqual(build_index.version_of(skill), before)


class FilesOfGitTree(unittest.TestCase):
    def test_skips_untracked_files(self):
        with tempfile.TemporaryDirectory() as root:
            skill = make_skill(root)
            subprocess.run(["git", "init", "-q", root], check=True)
            subprocess.run(["git", "-C", root, "add", "."], check=True)
            (skill / "scripts" / "local-run.json").write_text("{}\n")
            self.assertEqual(build_index.files_of(skill), ["SKILL.md", "scripts/check.py"])


class IndexPerPlugin(unittest.TestCase):
    def test_one_index_per_plugin_folder(self):
        with tempfile.TemporaryDirectory() as root:
            make_skill(Path(root) / "journal")
            make_skill(Path(root) / "factory")
            indexes = build_index.build(Path(root))
            self.assertEqual(sorted(indexes), ["factory", "journal"])
            self.assertEqual([entry["name"] for entry in indexes["journal"]["skills"]], ["sample"])

    def test_folder_without_skills_is_not_a_plugin(self):
        with tempfile.TemporaryDirectory() as root:
            make_skill(Path(root) / "journal")
            (Path(root) / "empty").mkdir()
            self.assertEqual(sorted(build_index.build(Path(root))), ["journal"])


def description_of(text):
    lines = text.split("---", 2)[1].splitlines()
    out, inside = [], False
    for line in lines:
        if line.startswith("description:"):
            inside = True
            out.append(line[len("description:"):].strip().lstrip(">-|").strip())
        elif inside and (line.startswith(" ") or not line.strip()):
            out.append(line.strip())
        elif inside:
            break
    return " ".join(part for part in out if part)


UNTOUCHED = {"recipe-relay"}


class RepoDescriptions(unittest.TestCase):
    def test_every_description_is_short(self):
        long = {}
        for skill in sorted((SCRIPT.parents[1] / "skills").glob("*/*/SKILL.md")):
            if skill.parent.name in UNTOUCHED:
                continue
            words = len(description_of(skill.read_text()).split())
            if not words or words > 60:
                long[skill.parent.name] = words
        self.assertEqual(long, {})


if __name__ == "__main__":
    unittest.main()
