"""Жарияланымдардың 2027–2031 сценарийлік болжамы.
Ескерту: қатар қысқа (5 нүкте) және өсу бастапқы деңгейдің төмендігінен болған, сондықтан
болжам статистикалық кепілдік емес, ашық болжамдарға негізделген шартты сценарий."""
from __future__ import annotations
import numpy as np, pandas as pd
from scipy import stats

SCENARIOS = {"Пессимистік": 0.45, "Базалық": 0.65, "Оптимистік": 0.85}  # өсу қарқынының жыл сайынғы әлсіреу коэффициенті d

def scenario_forecast(last_value: float, last_growth: float, years=range(2027, 2032), decay: dict | None = None) -> pd.DataFrame:
    """y_{t+1} = y_t · (1 + g_t),  g_{t+1} = g_t · d  (өсу баяулайды)."""
    decay = decay or SCENARIOS
    rows = []
    for name, d in decay.items():
        y, g = last_value, last_growth
        for yr in years:
            g *= d; y *= (1 + g)
            rows.append({"сценарий": name, "year": yr, "болжам": round(y), "өсу_%": round(g * 100, 1), "d": d})
    return pd.DataFrame(rows)

def loglinear_fit(df: pd.DataFrame, y0=2022, y1=2026, col="works") -> dict:
    """ln y = a + b·t ; 95 % сенім аралығы b үшін. Салыстырмалы бағалау үшін ғана."""
    d = df[(df.year >= y0) & (df.year <= y1) & (df[col] > 0)]
    r = stats.linregress(d.year, np.log(d[col]))
    n = len(d); tcrit = stats.t.ppf(0.975, n - 2)
    return {"b": r.slope, "a": r.intercept, "R2": r.rvalue ** 2, "n": n,
            "b_low": r.slope - tcrit * r.stderr, "b_high": r.slope + tcrit * r.stderr,
            "implied_growth_%": (np.exp(r.slope) - 1) * 100}

def forecast_table(pub: pd.DataFrame, decay=None) -> pd.DataFrame:
    last = pub.sort_values("year").iloc[-2:]
    g = last.works.iloc[1] / last.works.iloc[0] - 1
    return scenario_forecast(float(last.works.iloc[1]), float(g), decay=decay)

LIMITATIONS = [
 "2026 жылғы OpenAlex деректері толық емес болуы мүмкін (индекстеу кешігуі).",
 "Бес жылдық қатар (n=5): өсу негізінен төмен бастапқы деңгей мен аффилиацияны тану жақсаруына байланысты болуы мүмкін.",
 "d-коэффициенттері — зерттеушінің ашық болжамдары, статистикалық бағалау емес.",
 "Студенттер, гранттар үшін жылдық қатар жоқ → статистикалық болжам құрылмады («Дерек қолжетімсіз»).",
]
