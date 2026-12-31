"""Puts the newest release of every plugin into one zip: python build.py [folder with the zips]"""
import io
import json
import os
import re
import sys
import urllib.request
import zipfile

# repository, release file, folder inside the plugins folder
PLUGINS = (
    ("Docking_Bay_UI", r"Docking_Bay_UI\.zip", "Docking_Bay_UI"),
    ("beep-beep-gui", r"beep-beep-gui\.zip", "beep-beep-gui"),
    ("SIDE-Kick", r"Side-Kick_\d+\.zip", "Side-Kick"),
    ("Salty", r"Salty\.zip", "salty"),
    ("Kill-Spots", r"Kill-Spots\.zip", "KillSpots"),
)
SKIP = re.compile(r"(^|/)(tests|\.github|docs)/|(^|/)\.git\w+$")
OUT = "EDMC-Megapack.zip"


def fetch(url):
    headers = {"User-Agent": "EDMC-Megapack"}
    if os.environ.get("GITHUB_TOKEN") and url.startswith("https://api.github.com/"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as reply:
        return reply.read()


def newest(repo, pattern, folder):
    """(version, zip) of the newest release, from GitHub or from a local folder."""
    if folder:
        name = next(n for n in os.listdir(folder) if re.fullmatch(pattern, n))
        with open(os.path.join(folder, name), "rb") as handle:
            return "local", handle.read()
    release = json.loads(fetch(f"https://api.github.com/repos/Duceowen/{repo}/releases/latest"))
    asset = next(a for a in release["assets"] if re.fullmatch(pattern, a["name"]))
    return release["tag_name"].lstrip("v"), fetch(asset["browser_download_url"])


def main():
    local = sys.argv[1] if len(sys.argv) > 1 else None
    versions = []
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as pack:
        for repo, pattern, folder in PLUGINS:
            version, data = newest(repo, pattern, local)
            versions.append(f"- [{folder}](https://github.com/Duceowen/{repo}) {version}")
            names = set()
            with zipfile.ZipFile(io.BytesIO(data)) as plugin:
                files = [n for n in plugin.namelist() if not n.endswith("/")]
                # most zips hold the plugin's folder, Side-Kick's holds the files themselves
                top = "" if "load.py" in files else files[0].split("/")[0] + "/"
                for name in files:
                    inner = name[len(top):]
                    if name.startswith(top) and not SKIP.search(inner):
                        pack.writestr(f"{folder}/{inner}", plugin.read(name))
                        names.add(inner)
            missing = {"load.py", "LICENSE"} - names
            if missing:
                sys.exit(f"{repo} {version} has no {' or '.join(sorted(missing))}")
    with open("versions.md", "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(versions) + "\n")
    print("\n".join(versions))


if __name__ == "__main__":
    main()
