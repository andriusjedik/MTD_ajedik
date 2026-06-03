import numpy as np
import pandas as pd

from algoritmai.rqa import rqa_vienam_respondentui
from algoritmai.isgyvenamumas import palyginti_cv

_TRADICINIAI = ["vmu_vidurkis", "vmu_std", "met_vidurkis", "miegas_dalis", "nedeva_dalis"]
_RQA_POZ     = ["RR", "DET", "L", "ENTR", "LAM", "TT"]

EKSPERIMENTAI = [
    {"D": 2, "d": 12, "label": "E1 (D=2, d=12h)"},
    {"D": 3, "d": 24, "label": "E2 (D=3, d=24h)"},
    {"D": 4, "d": 24, "label": "E3 (D=4, d=24h)"},
]

_N_SUBSAMPLE = 2000
_RNG_SEED    = 42


def _skaiciuoti_rqa_poaimciui(df_suj: pd.DataFrame, df_resp: pd.DataFrame,
                               D: int, d: int) -> pd.DataFrame:
    def _vienas(grupe):
        sig = grupe["PAXAISMH"].dropna().to_numpy(dtype=float)
        return pd.Series(rqa_vienam_respondentui(sig, D=D, d=d))

    rqa = (
        df_suj.groupby("SEQN")
        .apply(_vienas, include_groups=False)
        .reset_index()
    )
    return df_resp.merge(rqa, on="SEQN", how="inner")


def paleisti(df_suj: pd.DataFrame, df_resp: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(_RNG_SEED)
    seqn_visi  = df_resp["SEQN"].values
    seqn_imtis = rng.choice(seqn_visi, size=min(_N_SUBSAMPLE, len(seqn_visi)),
                             replace=False)

    df_suj_s  = df_suj[df_suj["SEQN"].isin(seqn_imtis)]
    df_resp_s = df_resp[df_resp["SEQN"].isin(seqn_imtis)]

    visi_rezultatai = []
    for eks in EKSPERIMENTAI:
        D, d, label = eks["D"], eks["d"], eks["label"]
        print(f"  {label}...")
        df_su_rqa = _skaiciuoti_rqa_poaimciui(df_suj_s, df_resp_s, D=D, d=d)
        cv_rez = palyginti_cv(df_su_rqa, _TRADICINIAI, _RQA_POZ, n_splits=5)
        cv_rez.insert(0, "Eksperimentas", label)
        cv_rez["D"] = D
        cv_rez["d"] = d
        visi_rezultatai.append(cv_rez)

    return pd.concat(visi_rezultatai, ignore_index=True)
