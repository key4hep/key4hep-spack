from spack.package import *
from spack.pkg.k4.key4hep_stack import Key4hepPackage


class K4rectracker(CMakePackage, Key4hepPackage):
    """Tracking detectors (and similar) digitization and reconstruction using Gaudi in native key4hep"""

    homepage = "https://github.com/key4hep/k4RecTracker"
    url = "https://github.com/key4hep/k4RecTracker/archive/refs/tags/v0.3.0.tar.gz"
    git = "https://github.com/key4hep/k4RecTracker.git"

    version("main", branch="main")
    version(
        "0.9.1",
        sha256="93932a1371d2c4b417603a4ac61caa5af50a46b05b1021dad8a0c64239637811",
    )
    version(
        "0.9.0",
        sha256="9d2d9468613abc7e7c5e45b26f925c8efe445783a6a4dd6eac8cfb729c39bbbd",
    )
    version(
        "0.8.0",
        sha256="078b78d3f9ab9358f0379e615047434b95adc675cd276875d30546ea4ad03f6e",
    )
    version(
        "0.7.0",
        sha256="4e1a07b1465a2e17e6b9d3999d51149b1cf2e727f9cb8064bac640bdfb8cbc4d",
    )
    version(
        "0.6.0",
        sha256="2d8448d7603767913d840b0d3043bf8982582f9309b37399a6a37ce8ab3c7644",
    )
    version(
        "0.5.0",
        sha256="82bc11059689676585a5494be86849b800ef86965485271c325ea4f3176caaac",
    )
    version(
        "0.4.0",
        sha256="c93d75df8d219d821617b9365ef3034aa5ba69617a626585f438f2f06bfa8e5f",
    )
    version(
        "0.3.0",
        sha256="e945be69b1b4d51b07e8e806e366893af84369a9d63b04deee691aa10d591a02",
    )

    variant(
        "tracking",
        default=True,
        when="@0.8.0:",
        description="Build the Tracking subpackage (FCCee tracking, needs GenFit, MarlinUtil, PandoraSDK, ONNX Runtime, Torch)",
    )

    depends_on("c", type="build")
    depends_on("cxx", type="build")

    depends_on("podio@1.2:", when="@0.5.0:")
    depends_on("k4geo", when="@0.8.0:")
    depends_on("dd4hep")
    depends_on("edm4hep")
    # EDM4hep 1.1.1 deletes the getTrackStates(Location) overload used by older releases.
    depends_on("edm4hep@:1.1.0", when="@:0.7.0")
    depends_on("edm4hep@1.1:", when="@0.8.0:")
    depends_on("gaudi")
    depends_on("k4fwcore")
    depends_on("k4fwcore@1.3:", when="@0.6.0:")
    depends_on("marlinutil", when="@:0.7.0")
    depends_on("marlinutil", when="+tracking")
    depends_on("gsl")
    depends_on("root")
    depends_on("genfit", when="@0.8.0: +tracking")
    depends_on("eigen", when="@0.8.0: +tracking")
    depends_on(
        "delphes", when="@0.6.0:"
    )  # To be updated with specifc version once new delphes tag with latest changes is released
    # This shouldn't be necessary but the debug builds are failing because lcio can't be found
    # It started happening after adding marlinutil to the dependencies
    depends_on("lcio", when="@:0.7.0")
    depends_on("lcio", when="+tracking")
    depends_on("pandorasdk", when="@0.4.0:0.7.0")
    depends_on("pandorasdk", when="@0.4.0: +tracking")
    depends_on("py-onnxruntime", when="@0.6.0:0.7.0")
    depends_on("py-onnxruntime", when="@0.6.0: +tracking")
    depends_on("py-onnxruntime@1.16:", when="@0.8.0: +tracking")
    depends_on("py-torch", when="@0.6.0:0.7.0")
    depends_on("py-torch", when="@0.6.0: +tracking")
    # TrackMerger needs the Gaudi version of DDKalTest for fitting
    depends_on("k4reco", when="@0.9.0: +tracking")

    def cmake_args(self):
        args = [
            self.define(
                "CMAKE_CXX_STANDARD", self.spec["root"].variants["cxxstd"].value
            ),
            self.define("BUILD_TESTING", self.run_tests),  # not used in the package
            self.define("CMAKE_INSTALL_LIBDIR", "lib"),
        ]
        if self.spec.satisfies("@0.8.0:"):
            args.append(self.define_from_variant("K4RECTRACKER_TRACKING", "tracking"))
        return args

    def setup_run_environment(self, env):
        env.prepend_path("PYTHONPATH", self.prefix.python)
        env.prepend_path("LD_LIBRARY_PATH", self.spec["k4rectracker"].prefix.lib)
