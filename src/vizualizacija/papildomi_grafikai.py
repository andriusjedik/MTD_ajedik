import pathlib
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from lifelines import KaplanMeierFitter
from lifelines.statistics import logrank_test

matplotlib.rcParams.update({
    "font.family": "serif",
    "font.size":   11,
    "axes.titlesize": 12,
    "figure.dpi":  150,
})

_FIGURES = pathlib.Path(__file__).parent.parent.parent / "figures"
_FIGURES.mkdir(exist_ok=True)

_REZULTATAI = pathlib.Path(__file__).parent.parent.parent / "rezultatai"


def _issaugoti(fig, pavadinimas):
    kelias = _FIGURES / f"{pavadinimas}.pdf"
    fig.savefig(kelias, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved: {kelias.name}")


def signalas_vizualizacija(df_suj: pd.DataFrame, seqn: int = None):
    if seqn is None:
        ilgiai = df_suj.groupby("SEQN").size()
        seqn = int(ilgiai[ilgiai >= 160].index[10])

    sig = df_suj[df_suj["SEQN"] == seqn][["PAXDAYH", "PAXTMH", "PAXAISMH"]].copy()
    sig = sig.sort_values(["PAXDAYH", "PAXTMH"]).reset_index(drop=True)
    valandos = np.arange(len(sig))

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.fill_between(valandos, sig["PAXAISMH"], alpha=0.7, color="#4878CF")
    ax.set_ylabel("activity intensity (PAXAISMH)")
    ax.set_xlabel("day")

    dienu_pradzia = sig.groupby("PAXDAYH").first().reset_index()
    xticks, xlabels = [], []
    for _, e in dienu_pradzia.iterrows():
        idx = sig[(sig["PAXDAYH"] == e["PAXDAYH"]) &
                  (sig["PAXTMH"] == e["PAXTMH"])].index
        if len(idx):
            ax.axvline(idx[0], color="gray", linestyle="--", linewidth=0.6, alpha=0.5)
            xticks.append(idx[0])
            xlabels.append(f"{int(e['PAXDAYH'])} d.")
    ax.set_xticks(xticks)
    ax.set_xticklabels(xlabels)

    fig.tight_layout()
    _issaugoti(fig, "signalas_vizualizacija")


def rqa_pasiskirstymas(df_resp: pd.DataFrame, rqa_df: pd.DataFrame):
    df = df_resp.merge(rqa_df, on="SEQN", how="inner")

    rodikliai = ["RR", "DET", "L", "ENTR", "LAM", "TT"]
    pavadinimai = {
        "RR":   "Rekurentine norma (RR) [0-1]",
        "DET":  "Determinizmas (DET) [0-1]",
        "L":    "Vid. istrizaines ilgis (L) [zingsniai]",
        "ENTR": "Entropija (ENTR) [bitai]",
        "LAM":  "Laminarumas (LAM) [0-1]",
        "TT":   "Vid. vertikalios ilgis (TT) [zingsniai]",
    }

    fig, axes = plt.subplots(2, 3, figsize=(13, 8))
    axes = axes.flatten()
    spalvu_sarasas = ["#4878CF", "#D65F5F"]

    for ax, rod in zip(axes, rodikliai):
        gyvas = df[df["MORTSTAT"] == 0.0][rod].dropna().values
        mires = df[df["MORTSTAT"] == 1.0][rod].dropna().values

        # clip at 99th percentile to avoid outliers stretching the violin
        visi = np.concatenate([gyvas, mires])
        ymax = np.percentile(visi, 99)
        ymin = np.percentile(visi, 1)
        gyvas_clip = gyvas[gyvas <= ymax]
        mires_clip = mires[mires <= ymax]

        parts = ax.violinplot(
            [gyvas_clip, mires_clip],
            positions=[1, 2],
            showmedians=True,
            showextrema=False,
            widths=0.65,
        )
        for body, spalva in zip(parts["bodies"], spalvu_sarasas):
            body.set_facecolor(spalva)
            body.set_alpha(0.55)
            body.set_edgecolor("none")
        parts["cmedians"].set_color("black")
        parts["cmedians"].set_linewidth(2)

        ax.set_xticks([1, 2])
        ax.set_xticklabels(["Gyvi", "Mire"])
        ax.set_xlim(0.3, 2.7)
        ax.set_ylim(ymin, ymax)
        ax.set_ylabel(pavadinimai[rod])
        ax.set_title(rod, fontsize=11, fontweight="bold")
    fig.tight_layout()
    _issaugoti(fig, "rqa_pasiskirstymas")


def km_pagal_rqa(df_resp: pd.DataFrame, rqa_df: pd.DataFrame):
    df = df_resp.merge(rqa_df, on="SEQN", how="inner")

    rodikliai = [
        ("RR",   "Rekurentine norma (RR)"),
        ("DET",  "Determinizmas (DET)"),
        ("L",    "Vid. istrizaines ilgis (L)"),
        ("ENTR", "Entropija (ENTR)"),
        ("LAM",  "Laminarumas (LAM)"),
        ("TT",   "Vid. vertikalios ilgis (TT)"),
    ]

    fig, axes = plt.subplots(3, 2, figsize=(11, 13))
    axes = axes.flatten()
    spalvos = ["#D65F5F", "#F5A623", "#4878CF"]

    for ax, (kol, pavadinimas) in zip(axes, rodikliai):
        q25 = df[kol].quantile(0.25)
        q75 = df[kol].quantile(0.75)
        med = df[kol].quantile(0.50)

        if q25 == q75:
            # all interquartile values identical — show only two groups
            grupes = {
                f"Zemas (<={med:.3f})": df[kol] <= med,
                f"Auktas (>{med:.3f})":  df[kol] > med,
            }
            _spalvos = [spalvos[0], spalvos[2]]
        else:
            grupes = {
                f"Zemas (<={q25:.2f})":  df[kol] <= q25,
                "Vidutinis":              (df[kol] > q25) & (df[kol] <= q75),
                f"Auktas (>{q75:.2f})":  df[kol] > q75,
            }
            _spalvos = spalvos

        for (etikete, maska), spalva in zip(grupes.items(), _spalvos):
            poaibis = df[maska]
            kmf = KaplanMeierFitter()
            kmf.fit(poaibis["PERMTH_INT"], poaibis["MORTSTAT"],
                    label=f"{etikete} (n={maska.sum():,})")
            kmf.plot_survival_function(ax=ax, ci_show=False, color=spalva)
            # annotate final survival value at end of curve
            final_t = kmf.survival_function_.index[-1]
            final_s = float(kmf.survival_function_.iloc[-1, 0])
            ax.annotate(f"{final_s:.2f}",
                        xy=(final_t, final_s),
                        xytext=(4, 0), textcoords="offset points",
                        fontsize=7.5, va="center", color=spalva, fontweight="bold")

        z = df[df[kol] <= q25]
        a = df[df[kol] > q75]
        lr = logrank_test(z["PERMTH_INT"], a["PERMTH_INT"],
                          z["MORTSTAT"], a["MORTSTAT"])
        p_txt = f"{lr.p_value:.2e}" if lr.p_value < 0.001 else f"{lr.p_value:.4f}"
        ax.text(0.97, 0.97, f"Log-rank $p$ = {p_txt}",
                transform=ax.transAxes, ha="right", va="top", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
        ax.set_title(pavadinimas, fontsize=10, fontweight="bold")
        ax.set_xlabel("follow-up time (months)")
        ax.set_ylabel("survival probability")
        ax.legend(fontsize=7.5, loc="lower left")
    fig.tight_layout()
    _issaugoti(fig, "km_pagal_rqa")


def koreliacijos_matrica(df_resp: pd.DataFrame, rqa_df: pd.DataFrame):
    df = df_resp.merge(rqa_df, on="SEQN", how="inner")
    kol = ["vmu_vidurkis", "vmu_std", "met_vidurkis",
           "miegas_dalis", "nedeva_dalis",
           "RR", "DET", "L", "ENTR", "LAM", "TT"]
    etiketės = ["Aksel. vidurkis", "Aksel. std", "MET vidurkis",
                "Miegas", "Nedevejimas",
                "RR", "DET", "L", "ENTR", "LAM", "TT"]

    corr = df[kol].corr()
    n_trad, n_rqa = 5, 6

    fig, ax = plt.subplots(figsize=(13, 12))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    plt.colorbar(im, ax=ax, fraction=0.04, pad=0.03)

    ax.set_xticks(range(len(kol)))
    ax.set_yticks(range(len(kol)))
    ax.set_xticklabels(etiketės, rotation=45, ha="right", fontsize=11)
    ax.set_yticklabels(etiketės, fontsize=11)

    for i in range(len(kol)):
        for j in range(len(kol)):
            v = corr.values[i, j]
            txt_spalva = "white" if abs(v) > 0.5 else "black"
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    fontsize=9, color=txt_spalva)

    # black borders for cross-group correlations with |r| > 0.3
    for i in range(n_trad, n_trad + n_rqa):
        for j in range(n_trad):
            if abs(corr.values[i, j]) > 0.3:
                for (ci, cj) in [(i, j), (j, i)]:
                    ax.add_patch(mpatches.Rectangle(
                        (cj - 0.5, ci - 0.5), 1.0, 1.0,
                        linewidth=2.5, edgecolor="black", facecolor="none"
                    ))

    ax.axhline(n_trad - 0.5, color="black", linewidth=2.5)
    ax.axvline(n_trad - 0.5, color="black", linewidth=2.5)
    fig.tight_layout()
    _issaugoti(fig, "koreliacijos_matrica")


def eksperimentu_palyginimas(eks_df: pd.DataFrame):
    modeliai = eks_df["Modelis"].unique()
    eksper   = eks_df["Eksperimentas"].unique()
    x        = np.arange(len(eksper))
    plotis   = 0.25
    spalvos  = ["#4878CF", "#6ACC65", "#D65F5F"]

    fig, ax = plt.subplots(figsize=(9, 5))

    for i, (modelis, spalva) in enumerate(zip(modeliai, spalvos)):
        subset  = eks_df[eks_df["Modelis"] == modelis]
        vals    = subset["C_vid"].values
        errs    = subset["C_std"].values
        offsets = x + (i - 1) * plotis
        ax.bar(offsets, vals, plotis, label=modelis,
               color=spalva, alpha=0.85, edgecolor="black", linewidth=0.6)
        ax.errorbar(offsets, vals, yerr=errs, fmt="none",
                    color="black", capsize=4, linewidth=1.2)

    ax.set_xticks(x)
    ax.set_xticklabels(eksper, fontsize=10)
    ax.set_ylabel("C-statistic (5-fold CV)")
    ax.set_ylim(0.5, 0.85)
    ax.axhline(0.5, color="gray", linestyle="--", linewidth=0.8)
    ax.legend(fontsize=9)
    fig.tight_layout()
    _issaugoti(fig, "eksperimentu_palyginimas")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

    from duomenys.pakrovimas  import pakrauti_visus
    from duomenys.apdorojimas import sujungti, apdoroti

    print("loading data...")
    paxhr, mirtys = pakrauti_visus()
    df_suj  = sujungti(paxhr, mirtys)
    df_resp = apdoroti(df_suj)
    rqa_df  = pd.read_csv(_REZULTATAI / "rqa_rodikliai.csv")

    print("1. signal visualization...")
    signalas_vizualizacija(df_suj)

    print("2. rqa distributions...")
    rqa_pasiskirstymas(df_resp, rqa_df)

    print("3. km curves...")
    km_pagal_rqa(df_resp, rqa_df)

    print("4. correlation matrix...")
    koreliacijos_matrica(df_resp, rqa_df)

    print("done.")
