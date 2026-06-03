import pathlib
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter

matplotlib.rcParams.update({
    "font.family": "serif",
    "font.size":   11,
    "axes.titlesize": 12,
    "figure.dpi":  150,
})

_FIGURES = pathlib.Path(__file__).parent.parent.parent / "figures"
_FIGURES.mkdir(exist_ok=True)


def issaugoti(fig: plt.Figure, pavadinimas: str) -> pathlib.Path:
    kelias = _FIGURES / f"{pavadinimas}.pdf"
    fig.savefig(kelias, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved: {kelias.name}")
    return kelias


def rodyti_rekurentine_diagrama(
    REC: np.ndarray,
    issaugoti_kaip: str | None = None,
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(REC, cmap="binary", origin="lower", interpolation="nearest")
    ax.set_xlabel("time step $i$")
    ax.set_ylabel("time step $j$")
    fig.tight_layout()
    if issaugoti_kaip:
        issaugoti(fig, issaugoti_kaip)
    return fig


def rodyti_isgyvenamuma(
    df: pd.DataFrame,
    grupavimo_kol: str,
    riba: float | None = None,
    issaugoti_kaip: str | None = None,
) -> plt.Figure:
    if riba is None:
        riba = df[grupavimo_kol].median()

    fig, ax = plt.subplots(figsize=(7, 5))
    for etikete, maska in [
        (f"< {riba:.2f}", df[grupavimo_kol] < riba),
        (f">= {riba:.2f}", df[grupavimo_kol] >= riba),
    ]:
        kmf = KaplanMeierFitter()
        kmf.fit(df.loc[maska, "PERMTH_INT"],
                event_observed=df.loc[maska, "MORTSTAT"],
                label=f"{grupavimo_kol} {etikete}")
        kmf.plot_survival_function(ax=ax)

    ax.set_xlabel("follow-up time (months)")
    ax.set_ylabel("survival probability")
    ax.legend()
    fig.tight_layout()
    if issaugoti_kaip:
        issaugoti(fig, issaugoti_kaip)
    return fig


def rodyti_modeliu_palyginima(
    rezultatai: pd.DataFrame,
    issaugoti_kaip: str | None = None,
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(6, 4))
    spalvos = ["#4878CF", "#6ACC65", "#D65F5F"]
    bars = ax.barh(rezultatai["Modelis"], rezultatai["C-statistika"],
                   color=spalvos[:len(rezultatai)], edgecolor="black", linewidth=0.7)
    ax.bar_label(bars, fmt="%.3f", padding=3)
    ax.set_xlim(0.5, 1.0)
    ax.axvline(0.5, color="gray", linestyle="--", linewidth=0.8)
    ax.set_xlabel("C-statistic (Harrell)")
    fig.tight_layout()
    if issaugoti_kaip:
        issaugoti(fig, issaugoti_kaip)
    return fig
