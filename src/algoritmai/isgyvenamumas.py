import numpy as np
import pandas as pd
from lifelines import CoxPHFitter
from lifelines.utils import concordance_index
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import KFold

_TRUKME_KOL = "PERMTH_INT"
_IVYKIS_KOL = "MORTSTAT"


def _paruosti(df: pd.DataFrame, pozymiai: list[str]) -> pd.DataFrame:
    reik = [_TRUKME_KOL, _IVYKIS_KOL] + pozymiai
    df_s = df[reik].dropna().copy()
    scaler = StandardScaler()
    df_s[pozymiai] = scaler.fit_transform(df_s[pozymiai])
    return df_s


def cox_modelis(
    df: pd.DataFrame,
    pozymiai: list[str],
    penalizacija: float = 0.1,
) -> CoxPHFitter:
    df_s = _paruosti(df, pozymiai)
    modelis = CoxPHFitter(penalizer=penalizacija)
    modelis.fit(df_s, duration_col=_TRUKME_KOL,
                event_col=_IVYKIS_KOL, show_progress=False)
    return modelis


def palyginti_modelius(
    df: pd.DataFrame,
    tradiciniai: list[str],
    rqa_poz: list[str],
) -> pd.DataFrame:
    eilutes = []
    for pavadinimas, poz in [
        ("Tradicinis",  tradiciniai),
        ("RQA",         rqa_poz),
        ("Kombinuotas", tradiciniai + rqa_poz),
    ]:
        modelis = cox_modelis(df, poz)
        n       = _paruosti(df, poz).shape[0]
        eilutes.append({
            "Modelis":      pavadinimas,
            "Pozymiai":     ", ".join(poz),
            "n":            n,
            "C-statistika": round(modelis.concordance_index_, 4),
        })
    return pd.DataFrame(eilutes)


def palyginti_cv(
    df: pd.DataFrame,
    tradiciniai: list[str],
    rqa_poz: list[str],
    n_splits: int = 5,
) -> pd.DataFrame:
    eilutes = []
    for pavadinimas, poz in [
        ("Tradicinis",  tradiciniai),
        ("RQA",         rqa_poz),
        ("Kombinuotas", tradiciniai + rqa_poz),
    ]:
        reik = [_TRUKME_KOL, _IVYKIS_KOL] + poz
        df_s = df[reik].dropna().reset_index(drop=True)

        kf = KFold(n_splits=n_splits, shuffle=True, random_state=42)
        c_reiksmes = []

        for train_idx, test_idx in kf.split(df_s):
            train = df_s.iloc[train_idx].copy()
            test  = df_s.iloc[test_idx].copy()

            scaler = StandardScaler()
            train[poz] = scaler.fit_transform(train[poz])
            test[poz]  = scaler.transform(test[poz])

            try:
                cox = CoxPHFitter(penalizer=0.1)
                cox.fit(train, duration_col=_TRUKME_KOL,
                        event_col=_IVYKIS_KOL, show_progress=False)
                ph = cox.predict_partial_hazard(test[poz])
                c  = concordance_index(test[_TRUKME_KOL], -ph, test[_IVYKIS_KOL])
                c_reiksmes.append(c)
            except Exception:
                pass

        eilutes.append({
            "Modelis": pavadinimas,
            "C_vid":   round(float(np.mean(c_reiksmes)), 4),
            "C_std":   round(float(np.std(c_reiksmes)), 4),
            "n_folds": len(c_reiksmes),
        })
    return pd.DataFrame(eilutes)


if __name__ == "__main__":
    # quick sanity check with synthetic data
    np.random.seed(0)
    n = 500
    df_test = pd.DataFrame({
        "PERMTH_INT":   np.random.exponential(60, n),
        "MORTSTAT":     np.random.binomial(1, 0.12, n),
        "vmu_vidurkis": np.random.randn(n),
        "mvpa_dalis":   np.random.rand(n),
        "RR":           np.random.rand(n),
        "DET":          np.random.rand(n),
    })
    rez = palyginti_modelius(df_test,
                             tradiciniai=["vmu_vidurkis", "mvpa_dalis"],
                             rqa_poz=["RR", "DET"])
    print(rez.to_string(index=False))
