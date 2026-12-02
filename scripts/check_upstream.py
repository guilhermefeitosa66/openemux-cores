#!/usr/bin/env python3
"""Is there a newer stable PokeDaisy than the one upstream.json pins?

Reads the GitLab tags, keeps the stable ones (``v1.6.2.2``, never
``v1.7.0-beta.3``), and when the newest is newer than the pin, rewrites
upstream.json with its tag and commit and prints the tag. Prints nothing
otherwise. Standard library only.
"""

import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

PIN = Path(__file__).resolve().parent.parent / "upstream.json"
STABLE = re.compile(r"^v(\d+(?:\.\d+){1,3})$")


def version(tag):
    match = STABLE.match(tag)
    return tuple(int(part) for part in match.group(1).split(".")) if match else None


def gitlab_tags(repository):
    project = urllib.parse.quote(urllib.parse.urlparse(repository).path.strip("/"), safe="")
    tags, page = [], 1
    while True:
        url = f"https://gitlab.com/api/v4/projects/{project}/repository/tags?per_page=100&page={page}"
        request = urllib.request.Request(url, headers={"User-Agent": "openemux-cores"})
        with urllib.request.urlopen(request, timeout=30) as response:
            batch = json.load(response)
        if not batch:
            return tags
        tags.extend(batch)
        page += 1


def main():
    pin = json.loads(PIN.read_text())
    current = version(pin["tag"])
    best = None
    for tag in gitlab_tags(pin["repository"]):
        parsed = version(tag["name"])
        if parsed and (best is None or parsed > best[0]):
            best = (parsed, tag["name"], tag["commit"]["id"])
    if best is None or (current is not None and best[0] <= current):
        return
    pin["tag"], pin["commit"] = best[1], best[2]
    PIN.write_text(json.dumps(pin, indent=2) + "\n")
    print(best[1])


if __name__ == "__main__":
    sys.exit(main())
