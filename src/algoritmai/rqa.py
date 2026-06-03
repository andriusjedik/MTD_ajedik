import numpy as np
import pandas as pd


def _busenos(signalas: np.ndarray, D: int, d: int) -> np.ndarray:
    N = len(signalas) - (D - 1) * d
    return np.array([signalas[i : i + D * d : d] for i in range(N)])


def _atstumai(busenos: np.ndarray, metrika: str) -> np.ndarray:
    diff = busenos[:, None, :] - busenos[None, :, :]
    if metrika == "L2":
        return np.sqrt((diff ** 2).sum(axis=-1))
    if metrika == "L1":
        return np.abs(diff).sum(axis=-1)
    if metrika == "L8":
        return np.abs(diff).max(axis=-1)
    raise ValueError(f"unknown metric: {metrika}")


def _rasti_r(dist: np.ndarray, proc: float) -> float:
    # finds threshold r so that ~proc of points are recurrent
    vals = dist.flatten()
    vals.sort()
    idx = int(len(vals) * proc / 100.0)
    return vals[min(idx, len(vals) - 1)]


def rekurentine_diagrama(
    signalas: np.ndarray,
    D: int = 3,
    d: int = 24,
    metrika: str = "L2",
    proc: float = 5.0,
) -> dict:
    Y    = _busenos(signalas, D, d)
    dist = _atstumai(Y, metrika)
    r    = _rasti_r(dist, proc)
    REC  = (dist <= r).astype(np.uint8)
    return {
        "REC":        REC,
        "r":          r,
        "dist":       dist,
        "proc_tikras": 100.0 * REC.sum() / REC.size,
    }


def _istrizaines_linijos(REC: np.ndarray, min_ilgis: int = 2) -> np.ndarray:
    n = len(REC)
    ilgiai = []
    for k in range(-(n - 1), n):
        if k == 0:
            continue
        diag = np.diag(REC, k)
        run = 0
        for v in diag:
            if v:
                run += 1
            else:
                if run >= min_ilgis:
                    ilgiai.append(run)
                run = 0
        if run >= min_ilgis:
            ilgiai.append(run)
    return np.array(ilgiai, dtype=int)


def _vertikalios_linijos(REC: np.ndarray, min_ilgis: int = 2) -> np.ndarray:
    ilgiai = []
    for col in REC.T:
        run = 0
        for v in col:
            if v:
                run += 1
            else:
                if run >= min_ilgis:
                    ilgiai.append(run)
                run = 0
        if run >= min_ilgis:
            ilgiai.append(run)
    return np.array(ilgiai, dtype=int)


def rqa_rodikliai(rez: dict) -> dict:
    REC = rez["REC"]
    N   = REC.size
    RR  = REC.sum() / N

    diag_il = _istrizaines_linijos(REC)
    vert_il = _vertikalios_linijos(REC)

    if len(diag_il) > 0:
        DET  = diag_il.sum() / max(REC.sum(), 1)
        L    = diag_il.mean()
        # shannon entropy of diagonal line length distribution
        _, counts = np.unique(diag_il, return_counts=True)
        p    = counts / counts.sum()
        ENTR = -np.sum(p * np.log(p + 1e-12))
    else:
        DET, L, ENTR = 0.0, 0.0, 0.0

    if len(vert_il) > 0:
        LAM = vert_il.sum() / max(REC.sum(), 1)
        TT  = vert_il.mean()
    else:
        LAM, TT = 0.0, 0.0

    return {"RR": RR, "DET": DET, "L": L, "ENTR": ENTR, "LAM": LAM, "TT": TT}


def rqa_vienam_respondentui(
    signalas: np.ndarray,
    D: int = 3,
    d: int = 24,
    metrika: str = "L2",
    proc: float = 5.0,
) -> dict:
    if len(signalas) < (D - 1) * d + 2:
        return {"RR": np.nan, "DET": np.nan, "L": np.nan,
                "ENTR": np.nan, "LAM": np.nan, "TT": np.nan}
    rez = rekurentine_diagrama(signalas, D=D, d=d, metrika=metrika, proc=proc)
    return rqa_rodikliai(rez)


if __name__ == "__main__":
    # quick sanity check
    np.random.seed(42)
    sig = np.sin(np.linspace(0, 8 * np.pi, 200)) + 0.1 * np.random.randn(200)
    rez = rekurentine_diagrama(sig, D=3, d=1, proc=10.0)
    rod = rqa_rodikliai(rez)
    for k, v in rod.items():
        print(f"  {k}: {v:.4f}")
