"""Writes Plugins/*.xml, the list that Pulsar reads, from the catalog of Keen's Prototype Hub. Run by .github/workflows/update.yml."""
import json
import pathlib
import re
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET

RELEASE = "https://github.com/KeenSoftwareHouse/PrototypeHubCatalogPublic/releases/download/catalog/"
REPO = "Denney-tech/SE2-Prototypes-for-Pulsar"
XSI = "http://www.w3.org/2001/XMLSchema-instance"
ROOT = pathlib.Path(__file__).parent


def entry(plugin, loader):
    manifest, package, scan = plugin["manifest"], plugin["package"], plugin["scan"]
    asset, sha256 = package["asset"], package["sha256"]
    if not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*\.zip", asset) or not re.fullmatch(r"[0-9a-fA-F]{64}", sha256):
        raise ValueError("unexpected package " + repr((asset, sha256)))

    text = [manifest["description"]]
    keys = [k["input"].replace("::", " ") + ": " + k["use"] for k in manifest.get("keys") or []]
    if keys:
        text += ["", "Keys:"] + keys
    if manifest.get("notes"):
        text += ["", manifest["notes"]]
    text += ["", f"Version {manifest['version']}, built for game {scan['builtAgainst']}. From Keen's Prototype Hub, listed here unofficially."]

    root = ET.Element("PluginData", {f"{{{XSI}}}type": "GitHubPlugin"})
    for name, value in (
        ("Id", plugin["id"]),
        ("RepoId", REPO),
        ("Commit", loader),
        ("FriendlyName", manifest["name"] + " (prototype)"),
        ("Author", manifest["author"]),
        ("Tooltip", re.split(r"(?<=[.:]) ", manifest["description"])[0].rstrip(":")),
        ("Description", "\n".join(text)),
    ):
        ET.SubElement(root, name).text = value
    ET.SubElement(ET.SubElement(root, "SourceDirectories"), "Directory").text = "Loader"
    ET.SubElement(root, "Asset", {"Name": "Prototype", "Url": RELEASE + asset, "Sha256": sha256, "Extract": "true"})
    ET.indent(root)
    return ET.tostring(root, encoding="unicode", xml_declaration=False) + "\n"


def main():
    with urllib.request.urlopen(RELEASE + "catalog.json", timeout=60) as response:
        catalog = json.load(response)
    if catalog["schema"] != 1:
        sys.exit(f"The catalog has schema {catalog['schema']}, this script knows 1.")

    # Pulsar compiles the loader as it was at this commit
    loader = subprocess.run(["git", "log", "-1", "--format=%H", "--", "Loader"], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()
    entries, failed = {}, []
    for plugin in catalog["plugins"]:
        try:
            if not re.fullmatch(r"[A-Za-z0-9_-]+", plugin["id"]):
                raise ValueError("unexpected id")
            entries[plugin["id"] + ".xml"] = entry(plugin, loader)
        except (KeyError, TypeError, ValueError) as error:
            failed.append(f"{plugin.get('id')}: {error!r}")
    if not entries:
        sys.exit("No usable prototype in the catalog; the list stays as it was. " + "; ".join(failed))

    folder = ROOT / "Plugins"
    folder.mkdir(exist_ok=True)
    for old in folder.glob("*.xml"):
        if old.name not in entries:
            old.unlink()
    for name, text in entries.items():
        (folder / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(entries)} prototypes listed")
    for line in failed:
        print("::warning::left out " + line)


if __name__ == "__main__":
    main()
