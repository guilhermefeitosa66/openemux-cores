# openemux-cores

Optional libretro cores for [OpenEmux](https://github.com/guilhermefeitosa66/OpenEmux), built here
from source and published as GitHub releases. OpenEmux never downloads a core binary from a third
party: it downloads these, and checks each one's SHA-256 against the release's `manifest.json`
before installing it.

Today that is PokeDaisy's cores:

**Based on PokeDaisy by Lidor Itzhari - https://github.com/lidor30/pokedaisy**

| Core | Consoles | Emulator under it |
|---|---|---|
| `pokedaisy_gbc_libretro` | Game Boy, Game Boy Color | mGBA |
| `pokedaisy_gba_libretro` | Game Boy Advance | armGBA |
| `pokedaisy_ds_libretro` | Nintendo DS | DSperate (Linux, Android), melonDS (Windows) |

Each draws PokeDaisy's live companion (party, bag, Pokédex, map, battle info) beside the game.
Built for Linux x86_64 and aarch64, Windows x86_64 and Android arm64-v8a and x86_64 (the ABIs OpenEmux
Android runs; API 26 and up).

## How a release is made

- `upstream.json` pins PokeDaisy's latest **stable** tag (never a beta) and its commit.
- [`build.yml`](.github/workflows/build.yml) runs on GitHub's runners when that pin changes on
  `main`: it checks the tag still points at the pinned commit, builds the cores with upstream's own
  CMake files (on Android, the DS core goes through [`android/ds`](android/ds), which applies the
  bionic and clang fixes PokeDaisy's own Android app applies, without changing the upstream tree),
  and publishes a release `pokedaisy-<tag>-b<build>` with:
  - the cores (`<core>-<os>-<arch>.so|.dll`) and their `.info` files;
  - `manifest.json`: upstream tag and commit, and per core its file, consoles, platform, size and
    SHA-256 (what OpenEmux reads, from `releases/latest/download/manifest.json`);
  - `SHA256SUMS` (`sha256sum -c SHA256SUMS`);
  - the source archive of the exact tree built (GPL 3.0 section 6) and the licences archive.
- [`check-upstream.yml`](.github/workflows/check-upstream.yml) runs monthly. When PokeDaisy has a
  newer stable release it opens a PR moving the pin. A maintainer reviews and merges it; nothing is
  rebuilt or published without that merge.

## Licences

PokeDaisy is GPL 3.0 with an attribution term (section 7(b)); see [NOTICE](NOTICE) for it and the
third-party components inside the cores. The scripts of this repository are MIT ([LICENSE](LICENSE)).
OpenEmux itself stays MIT: the cores are loaded by RetroArch, a separate process.

Pokemon is a trademark of Nintendo, Game Freak, Creatures and The Pokemon Company. No ROMs, BIOS
files or game data are included.
