"""Give each validated public installer a numbered alpha and publish its readout."""
from copy import copy
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

BUILD_FILE = Path("build.json")
ARCHIVE = "Asphyxia-UI.zip"
TOC = "Asphyxia-UI/Asphyxia-UI.toc"
BUILD_INFO = "Asphyxia-UI/Core/BuildInfo.lua"
VERSION_LINE = re.compile(rb"(?m)^(## Version:[ \t]*)([^\r\n]+)")
ALPHA = re.compile(r"(\d+\.\d+)\.(\d+)-alpha")
SOURCE_LINE = re.compile(r"^Addon commit: ([0-9a-f]{40})$", re.MULTILINE)
PUBLISHED_LINE = re.compile(r"^Source build published: (\S+)$", re.MULTILINE)


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)


def asset(release):
    return next((a for a in release["assets"] if a["name"] == ARCHIVE
                 and a["state"] == "uploaded"), None)


def next_alpha(source_version, previous_versions):
    match = ALPHA.fullmatch(source_version)
    if not match:
        raise ValueError(f"Expected an alpha installer, got {source_version!r}")
    train, patch = match.groups()
    for version in previous_versions:
        previous = ALPHA.fullmatch(version)
        if previous and previous[1] == train:
            patch = max(int(patch), int(previous[2]) + 1)
    return f"{train}.{patch}-alpha"


def stamp_installer(original, output, expected_commit, source_version, version):
    with ZipFile(original) as source:
        stamp = re.search(rb'AsphyxiaUIStandalone\.buildCommit = "([0-9a-f]{40})"',
                          source.read(BUILD_INFO))
        if not stamp or not stamp[1].decode().startswith(expected_commit):
            raise ValueError("The rolling ZIP and the synchronized addon commit differ")
        toc = source.read(TOC)
        if [value.strip() for _, value in VERSION_LINE.findall(toc)] != [source_version.encode()]:
            raise ValueError("The rolling ZIP and the synchronized addon version differ")
        updated_toc = VERSION_LINE.sub(lambda line: line[1] + version.encode(), toc)
        with ZipFile(output, "w") as target:
            target.comment = source.comment
            for item in source.infolist():
                data = updated_toc if item.filename == TOC else source.read(item)
                target.writestr(copy(item), data, compress_type=item.compress_type,
                                compresslevel=9 if item.compress_type == ZIP_DEFLATED else None)
    return stamp[1].decode()


def publish():
    if json.loads(Path("download-policy.json").read_text()).get("access") != "public":
        print("Public installer publication is disabled.")
        return
    repo = os.environ["GITHUB_REPOSITORY"]
    upstream = json.loads(Path("site.json").read_text())["hero"]
    short, base = upstream["commit"], upstream["version"]
    if not re.fullmatch(r"[0-9a-f]{7,40}", short):
        raise ValueError("Invalid source commit")
    if not ALPHA.fullmatch(base):
        print(f"Public alpha publishing is paused for source version {base}.")
        return

    pages = gh("api", "--paginate", "--slurp", f"repos/{repo}/releases?per_page=100")
    releases = [release for page in json.loads(pages) for release in page]
    source = next(r for r in releases if r["tag_name"] == "asphyxia-latest")
    source_asset = asset(source)
    if not source_asset or source["name"] != f"Asphyxia-UI {base} (build {short})":
        raise ValueError("Waiting for the rolling release and site.json to agree")

    state = json.loads(BUILD_FILE.read_text())
    versions = [state["version"]]
    current = None
    for release in releases:
        tag = release["tag_name"]
        if not tag.startswith("v") or not ALPHA.fullmatch(tag[1:]):
            continue
        versions.append(tag[1:])
        source_line = SOURCE_LINE.search(release["body"] or "")
        if source_line and source_line[1].startswith(short):
            current = release
            full_commit = source_line[1]
            break

    if current and not current["draft"] and asset(current):
        version = current["tag_name"][1:]
    else:
        version = current["tag_name"][1:] if current else next_alpha(base, versions)
        tag = "v" + version
        with tempfile.TemporaryDirectory() as directory:
            stage = Path(directory)
            gh("release", "download", "asphyxia-latest", "--repo", repo,
               "--pattern", ARCHIVE, "--dir", str(stage))
            original = stage / ARCHIVE
            digest = source_asset.get("digest")
            if digest:
                with original.open("rb") as stream:
                    actual = hashlib.file_digest(stream, "sha256").hexdigest()
                if "sha256:" + actual != digest:
                    raise ValueError("The rolling ZIP changed during download")
            output = stage / "public" / ARCHIVE
            output.parent.mkdir()
            full_commit = stamp_installer(original, output, short, base, version)
            if current:
                if not current["draft"]:
                    raise ValueError(f"Published tag {tag} is missing its installer")
                gh("release", "upload", tag, str(output), "--repo", repo, "--clobber")
                gh("release", "edit", tag, "--repo", repo, "--draft=false")
            else:
                notes = (f"Public alpha installer for WoW Forever.\n\nAddon commit: {full_commit}\n"
                         f"Source build published: {source_asset['updated_at']}\n")
                gh("release", "create", tag, str(output), "--repo", repo, "--prerelease",
                   "--latest=false", "--target", os.environ["GITHUB_SHA"], "--title",
                   f"Asphyxia-UI {version} (build {short})", "--notes", notes)
        current = json.loads(gh("api", f"repos/{repo}/releases/tags/{tag}"))

    download = asset(current)
    if current["draft"] or not current["prerelease"] or not download:
        raise ValueError("The numbered alpha installer is unavailable")
    published = PUBLISHED_LINE.search(current["body"] or "")
    record = {"version": version, "commit": full_commit,
              "updated": published[1] if published else source_asset["updated_at"],
              "download": download["browser_download_url"]}
    if record != state:
        BUILD_FILE.write_text(json.dumps(record, indent=2) + "\n")
    print(f"{version} ({short})")


if __name__ == "__main__":
    publish()
