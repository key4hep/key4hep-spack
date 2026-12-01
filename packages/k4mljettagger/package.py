from spack.package import *
from spack.pkg.k4.key4hep_stack import Key4hepPackage


class K4mljettagger(CMakePackage, Key4hepPackage):
    """Implementation of Jet-Flavor Tagging on CLD full simulation with the ParticleTransformer"""

    homepage = "https://github.com/key4hep/k4MLJetTagger"
    git = "https://github.com/key4hep/k4MLJetTagger.git"
    url = "https://github.com/key4hep/k4MLJetTagger/archive/v0.1.0.tar.gz"

    maintainers("jmcarcell")

    version("main", branch="main")
    version(
        "0.1.4",
        sha256="480885b3c74e6901adc3d83bf6500000377dc3613b4c7aa824a1fbf7c74afc21",
    )
    version(
        "0.1.3",
        sha256="9295b184555a3d80aa6f1d2be7f7ede06e7d0c21384e1c831ee7b96e3b8f9ce9",
        url="https://github.com/key4hep/k4MLJetTagger/archive/refs/tags/v00.01.03.tar.gz",
    )
    version(
        "0.1.2",
        sha256="17e001f5af85c3f7c167c0bbdd0a97648764007ef43ef934aa7277273fd4d4c7",
    )
    version(
        "0.1.1",
        sha256="fc707d023a3160a06a739f2e21b6158fe02f63da9a6f4fe9edc9098c993c9cf4",
    )
    version(
        "0.1.0",
        sha256="175bcc75bf6378880aa8fc85a1a1e3f75b400633c9ec88e0583431e085451463",
    )

    generator = "Ninja"

    depends_on("c", type="build")
    depends_on("cxx", type="build")

    depends_on("ninja", type="build")

    depends_on("dd4hep")
    depends_on("edm4hep")
    depends_on("gaudi")
    depends_on("k4fwcore")
    depends_on("py-onnxruntime")

    def cmake_args(self):
        args = [
            f"-DCMAKE_CXX_STANDARD={self.spec['root'].variants['cxxstd'].value}",
            self.define("BUILD_TESTING", self.run_tests),
            self.define("CMAKE_INSTALL_LIBDIR", "lib"),
        ]

        return args

    def setup_run_environment(self, env):
        env.prepend_path("PYTHONPATH", self.prefix.python)
        env.prepend_path("LD_LIBRARY_PATH", self.prefix.lib)
