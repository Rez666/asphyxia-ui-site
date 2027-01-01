"""Remove anonymous access to installer releases without deleting releases or assets."""
import json
import os
from pathlib import Path
import re
import subprocess

EXPECTED = "Rez666/asphyxia-ui-site"
ARCHIVE = "Asphyxia-UI.zip"
TAG = re.compile(r"v\d+\.\d+\.\d+-alpha\Z")

def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)

def releases(repo):
    pages = json.loads(gh("api", "--paginate", "--slurp", f"repos/{repo}/releases?per_page=100"))
    return [release for page in pages for release in page]

def assets(release):
    return sorted((a["id"], a["name"], a["size"], a.get("digest")) for a in release["assets"])

def installer(release):
    return (release["tag_name"] == "asphyxia-latest" or TAG.fullmatch(release["tag_name"])) and any(a["name"] == ARCHIVE for a in release["assets"])

def close():
    if json.loads(Path("download-policy.json").read_text()).get("access") != "private-alpha":
        print("Private alpha access is not selected.")
        return
    repo = os.environ["GITHUB_REPOSITORY"]
    if repo.lower() != EXPECTED.lower():
        raise ValueError("Refusing to change releases in another repository")
    candidates = [r for r in releases(repo) if installer(r)]
    original = {r["id"]: assets(r) for r in candidates}
    if not original:
        raise ValueError("No installer releases were found")
    # No deletions. Mark only known installer releases as drafts, preserving tags and assets.
    for r in candidates:
        if not r["draft"]:
            changed = json.loads(gh("api", "--method", "PATCH", f"repos/{repo}/releases/{r['id']}", "-F", "draft=true"))
            if changed["id"] != r["id"] or not changed["draft"] or assets(changed) != original[r["id"]]:
                raise ValueError(f"Draft verification failed for {r['tag_name']}")
        print(f"Private draft: {r['tag_name']}", flush=True)
    after = {r["id"]: r for r in releases(repo) if installer(r)}
    if after.keys() != original.keys() or any(not r["draft"] or assets(r) != original[rid] for rid, r in after.items()):
        raise ValueError("Installer draft/asset inventory changed unexpectedly")
    print(f"Verified {len(after)} installer releases as drafts; no releases or assets deleted.")

if __name__ == "__main__":
    close()
