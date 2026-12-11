"""Control sintético genérico (Abadie, Diamond y Hainmueller, 2010) con placebos en el espacio."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize


def weights(y1, Y0):
    J = Y0.shape[1]
    r = minimize(lambda w: np.sum((y1 - Y0 @ w) ** 2), np.full(J, 1 / J), bounds=[(0, 1)] * J,
                 constraints=({"type": "eq", "fun": lambda w: w.sum() - 1},), method="SLSQP")
    return r.x


def fit(y, treated, donors, pre, post_start):
    """y: DataFrame (tiempo x unidades), normalizado. pre: (inicio, fin). Devuelve brecha, sintético, pesos, RMSPE pre y post."""
    d = [c for c in donors if c != treated and y[c].notna().all()]
    pre_idx = y.loc[pre[0]:pre[1]].index
    w = weights(y.loc[pre_idx, treated].values, y.loc[pre_idx, d].values)
    synth = y[d] @ w
    gap = y[treated] - synth
    rm_pre = np.sqrt(np.mean(gap.loc[pre_idx] ** 2))
    rm_post = np.sqrt(np.mean(gap.loc[post_start:] ** 2))
    return gap, synth, pd.Series(w, index=d), rm_pre, rm_post


def placebo(y, treated, donors, pre, post_start):
    gap, synth, w, rp, ro = fit(y, treated, donors, pre, post_start)
    ratios = {treated: ro / rp}
    for c in donors:
        _, _, _, a, b = fit(y, c, [k for k in donors if k != c], pre, post_start)
        ratios[c] = b / a
    rank = sorted(ratios.values(), reverse=True).index(ratios[treated]) + 1
    return {"gap": gap, "synth": synth, "w": w, "rmspe_pre": rp, "ratio": ro / rp,
            "rank": rank, "n": len(ratios), "p": rank / len(ratios)}
