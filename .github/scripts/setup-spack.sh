#!/bin/bash
# Clone Spack and spack-packages at the commits pinned in this repository,
# apply .cherry-pick and add this repository. Spack is added to GITHUB_PATH
# so that the next steps can use it.
set -euo pipefail

KEY4HEP_SPACK_ROOT=${KEY4HEP_SPACK_ROOT:-${GITHUB_WORKSPACE}}

git clone -q https://github.com/spack/spack /opt/spack
git -C /opt/spack checkout -q "$(cat "${KEY4HEP_SPACK_ROOT}/.latest-commit")"
git clone -q https://github.com/spack/spack-packages /opt/spack-packages
git -C /opt/spack-packages checkout -q "$(cat "${KEY4HEP_SPACK_ROOT}/.latest-packages-commit")"

export PATH=/opt/spack/bin:${PATH}
spack repo set --destination /opt/spack-packages builtin

# .cherry-pick uses git cherry-pick, which needs an identity
git config --global user.name "github-actions"
git config --global user.email "github-actions@github.com"
# The checkout is owned by a different user in container jobs
git config --global --add safe.directory "${KEY4HEP_SPACK_ROOT}"
cd /opt/spack-packages
# shellcheck source=/dev/null
source "${KEY4HEP_SPACK_ROOT}/.cherry-pick"
cd - > /dev/null

spack repo add "${KEY4HEP_SPACK_ROOT}"
spack repo list

if [ -n "${GITHUB_PATH:-}" ]; then
    echo /opt/spack/bin >> "${GITHUB_PATH}"
fi
