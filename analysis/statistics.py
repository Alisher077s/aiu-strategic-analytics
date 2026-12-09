"""Сандық көрсеткіштердің статистикалық есептеулері (формула + қадамдар)."""
from __future__ import annotations
import numpy as np
import pandas as pd

def abs_growth(df: pd.DataFrame, col: str) -> pd.Series:
    """Δ_t = y_t − y_{t−1}"""
    return df[col].diff()

def growth_rate(df, col):
    """T_t = y_t / y_{t−1} · 100 %"""
    return df[col] / df[col].shift(1) * 100

def increment_rate(df, col):
    """Tпр_t = T_t − 100 %"""
    return growth_rate(df, col) - 100

def cagr(first: float, last: float, periods: int) -> float:
    """CAGR = (y_n / y_0)^(1/n) − 1"""
    if first is None or first <= 0 or periods <= 0: return float("nan")
    return (last / first) ** (1 / periods) - 1

def geometric_mean_growth(df, col) -> float:
    """Орташа жылдық өсу қарқыны: (Π T_t)^(1/m) ; ақпараттық түрде CAGR-ға тең."""
    t = (df[col] / df[col].shift(1)).dropna()
    return float(np.prod(t) ** (1 / len(t)) * 100) if len(t) else float("nan")

def shares(values: dict[str, float]) -> pd.DataFrame:
    """d_i = x_i / Σx · 100 %"""
    s = pd.Series(values, dtype=float)
    return (s / s.sum() * 100).rename("үлес, %").to_frame()

def ratio(a: float, b: float) -> float:
    return float("nan") if not b else a / b

def dynamics_table(df: pd.DataFrame, col: str, year_col: str = "year") -> pd.DataFrame:
    out = df[[year_col, col]].copy()
    out["абс_өсім"] = abs_growth(df, col)
    out["өсу_қарқыны_%"] = growth_rate(df, col)
    out["өсім_қарқыны_%"] = increment_rate(df, col)
    return out.round(2)

def summary_stats(df, col, y0=None, y1=None) -> dict:
    d = df if y0 is None else df[(df.year >= y0) & (df.year <= y1)]
    d = d.reset_index(drop=True)
    n = len(d) - 1
    first, last = d[col].iloc[0], d[col].iloc[-1]
    return {"бастапқы жыл": int(d.year.iloc[0]), "соңғы жыл": int(d.year.iloc[-1]),
            "бастапқы мән": float(first), "соңғы мән": float(last),
            "орташа мән": float(d[col].mean()), "абс. өсім (жиынтық)": float(last - first),
            "CAGR, %": cagr(first, last, n) * 100,
            "орташа жылдық өсу қарқыны, %": geometric_mean_growth(d, col)}

def pearson(x, y, min_n: int = 8):
    """Корреляция тек n ≥ min_n болғанда. Себеп-салдар дәлелі емес."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < min_n: return None
    return float(np.corrcoef(x, y)[0, 1])

def worked_example(first, last, n, label="CAGR") -> str:
    r = cagr(first, last, n)
    return f"{label} = ({last:g}/{first:g})^(1/{n}) − 1 = {r*100:.2f} %"

def compare_universities(cmp: pd.DataFrame, y0=2022, y1=2025) -> pd.DataFrame:
    """Салыстыру: CAGR және жылдық үлес (2026 толық емес жыл болғандықтан y1=2025)."""
    rows = []
    for u, g in cmp.groupby("university"):
        g = g.set_index("year").works
        rows.append({"ЖОО": u, f"{y0}": int(g[y0]), f"{y1}": int(g[y1]),
                     "абс. өсім": int(g[y1] - g[y0]), "CAGR, %": round(cagr(g[y0], g[y1], y1 - y0) * 100, 1)})
    return pd.DataFrame(rows).sort_values(f"{y1}", ascending=False).reset_index(drop=True)

def key_ratios(snap: pd.DataFrame, pub: pd.DataFrame) -> pd.DataFrame:
    v = dict(zip(snap.indicator, snap.value))
    w25 = float(pub.loc[pub.year == 2025, "works"].iloc[0])
    rows = [
     ("Студент/оқытушы қатынасы", "S / T", f"{v['Студенттердің жалпы саны']:.0f} / {v['ППС жалпы саны']:.0f}", ratio(v['Студенттердің жалпы саны'], v['ППС жалпы саны']), "студент/оқытушы"),
     ("Грант/тегін негіздегі студенттер үлесі", "G / S · 100", f"{v['Грант/тегін негізде']:.0f} / {v['Студенттердің жалпы саны']:.0f}", ratio(v['Грант/тегін негізде'], v['Студенттердің жалпы саны'])*100, "%"),
     ("PhD+ғылым докторы үлесі ППС ішінде", "(PhD + Dr.) / T · 100", f"({v['PhD докторы']:.0f}+{v['Ғылым докторы']:.0f}) / {v['ППС жалпы саны']:.0f}", (v['PhD докторы']+v['Ғылым докторы'])/v['ППС жалпы саны']*100, "%"),
     ("Ғылыми дәрежелі (PhD, Dr., канд.) үлесі", "(PhD+Dr.+К) / T · 100", f"({v['PhD докторы']:.0f}+{v['Ғылым докторы']:.0f}+{v['Ғылым кандидаты']:.0f}) / {v['ППС жалпы саны']:.0f}", (v['PhD докторы']+v['Ғылым докторы']+v['Ғылым кандидаты'])/v['ППС жалпы саны']*100, "%"),
     ("Магистратура+докторантура үлесі контингентте", "(M+D)/S · 100", f"({v['Магистратура']:.0f}+{v['Докторантура']:.0f}) / {v['Студенттердің жалпы саны']:.0f}", (v['Магистратура']+v['Докторантура'])/v['Студенттердің жалпы саны']*100, "%"),
     ("Жарияланым/ППС (2025 жарияланым ÷ ағымдағы ППС)", "W₂₀₂₅ / T", f"{w25:.0f} / {v['ППС жалпы саны']:.0f}", ratio(w25, v['ППС жалпы саны']), "жұмыс/оқытушы (шамамен; кезеңдер сәйкес емес)"),
    ]
    return pd.DataFrame(rows, columns=["Көрсеткіш","Формула","Қойылым","Нәтиже","Өлшем"]).assign(Нәтиже=lambda d: d.Нәтиже.round(2))
