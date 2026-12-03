# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.packages.madgraph5amc.package import (
    Madgraph5amc as BuiltinMadgraph5amc,
)

from spack.package import *


class Madgraph5amc(BuiltinMadgraph5amc):
    """Thin overlay over the builtin madgraph5amc package that adds a 'models'
    variant to install MadGraph models at install time.
    From https://github.com/spack/spack-packages/pull/110 (closed upstream)."""

    variant(
        "models",
        values=(
            "None",
            "2HDM",
            "4Gen",
            "DY_SM",
            "EWdim6",
            "IDM_NLO_EW_CM_UFO",
            "RS",
            "SMScalars",
            "TopEffTh",
            "heft",
            "heft_v4",
            "loop_qcd_qed_sm",
            "loop_qcd_qed_sm_4FS",
            "loop_qcd_qed_sm_Gmu",
            "loop_qcd_qed_sm_Gmu_4FS",
            "loop_qcd_qed_sm_Gmu_4FS_ew",
            "loop_qcd_qed_sm_a0",
            "loop_qcd_qed_sm_forSUSY",
            "mssm_v4",
            "nmssm",
            "sextet_diquarks",
            "sm_v4",
            "top-philic_NLO_EW_CM_UFO",
            "triplet_diquarks",
            "usrmod_v4",
            "uutt_sch_4fermion",
            "uutt_tch_scalar",
        ),
        default=("None",),
        multi=True,
        description="Models that will be installed by Madgraph. These models can be used "
        "without them being installed first, then madgraph will download them "
        "when importing them. These models are taken from "
        "http://madgraph.phys.ucl.ac.be/Downloads/models",
    )

    @run_after("install")
    def install_models(self):
        models = [m for m in self.spec.variants["models"].value if m != "None"]
        if not models:
            return
        with working_dir(self.stage.source_path):
            with open("install-models", "w") as f:
                f.write("\n".join(f"import model {model}" for model in models))
            mg5 = Executable(join_path(self.prefix, "bin", "mg5_aMC"))
            mg5("install-models")
