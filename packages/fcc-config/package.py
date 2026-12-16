# Copyright 2013-2020 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *


class FccConfig(CMakePackage):
    """Configuration files used in the FCC event processing chain"""

    homepage = "https://github.com/HEP-FCC/FCC-config"
    url = "https://github.com/HEP-FCC/FCC-config/archive/refs/tags/v0.1.0.tar.gz"
    git = "https://github.com/HEP-FCC/FCC-config"

    maintainers("jmcarcell")

    version("main", branch="main")
    version(
        "0.5.0",
        sha256="c212741317232394e1682fc06adf8c90a76677637fa8fa86277ca2d77fea8d42",
    )
    version(
        "0.4.0",
        sha256="d6cbfa1a3fde53eed357bc4752166762cefa1ea4d0d46f9ad6ae7e5a94a4ca88",
    )
    version(
        "0.3.0",
        sha256="9fa21dece2f934a774ca31df7da11b8291d5ab4f694b21931fc88024112ec6c2",
    )
    version(
        "0.2.0",
        sha256="d0d9261d5471656cf2db6a76c2171ce8caf6913e20975e19fd60ef82bb80fda2",
    )
    version(
        "0.1.0",
        sha256="f609d88a1a6fbbdad50b8988012d80b8dad5c5fe31d6788761a7b06e1561736c",
    )

    depends_on("cxx", type="build")
    depends_on("c", type="build", when="@:0.2")

    def cmake_args(self):
        args = []
        args.append("-DBUILD_TESTING=%s" % self.run_tests)
        return args

    def setup_run_environment(self, env):
        env.set("FCCCONFIG", join_path(self.prefix, "share", "FCC-config"))
