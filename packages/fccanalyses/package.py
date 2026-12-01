from spack.package import *
from spack.pkg.k4.key4hep_stack import Key4hepPackage


class Fccanalyses(CMakePackage, Key4hepPackage):
    """RDF Analysers for the FCC."""

    homepage = "https://github.com/HEP-FCC/FCCAnalyses"
    git = "https://github.com/HEP-FCC/FCCAnalyses.git"
    url = "https://github.com/HEP-FCC/FCCAnalyses/archive/v0.1.1.tar.gz"

    maintainers("jmcarcell", "clementhelsens", "jsmiesko")

    version("master", branch="master")

    version(
        "0.14.0",
        sha256="5e1e3a6f6305c693b8d750c641c1c2a270c4ab3975fb1766d3bd7974f92eaa5a",
    )
    version(
        "0.13.1",
        sha256="e8065c595c9f3a747eeeae40ecee5658b52e1be7b1fc0e834e7529065fb95fc1",
    )
    version(
        "0.13.0",
        sha256="2de69893788e9b2f392db80f89dc1e9486e7642c468bc6f7da69ac13c6a309f7",
    )
    version(
        "0.12.0",
        sha256="7271d68f720feb5f64dd4c1b26f58334bfcc2398062028b832253921012dae03",
    )
    version(
        "0.11.0",
        sha256="f4dc3439a699f02c82ba92902403d3053f8e16c017e6ae6e1a10f4d65bc13643",
    )
    version(
        "0.10.0",
        sha256="a3cf897e1063a7e45fc3fb554c490af8fc2bafee338ae42aeaf455c851798e11",
    )
    version(
        "0.9.0",
        sha256="205332e02051039878c026abb7e1d9005fe9f89c1c9d27d575531f006a113570",
    )
    version(
        "0.8.0",
        sha256="603ce7f506b706390dd9376c0a7c088b57879de632aaa4152e63e631eecaf95e",
    )
    version(
        "0.7.0",
        sha256="3cc38d623fc5a17dfc41b3ef8a76b42bd2e9d74860a4adafb6e32f282d8a25fa",
    )

    patch(
        "https://github.com/HEP-FCC/FCCAnalyses/commit/f645584b81aacd0b0f8141b28bcbfa139aecad5c.patch?full_index=1",
        when="@0.8.0",
        sha256="0a324f913e515c0a12d3d799e4c924ad57eaad51cbeae2633417bb819d97d227",
    )

    patch(
        "https://patch-diff.githubusercontent.com/raw/HEP-FCC/FCCAnalyses/pull/373.patch?full_index=1",
        sha256="e77e5962d35d764cae5757f066eecc30fa9c60cb05ff087e684636e7c8e4724d",
        when="@:0.9.0 ^py-onnxruntime@1.17.1:",
    )

    variant("onnx", default=True, description="Build ONNX-dependent analyzers.")
    variant("acts", default=False, description="Build Acts-dependent analyzers.")
    variant("dd4hep", default=True, description="Build DD4hep-dependent analyzers.")
    variant("docs", default=False, description="Build documentation.")

    generator = "Ninja"

    depends_on(
        "fortran", type="build"
    )  # some library is adding their flags, -lgfortran
    depends_on("cxx", type="build")

    depends_on("ninja", type="build")
    depends_on("root +tmva+xrootd")
    depends_on("vdt")
    depends_on("fastjet")
    depends_on("python")
    depends_on("podio@1.7:", when="@0.12.0:")
    depends_on("podio@:1.6", when="@:0.11.0")
    depends_on("podio+datasource", when="@0.10.0:")
    depends_on("edm4hep")
    depends_on("acts", when="+acts")
    conflicts(
        "+acts", when="@:0.8.0", msg="Requires acts@:29, which is no longer available"
    )
    depends_on("eigen")
    depends_on("dd4hep", when="+dd4hep")
    depends_on("py-pyyaml", type=("build", "run"))
    depends_on("py-onnxruntime", when="+onnx")
    depends_on("delphes@3.5.1pre07:", when="@0.7.0:")
    depends_on("catch2@3:", type=("test"))
    depends_on("doxygen", type="build", when="+docs")

    def cmake_args(self):
        args = [
            f"-DCMAKE_CXX_STANDARD={self.spec['root'].variants['cxxstd'].value}",
            self.define_from_variant("WITH_ACTS", "acts"),
            self.define_from_variant("WITH_DD4HEP", "dd4hep"),
            self.define_from_variant("WITH_ONNX", "onnx"),
            self.define_from_variant("FCCANALYSES_DOCUMENTATION", "docs"),
            self.define("BUILD_TESTING", self.run_tests),
        ]

        return args

    # todo: update the cmake config to remove this
    def setup_build_environment(self, env):
        env.prepend_path("PYTHONPATH", self.prefix.python)  # todo: remove
        env.prepend_path("ROOT_INCLUDE_PATH", self.spec["vdt"].prefix.include)
        env.prepend_path("ROOT_INCLUDE_PATH", self.spec["edm4hep"].prefix.include)

        if "delphes" in self.spec:
            env.set("DELPHES_DIR", self.spec["delphes"].prefix)

    def setup_run_environment(self, env):
        env.prepend_path("ROOT_INCLUDE_PATH", self.prefix.include.FCCAnalyses)
        env.prepend_path("PYTHONPATH", self.prefix.python)
        env.prepend_path("PYTHONPATH", self.prefix.share + "/examples")
        # this should point to share/ by key4hep convention
        #  but we want to make it work with the tutorials
        env.set("FCCANALYSES", self.prefix.python)
        env.prepend_path("LD_LIBRARY_PATH", self.spec["fccanalyses"].prefix.lib)
        env.set("FCCDICTSDIR", "/cvmfs/fcc.cern.ch/FCCDicts")

        env.prepend_path("ROOT_LIBRARY_PATH", self.spec["fastjet"].libs.directories[0])

    # tests need installation, so skip here ...
    def check(self):
        pass

    # ... and add custom check step that runs after installation instead
    @run_after("install")
    def install_check(self):
        with working_dir(self.build_directory):
            if self.run_tests:
                ninja("test")
