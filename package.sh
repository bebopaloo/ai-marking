#!/bin/sh
# Builds the whitepaper and the app, checks the built folder and copies it to dist/.
set -eu
cd "$(dirname "$0")"

fail() { echo "PACKAGE FAILS: $1" >&2; exit 1; }

uv run python -m marking.paper || fail "the whitepaper did not build"
./check.sh || fail "the checks did not pass"
(cd web && pnpm run build) || fail "the web build failed"

uv run python - <<'PY' || fail "web/dist is not safe to upload (see above)"
import json
import re
import subprocess
import sys
import zlib
from html.parser import HTMLParser
from pathlib import Path

root = Path.cwd()
dist = root / "web" / "dist"
faults = []

files = {p.relative_to(dist).as_posix(): p for p in dist.rglob("*") if not p.is_dir()}
homeworks = sorted(p.name for p in (root / "data").iterdir() if (p / "assignment.json").is_file())
needed = {"index.html", "favicon.svg", "whitepaper.html", "whitepaper.pdf", "data/class-9T.json", "data/class-9S.json"}
needed |= {f"data/{name}.json" for name in homeworks}
needed |= {f"images/{p.name}" for p in (root / "docs" / "images").glob("*.png")}
faults += [f"missing: {name}" for name in sorted(needed - set(files))]
if faults:
    sys.exit("\n".join(faults))

crops = set()
for name in homeworks:
    results = json.loads(files[f"data/{name}.json"].read_text(encoding="utf-8"))
    if results["meta"]["source"] != "claude":
        faults.append(f"{name}.json does not come from Claude runs")
    faults += [f"{name}.json: no image for {a['pupil_id']} {a['question_id']}" for a in results["answers"]
               if not a["crop"]]
    mine = {f"data/{a['crop']}" for a in results["answers"] if a["crop"]}
    faults += [f"{name}.json: image outside its folder: {n}" for n in mine
               if not n.startswith(f"data/{name}/crops/")]
    crops |= mine
    if results.get("tidy_example"):
        crops.add(f"data/{results['tidy_example']['image']}")
# A class file may not say which patterns we planned.
for name in ("data/class-9T.json", "data/class-9S.json"):
    if '"planned"' in files[name].read_text(encoding="utf-8"):
        faults.append(f"{name} says which patterns we planned")
faults += [f"missing crop: {name}" for name in sorted(crops - set(files))]

# Only these files may be there. So no key, planned answers, run files or source maps can slip in.
assets = re.compile(r"assets/[\w.-]+\.(js|css|woff2?)")
for name, path in files.items():
    if path.is_symlink() or not (name in needed or name in crops or assets.fullmatch(name)):
        faults.append(f"unexpected file: {name}")


def git(key):
    return subprocess.run(["git", "config", key], capture_output=True, text=True).stdout.strip()


# Words that only the answer key, the planned answers, a run file or a source map hold.
banned = ["expected_marks", "accepted_marks", "expected_points", "sourceMappingURL"]
# Paths from this computer and personal details.
banned += ["/Users/", "file://", str(Path.home()), str(root), git("user.name"), git("user.email")]
banned = [word.lower().encode() for word in banned if word]
# The paper names its author. No other file may.
author = git("user.name").lower().encode()


def contents(data, name):
    """The file, and for a PDF also the text of its compressed parts."""
    yield data
    if name.endswith(".pdf"):
        for stream in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
            try:
                yield zlib.decompress(stream)
            except zlib.error:
                pass


for name, path in files.items():
    for part in contents(path.read_bytes(), name):
        lower = part.lower()
        faults += [f"{name}: holds {word.decode()!r}" for word in banned if word in lower
                   and not (word == author and name.startswith("whitepaper."))]


class Links(HTMLParser):
    """Files that a page loads must be relative. A link to a source may be a full https address."""

    def __init__(self, name):
        super().__init__()
        self.name = name

    def handle_starttag(self, tag, attrs):
        for attr, value in attrs:
            if attr not in ("href", "src", "srcset", "action", "poster") or not value:
                continue
            if tag == "a" and value.startswith(("https://", "#")):
                continue
            if value.startswith("data:"):
                continue
            if value.startswith("/") or re.match(r"[a-z][a-z0-9+.-]*:", value, re.I):
                faults.append(f"{self.name}: not a relative link: {value}")
            elif not (dist / self.name).parent.joinpath(value.split("#")[0]).is_file():
                faults.append(f"{self.name}: broken link: {value}")


for name, path in files.items():
    if name.endswith(".html"):
        Links(name).feed(path.read_text(encoding="utf-8"))
    if name.endswith((".html", ".css")):
        for url in re.findall(r"url\(\s*['\"]?([^'\")]+)", path.read_text(encoding="utf-8")):
            if url.startswith(("/", "http:", "https:")):
                faults.append(f"{name}: not a relative address: {url}")

# The PDF may link only to public sources, never back to the app.
for url in re.findall(rb"/URI \((.*?)\)", files["whitepaper.pdf"].read_bytes()):
    if not url.startswith(b"https://"):
        faults.append(f"whitepaper.pdf: link that is not to a public source: {url.decode()}")

if faults:
    sys.exit("\n".join(sorted(set(faults))))
size = sum(p.stat().st_size for p in files.values())
print(f"Checked {len(files)} files, {len(crops)} crops. Total size: {size / 1_000_000:.1f} MB")
PY

rm -rf dist
cp -R web/dist dist
echo "UPLOAD: put everything inside $(pwd)/dist/ on any static web host. It is public once uploaded."
