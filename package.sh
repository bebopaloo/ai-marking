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
needed = {"index.html", "whitepaper.html", "whitepaper.pdf", "data/results.json", "data/hard-test.json",
          "data/verify.json", "data/science.json", "data/profile.json", "data/ten/patterns.json",
          "data/ten/patterns-4.json"}
ten_subjects = sorted(p.stem for p in (root / "data" / "ten" / "drafts").glob("*.json"))
needed |= {f"data/ten/{subject}.json" for subject in ten_subjects}
faults += [f"missing: {name}" for name in sorted(needed - set(files))]
if faults:
    sys.exit("\n".join(faults))

results = json.loads(files["data/results.json"].read_text(encoding="utf-8"))
if results["meta"]["source"] != "claude":
    faults.append("results.json does not come from Claude runs")
crops = {f"data/{a['crop']}" for a in results["answers"] if a["crop"]}
if results.get("tidy_example"):
    crops.add(f"data/{results['tidy_example']['image']}")
hard = json.loads(files["data/hard-test.json"].read_text(encoding="utf-8"))
if hard["source"] != "claude":
    faults.append("hard-test.json does not come from Claude runs")
hard_crops = {f"data/{a['crop']}" for a in hard["answers"] if a["crop"]}
faults += [f"hard-test.json: crop outside data/hard/: {n}" for n in hard_crops if not n.startswith("data/hard/")]
crops |= hard_crops
verify = json.loads(files["data/verify.json"].read_text(encoding="utf-8"))
catch_crops = {f"data/{i['crop']}" for i in verify["items"]}
faults += [f"verify.json: crop outside data/catch/: {n}" for n in catch_crops if not n.startswith("data/catch/")]
crops |= catch_crops
science = json.loads(files["data/science.json"].read_text(encoding="utf-8"))
if science["meta"]["source"] != "claude":
    faults.append("science.json does not come from Claude runs")
science_crops = {f"data/{a['crop']}" for a in science["answers"] if a["crop"]}
science_crops.add(f"data/{science['tidy_example']['image']}")
faults += [f"science.json: image outside data/science/: {n}" for n in science_crops
           if not n.startswith("data/science/")]
crops |= science_crops
for subject in ten_subjects:
    ten = json.loads(files[f"data/ten/{subject}.json"].read_text(encoding="utf-8"))
    if ten["meta"]["source"] != "claude":
        faults.append(f"ten/{subject}.json does not come from Claude runs")
    ten_crops = {f"data/{a['crop']}" for a in ten["answers"] if a["crop"]}
    faults += [f"ten/{subject}.json: image outside its folder: {n}" for n in ten_crops
               if not n.startswith(f"data/ten/{subject}/crops/")]
    crops |= ten_crops
# A profile may hold only the claims for the app: no mixed record, and no code of a record.
profiles = json.loads(files["data/profile.json"].read_text(encoding="utf-8"))
if set(profiles) != {"model", "profiles", "no_profile", "limit", "test"}:
    faults.append("profile.json holds something that the app does not need")
if "claude" not in profiles["model"]:
    faults.append("profile.json does not come from Claude runs")
faults += [f"missing crop: {name}" for name in sorted(crops - set(files))]

# Only these files may be there. So no key, planned answers, run files or source maps can slip in.
assets = re.compile(r"assets/[\w.-]+\.(js|css|woff2?)")
for name, path in files.items():
    if path.is_symlink() or not (name in needed or name in crops or assets.fullmatch(name)):
        faults.append(f"unexpected file: {name}")


def git(key):
    return subprocess.run(["git", "config", key], capture_output=True, text=True).stdout.strip()


# Words that only the answer key, the planned answers, a run file or a source map hold.
banned = ["expected_marks", "expected_flag", "accepted_marks", "smudge_line", "method_in_scheme",
          "expected_points", "sourceMappingURL"]
for key_file in ("data/class/key.json", "data/science/key.json"):
    key = json.loads((root / key_file).read_text(encoding="utf-8"))
    banned += [pattern["text"] for pattern in key["patterns"]]
# Paths from this computer and personal details. The paper may use a first name.
banned += ["/Users/", "file://", str(Path.home()), str(root), git("user.name"), git("user.email")]
banned = [word.lower().encode() for word in banned if word]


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
        faults += [f"{name}: holds {word.decode()!r}" for word in banned if word in lower]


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
