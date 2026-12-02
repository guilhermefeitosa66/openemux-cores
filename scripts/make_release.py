#!/usr/bin/env python3
"""Assemble one release of openemux-cores from the build jobs' artifacts.

    make_release.py BUILT OUT RELEASE_TAG

BUILT holds one folder per platform, ``<os>-<arch>/`` (``linux-x86_64``,
``linux-aarch64``, ``windows-x86_64``, ``android-arm64-v8a``,
``android-x86_64``: split at the first hyphen, so an Android ABI stays whole
as the arch), each with the cores that platform
built, plus the source archive and the licences archive at its top. OUT
receives every asset of the release:

* each core, renamed ``<core>-<os>-<arch>.<so|dll>`` (one release holds every
  platform, so the names must differ);
* one ``<core>.info`` per core, the same on every platform, which is what lets
  a frontend show "PokeDaisy (Game Boy Advance)" instead of a filename;
* ``manifest.json``: what OpenEmux reads to find, install and verify a core;
* ``SHA256SUMS`` over all of the above, for ``sha256sum -c``;
* ``notes.md``: the release notes.

Only the standard library: the job that runs it installs nothing.
"""

import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
SCHEMA = 1


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def info_text(core, upstream):
    lines = [
        f'display_name = "{core["display_name"]}"',
        f'authors = "Lidor Itzhari"',
        f'supported_extensions = "{core["supported_extensions"]}"',
        f'corename = "{core["corename"]}"',
        f'license = "GPLv3"',
        f'display_version = "{upstream["tag"]}"',
        f'database = "{core["database"]}"',
        f'systemname = "{core["display_name"]}"',
        f'description = "{core["emulator"]}, with PokeDaisy\'s live companion. '
        f'Based on PokeDaisy by Lidor Itzhari - https://github.com/lidor30/pokedaisy"',
    ]
    return "\n".join(lines) + "\n"


def main(argv):
    built, out, tag = Path(argv[1]), Path(argv[2]), argv[3]
    upstream = json.loads((HERE / "upstream.json").read_text())
    catalog = json.loads((HERE / "cores.json").read_text())
    out.mkdir(parents=True, exist_ok=True)

    manifest = {
        "schema": SCHEMA,
        "release": tag,
        "upstream": dict(upstream),
        "attribution": catalog["attribution"],
        "info": {},
        "cores": [],
    }

    for core in catalog["cores"]:
        name = f'{core["core"]}.info'
        (out / name).write_text(info_text(core, upstream), encoding="utf-8")
        manifest["info"][core["core"]] = {"asset": name, "sha256": sha256(out / name)}

    for platform_dir in sorted(p for p in built.iterdir() if p.is_dir()):
        os_name, _, arch = platform_dir.name.partition("-")
        suffix = ".dll" if os_name == "windows" else ".so"
        for core in catalog["cores"]:
            source = platform_dir / (core["core"] + suffix)
            if not source.is_file():
                print(f"{platform_dir.name}: no {source.name}, left out", file=sys.stderr)
                continue
            asset = f'{core["core"]}-{os_name}-{arch}{suffix}'
            shutil.copyfile(source, out / asset)
            manifest["cores"].append({
                "core": core["core"],
                "file": source.name,
                "systems": core["systems"],
                "os": os_name,
                "arch": arch,
                "asset": asset,
                "size": (out / asset).stat().st_size,
                "sha256": sha256(out / asset),
            })
    if not manifest["cores"]:
        sys.exit("no core was built")

    for archive in sorted(built.glob("*.tar.gz")):
        shutil.copyfile(archive, out / archive.name)
        if archive.name.endswith("-source.tar.gz"):
            manifest["upstream"]["source_asset"] = archive.name

    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    sums = [f"{sha256(p)}  {p.name}" for p in sorted(out.iterdir()) if p.is_file() and p.name not in ("SHA256SUMS", "notes.md")]
    (out / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")

    built_rows = "\n".join(f'| `{c["asset"]}` | {", ".join(c["systems"])} | `{c["sha256"][:16]}…` |' for c in manifest["cores"])
    source_url = f'{upstream["repository"]}/-/tree/{upstream["commit"]}'
    notes = f"""PokeDaisy libretro cores for OpenEmux, built from source by this repository's CI.

**{catalog["attribution"]}**

- Upstream: [{upstream["name"]} {upstream["tag"]}]({upstream["repository"]}/-/tags/{upstream["tag"]}), commit [`{upstream["commit"]}`]({source_url})
- Source of these binaries (GPL 3.0 section 6): `{manifest["upstream"].get("source_asset", "the source archive")}` attached here, the upstream tree with the submodules the cores are built from.
- Licences: PokeDaisy is GPL 3.0 with an attribution term (section 7(b)), see `NOTICE`; the third-party licences (mGBA and armGBA MPL 2.0, DSperate / dsperate-lr / melonDS GPL 3.0, zlib, libretro.h MIT) are in the licences archive.
- Verify: `sha256sum -c SHA256SUMS`. OpenEmux checks each core against `manifest.json` before installing it.

| Asset | Consoles | SHA-256 |
|---|---|---|
{built_rows}
"""
    (out / "notes.md").write_text(notes, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv)
