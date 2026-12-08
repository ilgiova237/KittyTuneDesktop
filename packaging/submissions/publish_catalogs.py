#!/usr/bin/env python3
"""Publish the prepared WinGet PR and dedicated Scoop/Homebrew catalogs via gh.

Preview is the default. Requires Python 3 and an authenticated GitHub CLI;
there are no GPT/LLM calls. AppImageHub is already live and is never duplicated.
"""
import argparse
import base64
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from urllib.parse import quote, urlencode

ROOT = Path(__file__).resolve().parent
OWNER = "ilgiova237"
UPSTREAM = "alan7383/KittyTuneDesktop"
VERSION = "2.0.0"
WINGET = "microsoft/winget-pkgs"
VERSION_PATH = "manifests/k/KittyTune/KittyTune/2.0.0"
BRANCH = "kittytune-2.0.0"
CATALOGS = {
    "scoop": ("scoop-kittytune", "bucket/kittytune.json"),
    "homebrew": ("homebrew-kittytune", "Casks/kittytune.rb"),
}


def api(endpoint, data=None, missing_ok=False):
    command = ["gh", "api", endpoint]
    if data is not None:
        command += ["--method", "POST", "--input", "-"]
    result = subprocess.run(command, input=json.dumps(data) if data is not None else None,
                            capture_output=True, text=True, check=False)
    if result.returncode:
        if missing_ok and "(HTTP 404)" in result.stderr:
            return None
        raise RuntimeError(result.stderr.strip() or "GitHub API request failed")
    return json.loads(result.stdout)


def bundled(platform):
    directory = ROOT / "catalogs" / platform
    return {p.relative_to(directory).as_posix(): p.read_text(encoding="utf-8")
            for p in directory.rglob("*") if p.is_file()}


def verify_release(files):
    releases = api(f"repos/{UPSTREAM}/releases?per_page=100")
    stable = [r for r in releases if not r["draft"] and not r["prerelease"]
              and re.fullmatch(r"v\d+\.\d+\.\d+", r["tag_name"])]
    latest = max(stable, key=lambda r: tuple(map(int, r["tag_name"][1:].split("."))))
    if latest["tag_name"] != "v" + VERSION:
        raise RuntimeError("A newer upstream release exists. Refresh and test the bundle first: "
                           + latest["tag_name"])
    text = "\n".join(files.values())
    if "github.com/ilgiova237/KittyTuneDesktop" in text:
        raise RuntimeError("Package metadata must point to Alan's original repository")
    expected = {
        "KittyTune-2.0.0-x64.msi": "cea3a1e6ba0a0820ece7c304ee34b3a2bc846b6b002869990063a2d42e9ec48e",
        "KittyTune-2.0.0-Windows-Portable-x64.zip": "351ab90c0dbe8b7fc50ad3c77738fd7afa916ab67a85b3582a0547e043d468f3",
        "KittyTune-2.0.0-arm64.dmg": "8266568319bf07b8a228a04842dea070bc6c0398e05e93e5f56a7852c08e153e",
        "KittyTune-2.0.0-x64.dmg": "45e131e1bd573cd4e8362cc2cee2d6e7496ffc5245cf999d20f0fe7c07d6dd79",
    }
    assets = {a["name"]: a for a in latest["assets"]}
    for name, checksum in expected.items():
        asset = assets.get(name, {})
        if asset.get("digest", "").lower() != "sha256:" + checksum:
            raise RuntimeError("Release asset digest changed or is missing: " + name)
        if asset.get("browser_download_url") != f"https://github.com/{UPSTREAM}/releases/download/v{VERSION}/{name}":
            raise RuntimeError("Unexpected upstream download URL: " + name)
        if checksum not in text.lower():
            raise RuntimeError("Bundled checksum does not match the verified release: " + name)


def commit_files(repo, parent, tree, files, message):
    entries = [{"path": p, "mode": "100644", "type": "blob", "content": content}
               for p, content in files.items()]
    new_tree = api(f"repos/{repo}/git/trees", {"base_tree": tree, "tree": entries})
    commit = api(f"repos/{repo}/git/commits", {
        "message": message, "tree": new_tree["sha"], "parents": [parent]})
    return commit["sha"]


def publish_custom(platform):
    name, path = CATALOGS[platform]
    repo = OWNER + "/" + name
    files = bundled(platform)
    install = (f"scoop bucket add kittytune https://github.com/{repo}\nscoop install kittytune"
               if platform == "scoop" else f"brew install --cask {OWNER}/kittytune/kittytune")
    files["README.md"] = (
        "# KittyTune " + ("Scoop bucket" if platform == "scoop" else "Homebrew tap") + "\n\n"
        f"Community package definitions for [KittyTune](https://github.com/{UPSTREAM}).\n"
        "Downloads and update checks use Alan's original releases. This repository\n"
        "is a package catalog, not an application fork or the official upstream project.\n\n"
        f"```sh\n{install}\n```\n\n"
        "Version 2.0.0. Quit KittyTune before updating through your package manager.\n"
        "Normal uninstall preserves the application's existing user data.\n"
        "Use the package manager for updates; the published app's in-app updater\n"
        "does not yet implement the prepared package-ownership integration.\n\n"
        "A custom catalog does not mean acceptance into Scoop Extras or Homebrew Cask.\n"
    )
    metadata = api("repos/" + repo, missing_ok=True)
    created = metadata is None
    if created:
        subprocess.run(["gh", "repo", "create", repo, "--public", "--add-readme",
                        "--description", "KittyTune package definitions using Alan's original releases"], check=True)
        metadata = api("repos/" + repo)
    if metadata.get("fork") or metadata.get("private"):
        raise RuntimeError("Expected a public dedicated catalog: " + repo)
    if not created:
        for file, content in files.items():
            if file == 'README.md':
                continue  # Catalog documentation evolves independently of the recipe.
            item = api(f"repos/{repo}/contents/{file}", missing_ok=True)
            if not item or base64.b64decode(item["content"]).decode("utf-8") != content:
                raise RuntimeError("Existing catalog differs; inspect it before changing: " + repo)
        print("Already published:", "https://github.com/" + repo)
        return
    branch = metadata["default_branch"]
    ref = api(f"repos/{repo}/git/ref/heads/{quote(branch, safe='')}")
    parent = ref["object"]["sha"]
    tree = api(f"repos/{repo}/git/commits/{parent}")["tree"]["sha"]
    sha = commit_files(repo, parent, tree, files, f"Add KittyTune {VERSION} package definition")
    # GitHub's non-forced ref update rejects a concurrent/divergent update.
    result = subprocess.run(["gh", "api", f"repos/{repo}/git/refs/heads/{quote(branch, safe='')}",
                             "--method", "PATCH", "--input", "-"],
                            input=json.dumps({"sha": sha, "force": False}), capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip())
    published = api(f"repos/{repo}/contents/{path}")
    if base64.b64decode(published["content"]).decode("utf-8") != files[path]:
        raise RuntimeError("Catalog publication could not be verified: " + repo)
    print("Published:", "https://github.com/" + repo)
    print(install)


def submit_winget():
    if api(f"repos/{WINGET}/contents/{VERSION_PATH}", missing_ok=True) is not None:
        print("WinGet manifest is already present in the community repository.")
        return
    matches = api("search/issues?" + urlencode({"q": f"repo:{WINGET} is:pr KittyTune in:title"}))
    if matches["items"]:
        for item in matches["items"]:
            print("Existing WinGet PR; review rather than duplicate:", item["html_url"])
        return
    repo = OWNER + "/winget-pkgs"
    metadata = api("repos/" + repo, missing_ok=True)
    if metadata is None:
        api(f"repos/{WINGET}/forks", {"default_branch_only": True})
        for attempt in range(6):
            metadata = api("repos/" + repo, missing_ok=True)
            if metadata:
                break
            time.sleep(5)
        if metadata is None:
            raise RuntimeError("GitHub is still creating the WinGet fork. Run again later.")
    if metadata.get("parent", {}).get("full_name", "").lower() != WINGET.lower():
        raise RuntimeError("The destination is not a fork of microsoft/winget-pkgs")
    upstream = api("repos/" + WINGET)
    base = upstream["default_branch"]
    head = api(f"repos/{WINGET}/git/ref/heads/{quote(base, safe='')}")["object"]["sha"]
    tree = api(f"repos/{WINGET}/git/commits/{head}")["tree"]["sha"]
    files = {path: content.replace("\r\n", "\n").replace("\n", "\r\n")
             for path, content in bundled("winget").items()}
    if len(files) != 3 or any(not p.startswith(VERSION_PATH + "/") for p in files):
        raise RuntimeError("WinGet submission must contain exactly one version's three manifests")
    existing = api(f"repos/{repo}/git/ref/heads/{BRANCH}", missing_ok=True)
    if existing is None:
        sha = commit_files(repo, head, tree, files, f"New package: KittyTune.KittyTune version {VERSION}")
        api(f"repos/{repo}/git/refs", {"ref": "refs/heads/" + BRANCH, "sha": sha})
    else:
        comparison = api(f"repos/{repo}/compare/{head}...{BRANCH}")
        if {f["filename"] for f in comparison["files"]} != set(files):
            raise RuntimeError("Existing WinGet branch has a different diff; inspect it first")
        for path, content in files.items():
            item = api(f"repos/{repo}/contents/{path}?ref={BRANCH}")
            if base64.b64decode(item["content"]).decode("utf-8") != content:
                raise RuntimeError("Existing WinGet branch differs; refusing to overwrite it")
    body = (ROOT / "catalogs" / "winget-pr.md").read_text(encoding="utf-8")
    result = api(f"repos/{WINGET}/pulls", {"title": f"New package: KittyTune.KittyTune version {VERSION}",
                 "head": OWNER + ":" + BRANCH, "base": base, "body": body,
                 "draft": True, "maintainer_can_modify": True})
    print("Created draft WinGet PR:", result["html_url"])
    print("Review the Microsoft CLA request personally; this program does not sign it.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--submit", action="store_true", help="Create the custom catalogs and draft WinGet PR")
    parser.add_argument("--only", nargs="+", choices=["winget", "scoop", "homebrew", "appimagehub"])
    args = parser.parse_args(argv)
    selected = args.only or ["winget", "scoop", "homebrew", "appimagehub"]
    for platform in selected:
        if platform == "appimagehub":
            print("AppImageHub already live: https://appimage.github.io/KittyTuneDesktop/")
        else:
            destination = WINGET + " (draft PR)" if platform == "winget" else OWNER + "/" + CATALOGS[platform][0]
            print(platform + " -> " + destination)
    if not args.submit or set(selected) == {"appimagehub"}:
        if not args.submit:
            print("Preview only. Use --submit after reviewing the bundled definitions.")
        return
    if not shutil.which("gh"):
        raise RuntimeError("Install GitHub CLI, then sign in with gh auth login")
    if api("user")["login"].lower() != OWNER:
        raise RuntimeError("Sign in as " + OWNER + " before publication")
    all_files = {f"{platform}/{path}": content for platform in ["winget", "scoop", "homebrew"]
                 for path, content in bundled(platform).items()}
    verify_release(all_files)
    failed = False
    for platform in selected:
        try:
            if platform in CATALOGS:
                publish_custom(platform)
            elif platform == "winget":
                submit_winget()
        except (RuntimeError, subprocess.CalledProcessError) as error:
            failed = True
            print(platform + ": " + str(error), file=sys.stderr)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as error:
        raise SystemExit(str(error))
