import numpy as np
import pandas as pd

# PAXAISMH - activity intensity sum per hour (main accelerometry signal)
# PAXMTSH  - MET-minutes per hour
# PAXSWMH  - sleep minutes per hour
# PAXNWMH  - non-wear minutes per hour
_AKTYVUMO_KOL = "PAXAISMH"
_MET_KOL      = "PAXMTSH"
_MIEGAS_KOL   = "PAXSWMH"
_NEDEVA_KOL   = "PAXNWMH"

# ~2167 PAXAISMH/hr corresponds to moderate-to-vigorous physical activity
_MVPA_RIBA = 2167.0


def sujungti(paxhr: pd.DataFrame, mirtys: pd.DataFrame) -> pd.DataFrame:
    mirtys_filtr = mirtys[mirtys["MORTSTAT"].notna()].copy()
    mirtys_filtr["SEQN"] = mirtys_filtr["SEQN"].astype(int)
    paxhr = paxhr.copy()
    paxhr["SEQN"] = paxhr["SEQN"].astype(int)

    return paxhr.merge(
        mirtys_filtr[["SEQN","MORTSTAT","PERMTH_INT","PERMTH_EXM",
                       "DIABETES","HYPERTEN","UCOD_LEADING"]],
        on="SEQN", how="inner"
    )


def _pozymiai_vienam(grupo: pd.DataFrame) -> pd.Series:
    vmu = grupo[_AKTYVUMO_KOL].dropna()
    met = grupo[_MET_KOL].dropna()

    return pd.Series({
        "vmu_vidurkis":  vmu.mean(),
        "vmu_mediana":   vmu.median(),
        "vmu_std":       vmu.std(),
        "mvpa_dalis":    (vmu >= _MVPA_RIBA).mean(),
        "met_vidurkis":  met.mean(),
        "miegas_dalis":  grupo[_MIEGAS_KOL].mean(),
        "nedeva_dalis":  grupo[_NEDEVA_KOL].mean(),
        "valandos_viso": len(grupo),
    })


def apdoroti(df_sujungtas: pd.DataFrame) -> pd.DataFrame:
    pozymiai = (
        df_sujungtas
        .groupby("SEQN")
        .apply(_pozymiai_vienam, include_groups=False)
        .reset_index()
    )

    meta_kol = ["SEQN","MORTSTAT","PERMTH_INT","PERMTH_EXM",
                "DIABETES","HYPERTEN","UCOD_LEADING","CIKLAS"]
    meta = df_sujungtas[meta_kol].drop_duplicates("SEQN")

    df = pozymiai.merge(meta, on="SEQN", how="left")

    # drop respondents with less than 3 days of data
    df = df[df["valandos_viso"] >= 72].copy()

    return df


if __name__ == "__main__":
    from pakrovimas import pakrauti_visus
    paxhr, mirtys = pakrauti_visus()
    suj = sujungti(paxhr, mirtys)
    df  = apdoroti(suj)
    print(f"respondents: {len(df):,}, deceased: {int(df['MORTSTAT'].sum())}")
