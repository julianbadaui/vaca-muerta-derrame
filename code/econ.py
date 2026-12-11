"""Herramientas econométricas mínimas (numpy): MCO con efectos fijos, errores agrupados (CR1)
y p-valores por wild cluster bootstrap (pesos de Webb), recomendado con pocos clusters (Cameron, Gelbach y Miller, 2008)."""
import numpy as np
import pandas as pd

WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])


def _design(df, y, x, fe):
    d = df[[y] + x + fe].dropna()
    X = d[x].astype(float)
    for f in fe:
        X = pd.concat([X, pd.get_dummies(d[f], prefix=f, drop_first=True, dtype=float)], axis=1)
    X.insert(0, "const", 1.0)
    return d, X.values, d[y].values.astype(float), list(X.columns)


def _cr1(X, u, g):
    n, k = X.shape
    XtXi = np.linalg.pinv(X.T @ X)
    meat = np.zeros((k, k))
    groups = pd.unique(g)
    for c in groups:
        s = X[g == c].T @ u[g == c]
        meat += np.outer(s, s)
    G = len(groups)
    return XtXi @ meat @ XtXi * G / (G - 1) * (n - 1) / (n - k)


def fe_ols(df, y, x, fe=("provincia", "anio"), cluster="provincia", boot=999, seed=1):
    """Devuelve coeficiente, error estándar agrupado, p-valor (normal) y p-valor wild cluster bootstrap del primer regresor."""
    d, X, Y, names = _design(df, y, list(x), list(fe))
    g = d[cluster].values
    b = np.linalg.lstsq(X, Y, rcond=None)[0]
    u = Y - X @ b
    V = _cr1(X, u, g)
    se = np.sqrt(np.diag(V))
    t = b[1] / se[1]
    # wild cluster bootstrap-t con H0 impuesta (beta_1 = 0)
    p_boot = np.nan
    if boot:
        rng = np.random.default_rng(seed)
        Xr = np.delete(X, 1, axis=1)
        br = np.linalg.lstsq(Xr, Y, rcond=None)[0]
        ur, fit_r = Y - Xr @ br, Xr @ br
        groups = pd.unique(g)
        idx = {c: (g == c) for c in groups}
        ts = []
        for _ in range(boot):
            w = rng.choice(WEBB, size=len(groups))
            ystar = fit_r.copy()
            for c, wc in zip(groups, w):
                ystar[idx[c]] += wc * ur[idx[c]]
            bs = np.linalg.lstsq(X, ystar, rcond=None)[0]
            us = ystar - X @ bs
            ts.append(bs[1] / np.sqrt(_cr1(X, us, g)[1, 1]))
        p_boot = np.mean(np.abs(ts) >= abs(t))
    from math import erf, sqrt
    p = 2 * (1 - 0.5 * (1 + erf(abs(t) / sqrt(2))))
    return {"coef": b[1], "se": se[1], "t": t, "p": p, "p_boot": p_boot, "n": len(Y),
            "clusters": len(pd.unique(g))}
