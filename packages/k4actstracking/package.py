from spack.package import *
from spack.pkg.k4.key4hep_stack import Key4hepPackage


class K4actstracking(CMakePackage, Key4hepPackage):
    """Acts tracking components for the key4hep project"""

    homepage = "https://github.com/key4hep/k4ActsTracking"
    # todo
    url = "https://github.com/key4hep/k4ActsTracking/archive/refs/tags/v00-01.tar.gz"
    git = "https://github.com/key4hep/k4ActsTracking.git"

    maintainers("jmcarcell")

    version("main", branch="main")

    version(
        "00-08",
        sha256="21a3b5e195190d91538587b9561c7e56864c1e11c489f00bff8bbec1534fc0ec",
    )
    version(
        "00-07",
        sha256="c6fac94be6f9ed890c717f09b8a3de85ad49f4699e95650cd3dfeaf50f37c84e",
    )
    version(
        "00-06",
        sha256="e1d77a4c3385019e11c4778b458d0315135576e36461ee00e31bacf246ce04a7",
    )
    version(
        "00-05",
        sha256="0d4f66c1994df51c5c552734e1fdb099cab9103d84a129e3b1940a4f1c28f370",
    )
    version(
        "00-04",
        sha256="2e048b488b1f5b2ba8b64de42987c8f8972859beda689a8fc249604b85a4f29a",
    )
    version(
        "00-03",
        sha256="3beaf4b8196fb952ba4708afb14f71690b849e4aeacef3e5a2497843ec91d98f",
    )
    version(
        "00-02",
        sha256="789d4a8cd5ac6fa9150d4f010c80e491d71c794163eeb194bcfd20f5c37568b1",
    )
    version(
        "00-01",
        sha256="05901153900064673417b559d4a4a5d9ebc6e783367130a5b20abe1c83bc39eb",
    )

    depends_on("cxx", type="build")

    variant(
        "gnn",
        default=False,
        description="Build the GNN track finding pipeline",
    )
    variant(
        "cuda",
        default=False,
        description="Enable CUDA support for the GNN track finding pipeline",
        when="+gnn",
    )

    depends_on("acts+dd4hep+edm4hep+examples+geant4+hepmc3+python+json")
    # The EDM4hep track conversion API was extended in Acts 48.0.0.
    depends_on("acts@48.0:", when="@00-06:")
    # GNN track finding needs the OnnxEdgeClassifier feature ordering fix.
    depends_on("acts@48.1:", when="@00-06: +gnn")
    depends_on("acts@48.1:", when="@00-07:")

    with when("+gnn"):
        depends_on("acts+gnn+onnx+torch")
        depends_on("py-torch")
        depends_on("py-onnxruntime")
    with when("+cuda"):
        depends_on("acts+cuda")
        depends_on("py-torch+cuda")
        depends_on("py-onnxruntime+cuda")

    depends_on("gaudi")
    depends_on("root")
    depends_on("edm4hep")
    depends_on("edm4hep@1.2:", when="@00-07:")
    depends_on("k4fwcore")
    depends_on("opendatadetector", type="test", when="@:00-03")

    def cmake_args(self):
        return [
            self.define_from_variant("K4ACTSTRACKING_BUILD_GNN", "gnn"),
        ]

    def setup_run_environment(self, env):
        env.prepend_path("PYTHONPATH", self.prefix.python)
        env.prepend_path("GAUDI_PLUGIN_PATH", self.spec["k4actstracking"].prefix.lib)
