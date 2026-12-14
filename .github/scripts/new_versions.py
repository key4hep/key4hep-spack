"""Find the tags newer than the latest version in the recipes of the k4 repository.

Usage: spack python new_versions.py [package ...]

By default all the packages in the k4 repository except the ones in EXCLUDED are
checked. Prints a JSON list with the package, the new versions and a description
for each package with new versions. Versions are named like the existing ones in
the recipe: 00-27 for k4geo or 1.38.3 for v01-38-03 in iLCSoft packages. Tags
that are not only numbers (release candidates, pre-releases...), have a single
number or look like a date are skipped, and only the newest MAX_VERSIONS are kept.
"""

import json
import re
import subprocess
import sys

import spack.repo
import spack.version

TAG_REGEX = re.compile(r"^[^0-9]*([0-9]+(?:[.-][0-9]+)+)$")
MAX_VERSIONS = 3
EXCLUDED = {
    "cepcsw",
    "cluestering",
    "hep-flare",
    "larcontent",
    "py-pybdsim",
    "py-pyhepmc",
    "py-pymadx",
}


def remote_tags(url):
    out = subprocess.run(
        ["git", "ls-remote", "--tags", "--refs", url],
        capture_output=True,
        text=True,
        timeout=120,
        env={"GIT_TERMINAL_PROMPT": "0"},
    )
    if out.returncode:
        print(
            f"Failed to list the tags of {url}: {out.stderr.strip()}", file=sys.stderr
        )
        return []
    return [line.split("refs/tags/", 1)[1] for line in out.stdout.splitlines()]


def new_versions(cls):
    known = [
        v
        for v in cls.versions
        if isinstance(v, spack.version.StandardVersion) and not v.isdevelop()
    ]
    if not getattr(cls, "git", None) or not known:
        return []
    latest = max(known)
    dashed = "-" in str(latest)
    known_strings = {str(v) for v in known}

    found = set()
    for tag in remote_tags(cls.git):
        match = TAG_REGEX.match(tag)
        if not match:
            continue
        name = match.group(1)
        if int(re.split("[.-]", name)[0]) > 1000:
            continue
        if not dashed:
            name = ".".join(str(int(c)) for c in re.split("[.-]", name))
        if name not in known_strings and spack.version.Version(name) > latest:
            found.add(name)
    return sorted(found, key=spack.version.Version, reverse=True)[:MAX_VERSIONS]


def main():
    repo = spack.repo.PATH.get_repo("k4")
    names = sys.argv[1:] or sorted(set(repo.all_package_names()) - EXCLUDED)
    result = []
    for name in names:
        versions = new_versions(repo.get_pkg_class(name))
        if versions:
            if len(versions) == 1:
                text = versions[0]
            else:
                text = ", ".join(versions[:-1]) + " and " + versions[-1]
            result.append(
                {
                    "package": name,
                    "versions": " ".join(versions),
                    "title": f"Add {name} {text}",
                }
            )
    print(json.dumps(result))


if __name__ == "__main__":
    main()
