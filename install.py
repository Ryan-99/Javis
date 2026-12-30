"""Install only the standalone Javis personal skill."""
from pathlib import Path
import shutil

src = Path(__file__).resolve().parent / "javis"
dest = Path.home() / ".agents" / "skills" / "javis"
if dest.exists() or dest.is_symlink():
    raise SystemExit(f"Existing skill preserved: {dest}")
shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
print("Installed:", dest)
