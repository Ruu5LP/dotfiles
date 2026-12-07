"""Refresh version records using public release metadata."""

import json
from pathlib import Path
import re
import sys
import tomllib
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
EXTENSIONS_PATH = ROOT / "home/.chezmoidata/vscode-extensions.json"
MISE_PATH = ROOT / "mise.toml"
MARKETPLACE = "https://marketplace.visualstudio.com/_apis/public/gallery/extensionquery"
GITLEAKS_RELEASE = "https://api.github.com/repos/gitleaks/gitleaks/releases/latest"
TARGETS = {
    "windows": {"win32-x64", "win32-arm64"},
    "macos": {"darwin-x64", "darwin-arm64"},
    "wsl": {"linux-x64", "linux-arm64"},
}
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
PRERELEASE_PROPERTY = "Microsoft.VisualStudio.Code.PreRelease"


def request_json(url, *, body=None, accept="application/json"):
    headers = {"Accept": accept, "User-Agent": "dotfiles-version-updater"}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    with urlopen(Request(url, data=data, headers=headers), timeout=45) as response:
        return json.load(response)


def marketplace_releases(extension_ids):
    criteria = [
        {"filterType": 8, "value": "Microsoft.VisualStudio.Code"},
        *({"filterType": 7, "value": extension_id} for extension_id in extension_ids),
    ]
    query = {
        "filters": [{"criteria": criteria, "pageNumber": 1, "pageSize": len(extension_ids)}],
        "assetTypes": [],
        "flags": 1 | 16,  # IncludeVersions and IncludeVersionProperties.
    }
    response = request_json(MARKETPLACE, body=query, accept="application/json;api-version=7.2-preview.1")
    return {
        f"{extension['publisher']['publisherName']}.{extension['extensionName']}".lower(): extension["versions"]
        for result in response["results"]
        for extension in result["extensions"]
    }


def latest_stable(releases, targets):
    versions = (
        item["version"]
        for item in releases
        if item.get("targetPlatform") in targets | {None, "undefined", "universal"}
        and VERSION.fullmatch(item["version"])
        and not any(
            prop["key"] == PRERELEASE_PROPERTY and prop["value"].lower() == "true"
            for prop in item.get("properties", [])
        )
    )
    return max(versions, key=lambda version: tuple(map(int, version.split("."))), default=None)


def updated_extensions(current):
    platforms = current["vscode"]["extensions"]
    extension_ids = sorted({name for records in platforms.values() for name in records})
    releases = marketplace_releases(extension_ids)
    for platform, records in platforms.items():
        for extension_id, previous in records.items():
            version = latest_stable(releases.get(extension_id, []), TARGETS[platform])
            if version is None:
                print(f"{platform}: no stable release found for {extension_id}; kept {previous}", file=sys.stderr)
            elif version != previous:
                print(f"{platform}: {extension_id} {previous} -> {version}")
                records[extension_id] = version
    return json.dumps(current, indent=2) + "\n"


def updated_mise(current):
    release = request_json(GITLEAKS_RELEASE, accept="application/vnd.github+json")
    version = release["tag_name"].removeprefix("v")
    if release["prerelease"] or release["draft"] or not VERSION.fullmatch(version):
        raise ValueError("Expected a published stable Gitleaks release")
    previous = tomllib.loads(current)["tools"]["gitleaks"]
    if previous == version:
        return current
    updated, count = re.subn(
        rf'(?m)^(gitleaks\s*=\s*"){re.escape(previous)}(".*)$',
        lambda match: match[1] + version + match[2],
        current,
    )
    if count != 1:
        raise ValueError("Expected one Gitleaks version in mise.toml")
    print(f"Gitleaks: {previous} -> {version}")
    return updated


def main():
    original_extensions = EXTENSIONS_PATH.read_text(encoding="utf-8")
    original_mise = MISE_PATH.read_text(encoding="utf-8")
    extensions = updated_extensions(json.loads(original_extensions))
    mise = updated_mise(original_mise)
    if extensions != original_extensions:
        EXTENSIONS_PATH.write_text(extensions, encoding="utf-8", newline="\n")
    if mise != original_mise:
        MISE_PATH.write_text(mise, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
