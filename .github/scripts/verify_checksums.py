"""Verify the checksums and commits of the versions added between two git refs.

Usage: spack python verify_checksums.py <from_ref> <to_ref>

Same as `spack ci verify-versions`, which only works for the builtin repository,
but for the k4 repository.
"""

import os
import sys

import spack.ci
import spack.cmd.ci
import spack.repo
import spack.spec

try:
    import spack.util.tty as tty
except ImportError:
    import spack.llnl.util.tty as tty


def main():
    if len(sys.argv) != 3:
        tty.die(f"Usage: {sys.argv[0]} <from_ref> <to_ref>")
    from_ref, to_ref = sys.argv[1:]

    repo = spack.repo.PATH.get_repo("k4")
    packages = spack.repo.get_all_package_diffs("AC", repo, from_ref, to_ref)
    if not packages:
        tty.msg("No packages were added or changed")
        return

    success = True
    for name in sorted(packages):
        pkg = repo.get_pkg_class(name)(spack.spec.Spec(name))
        path = repo.package_path(name)
        if pkg.manual_download:
            tty.warn(f"Skipping {name}, it needs a manual download")
            continue

        url_versions = {}
        git_versions = {}
        for version, data in pkg.versions.items():
            if "sha256" in data:
                url_versions[version] = data["sha256"]
            elif "commit" in data:
                git_versions[version] = data["commit"]

        def added(versions):
            checksums = spack.ci.filter_added_checksums(
                versions.values(), path, from_ref=from_ref, to_ref=to_ref
            )
            return [v for v, c in versions.items() if c in checksums]

        # filter_added_checksums runs git diff in the current directory
        cwd = os.getcwd()
        os.chdir(os.path.dirname(path))
        try:
            new_url_versions = added(url_versions)
            new_git_versions = added(git_versions)
        finally:
            os.chdir(cwd)

        if not new_url_versions and not new_git_versions:
            tty.msg(f"No new versions for {name}")
        if new_url_versions:
            success &= spack.cmd.ci.validate_standard_versions(pkg, new_url_versions)
        if new_git_versions:
            success &= spack.cmd.ci.validate_git_versions(pkg, new_git_versions)

    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
