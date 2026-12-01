# Copyright 2013-2020 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *
from spack.pkg.k4.key4hep_stack import Ilcsoftpackage


class Raida(CMakePackage, Ilcsoftpackage):
    """A utility package for the iLCSoft software framework"""

    homepage = "https://github.com/iLCSoft/raida"
    git = "https://github.com/iLCSoft/raida.git"
    url = "https://github.com/iLCSoft/raida/archive/v01-06.tar.gz"

    maintainers("jmcarcell")

    version("master", branch="master")
    version(
        "1.13",
        sha256="5beccbda640f8d461d88be66e9ba118d0667b545d1aac0243292396ae967e8f5",
    )
    version(
        "1.12.1",
        sha256="78959a11b2c75d1e61dd1f3f3ee325d531ec9cffe21ed21ce3649849d9b4082a",
    )
    version(
        "1.12",
        sha256="9f2f0399f3be91aa010f061b72310accd9eccd74bb2cad889ef9a234f9ff6131",
    )
    version(
        "1.11",
        sha256="20d6c5d79e7d813691d42ca03cfe139f0eac2e5398aeaa2a492bd500451eff71",
    )
    version(
        "1.10.0",
        sha256="de7023639efd6c05d72132fa322e7167d9c227a1964a06cfd8e144e478118ab1",
    )
    version(
        "01-10",
        sha256="de7023639efd6c05d72132fa322e7167d9c227a1964a06cfd8e144e478118ab1",
    )
    version(
        "1.9.0",
        sha256="53ad3fd7c62e5eba70e6d6099e5ef4d92920399afb7b31dc8008b6ad865a9e85",
    )

    depends_on("c", type="build")
    depends_on("cxx", type="build")

    depends_on("ilcutil")
    # Because of https://github.com/iLCSoft/RAIDA/pull/10, downstream packages will not work
    # after updating ilcutil to 1.9
    depends_on("ilcutil@1.9:", when="@1.12:")
    depends_on("root")

    def cmake_args(self):
        args = []
        # C++ Standard
        args.append(
            f"-DCMAKE_CXX_STANDARD={self.spec['root'].variants['cxxstd'].value}"
        )
        args.append("-DBUILD_TESTING=%s" % self.run_tests)
        return args
