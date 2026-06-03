import numpy as np
import pandas as pd

from algoritmai.rqa import rqa_vienam_respondentui
from algoritmai.isgyvenamumas import palyginti_modelius

_TRADICINIAI = ["vmu_vidurkis", "vmu_std", "met_vidurkis", "miegas_dalis", "nedeva_dalis"]
_RQA_POZ     = ["RR", "DET", "L", "ENTR", "LAM", "TT"]

_RQA_D    = 3
_RQA_d    = 24
_RQA_MET  = "L2"
_RQA_PROC = 5.0


def skaiciuoti_rqa_visiems(
    df_sujungtas: pd.DataFrame,
    signalas_kol: str = "PAXAISMH",
) -> pd.DataFrame:
    def _vienas(grupe):
        sig = grupe[signalas_kol].dropna().to_numpy(dtype=float)
        return pd.Series(rqa_vienam_respondentui(
            sig, D=_RQA_D, d=_RQA_d, metrika=_RQA_MET, proc=_RQA_PROC
        ))

    return (
        df_sujungtas
        .groupby("SEQN")
        .apply(_vienas, include_groups=False)
        .reset_index()
    )


def pilnas_palyginimas(
    df_respondentai: pd.DataFrame,
    rqa_df: pd.DataFrame,
) -> pd.DataFrame:
    df = df_respondentai.merge(rqa_df, on="SEQN", how="inner")
    return palyginti_modelius(df, _TRADICINIAI, _RQA_POZ)
