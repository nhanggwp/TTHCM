"""Build the static GitHub Pages site using only the Python standard library."""
import hashlib
import shutil
from pathlib import Path

import build


def main():
    build.main()
    root = Path(__file__).resolve().parent
    output = root / "_site"
    if output.exists():
        shutil.rmtree(output)
    output.mkdir()
    html = (root / "on-thi-tthcm.html").read_bytes()
    (output / "index.html").write_bytes(html)
    (output / "on-thi-tthcm.html").write_bytes(html)
    for filename in [*build.SLIDES.values(), "manifest.webmanifest", "icon.svg"]:
        shutil.copy2(root / filename, output / filename)
    worker = (root / "sw.js").read_text(encoding="utf-8")
    version = hashlib.sha256(html + worker.encode()).hexdigest()[:12]
    (output / "sw.js").write_text(worker.replace("__BUILD__", version), encoding="utf-8")
    (output / ".nojekyll").touch()
    print(f"GitHub Pages: {output} (version {version})")


if __name__ == "__main__":
    main()
