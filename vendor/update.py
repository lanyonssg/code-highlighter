"""Replaces vendor/pygments with a released version of Pygments.

    python3 vendor/update.py 2.21.1

Copies only what highlighting needs, and makes the changes that let it run
from inside this repository. README.md in this directory lists them.
"""
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

VENDOR = Path(__file__).resolve().parent
TARGET = VENDOR / "pygments"

# Everything else is for the command line, for writing files and for styles.
KEEP = ("__init__.py", "filter.py", "filters", "lexer.py", "lexers", "modeline.py", "plugin.py",
        "regexopt.py", "scanner.py", "token.py", "unistring.py", "util.py")


def main(version):
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run([sys.executable, "-m", "pip", "download", "--no-deps", "--only-binary=:all:",
                        "--dest", temp, f"pygments=={version}"], check=True)
        wheel = next(Path(temp).glob("*.whl"))
        with zipfile.ZipFile(wheel) as archive:
            archive.extractall(temp)
        source = Path(temp) / "pygments"
        licenses = next(Path(temp).glob("*.dist-info")) / "licenses"

        shutil.rmtree(TARGET, ignore_errors=True)
        TARGET.mkdir()
        for name in KEEP:
            copy = shutil.copytree if (source / name).is_dir() else shutil.copy
            copy(source / name, TARGET / name)
        for name in ("LICENSE", "AUTHORS"):
            shutil.copy(licenses / name, TARGET / name)

    for path in TARGET.rglob("*.py"):
        dots = "." * len(path.relative_to(TARGET).parts)
        code = path.read_text(encoding="utf-8")
        code = re.sub(r"^(\s*)from pygments\.?(\S*) import\b", rf"\1from {dots}\2 import", code, flags=re.M)
        code = re.sub(r"^(\s*)import pygments\.(\w+) as\b", rf"\1from {dots} import \2 as", code, flags=re.M)
        path.write_text(code, encoding="utf-8")

    replace("lexers/__init__.py",
            "mod = __import__(module_name, None, None, ['__all__'])",
            "module_name = __package__ + module_name.removeprefix('pygments.lexers')\n"
            "    mod = __import__(module_name, None, None, ['__all__'])")
    replace("plugin.py",
            "def iter_entry_points(group_name):\n",
            "def iter_entry_points(group_name):\n    return []  # changed by vendor/update.py\n")


def replace(name, old, new):
    path = TARGET / name
    code = path.read_text(encoding="utf-8")
    if code.count(old) != 1:
        sys.exit(f"{name} has changed: this script needs updating to match it")
    path.write_text(code.replace(old, new), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
