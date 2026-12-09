"""Көп критерийлі шешім: WSM, TOPSIS, сезімталдық, AHP. Бағалар — сараптамалық болжам."""
from __future__ import annotations
import numpy as np, pandas as pd

CRITERIA = ["Тиімділік","Шығын","Мерзім","Іске асырылу","Студенттерге әсер","Тұрақтылық","Тәуекел"]
KIND = {"Тиімділік":"+","Шығын":"−","Мерзім":"−","Іске асырылу":"+","Студенттерге әсер":"+","Тұрақтылық":"+","Тәуекел":"−"}
UNITS = {"Тиімділік":"1–10 балл","Шығын":"салыстырмалы индекс 1–10 (10 = ең қымбат)","Мерзім":"толық нәтижеге дейін ай","Іске асырылу":"1–10","Студенттерге әсер":"1–10","Тұрақтылық":"1–10","Тәуекел":"1–10 (10 = ең жоғары)"}
ALT = {
 "A1. Ішкі PhD/ЖИ біліктілікті арттыру бағдарламасы":[7,4,36,8,6,7,4],
 "A2. Жоғары біліктілік кадрларды тарту (мотивациялық пакет)":[8,8,18,6,5,5,7],
 "A3. Халықаралық бірлескен PhD және стажировкалар":[8,6,30,6,7,8,5],
 "A4. Ғылыми-педагогикалық қауымдастық және жүктемені оңтайландыру":[6,3,24,9,5,6,3],
}
# Баламалардың мазмұны
DESC = {
 "A1. Ішкі PhD/ЖИ біліктілікті арттыру бағдарламасы":("Қолданыстағы ППС үшін ішкі докторантураға жолдама, жарияланым менторлығы, оқу жүктемесін ішінара босату","2027: пилот 20 оқытушы → 2031: 120","Ішкі бюджет, ментор қор","Қолжетімді, баяу нәтиже","Ротация, ынтаның төмендеуі"),
 "A2. Жоғары біліктілік кадрларды тарту (мотивациялық пакет)":("Шетелдік және жергілікті PhD-ларды тарту, баспана/жалақы қосымша","2027–2028","Жоғары жалақы қоры","Жылдам нәтиже","Қымбат; бәсекелестер қарсы ұсыныс"),
 "A3. Халықаралық бірлескен PhD және стажировкалар":("Шетелдік әріптес ЖОО-мен бірлескен PhD/стажировка, екі дипломды бағдарлама","2027–2030","Халықаралық гранттар, Болашақ тәрізді бағдарламалар","Тұрақты, бренд үшін пайдалы","Виза, тіл, сыртқы келісімге тәуелділік"),
 "A4. Ғылыми-педагогикалық қауымдастық және жүктемені оңтайландыру":("Ғылыми топтар, жүктеме нормативі, KPI мониторингі","2027–2029","Ұйымдастыру ресурстары","Арзан, жылдам іске асады","Тереңдігі шектеулі"),
}
BASE_W = {"Тиімділік":.22,"Шығын":.14,"Мерзім":.10,"Іске асырылу":.14,"Студенттерге әсер":.12,"Тұрақтылық":.18,"Тәуекел":.10}

def matrix() -> pd.DataFrame:
    return pd.DataFrame(ALT, index=CRITERIA).T

def norm_weights(w: dict) -> pd.Series:
    s = pd.Series(w, dtype=float)[CRITERIA]
    return s / s.sum()

def normalize_minmax(X: pd.DataFrame) -> pd.DataFrame:
    """Пайда: (x − min)/(max − min); шығын: (max − x)/(max − min)."""
    N = X.copy().astype(float)
    for c in X:
        lo, hi = X[c].min(), X[c].max()
        N[c] = 0.5 if hi == lo else ((X[c] - lo) / (hi - lo) if KIND[c] == "+" else (hi - X[c]) / (hi - lo))
    return N

def wsm(X, w):
    N = normalize_minmax(X); w = norm_weights(w)
    s = (N * w).sum(axis=1)
    return N, s.rename("WSM")

def topsis(X, w):
    """r_ij = x_ij/√Σx²; v_ij = w_j r_ij; A⁺, A⁻ — пайда/шығынға қарай; C_i = D⁻/(D⁺+D⁻)."""
    w = norm_weights(w); R = X / np.sqrt((X.astype(float) ** 2).sum())
    V = R * w
    ideal = {c: (V[c].max() if KIND[c] == "+" else V[c].min()) for c in V}
    anti = {c: (V[c].min() if KIND[c] == "+" else V[c].max()) for c in V}
    dp = np.sqrt(((V - pd.Series(ideal)) ** 2).sum(axis=1)); dm = np.sqrt(((V - pd.Series(anti)) ** 2).sum(axis=1))
    return R, V, pd.DataFrame({"D+": dp, "D−": dm, "C": dm / (dp + dm)})

def ranking(w=None) -> pd.DataFrame:
    X = matrix(); w = w or BASE_W
    _, s = wsm(X, w); _, _, t = topsis(X, w)
    out = pd.DataFrame({"WSM": s, "TOPSIS": t["C"]})
    out["WSM рейтинг"] = out.WSM.rank(ascending=False).astype(int); out["TOPSIS рейтинг"] = out.TOPSIS.rank(ascending=False).astype(int)
    return out.round(4).sort_values("WSM", ascending=False)

def sensitivity(criterion: str, steps=11, base=None) -> pd.DataFrame:
    """Бір критерий салмағын 0..1 өзгертіп, қалғандарын пропорционал бөледі."""
    base = norm_weights(base or BASE_W); X = matrix(); rows = []
    for v in np.linspace(0, 1, steps):
        w = base.copy(); others = [c for c in CRITERIA if c != criterion]
        w[others] = base[others] / base[others].sum() * (1 - v); w[criterion] = v
        _, s = wsm(X, w.to_dict()); _, _, t = topsis(X, w.to_dict())
        rows.append({"салмақ": round(v, 2), "WSM жеңімпазы": s.idxmax(), "TOPSIS жеңімпазы": t["C"].idxmax()})
    return pd.DataFrame(rows)

def monte_carlo(n=2000, seed=42, spread=0.5) -> pd.DataFrame:
    """Салмақтарды ±50 % кездейсоқ өзгерту: әр баламаның 1-орынға шығу жиілігі."""
    rng = np.random.default_rng(seed); X = matrix(); wins = {a: [0, 0] for a in X.index}
    for _ in range(n):
        w = {c: BASE_W[c] * rng.uniform(1 - spread, 1 + spread) for c in CRITERIA}
        _, s = wsm(X, w); _, _, t = topsis(X, w)
        wins[s.idxmax()][0] += 1; wins[t["C"].idxmax()][1] += 1
    return pd.DataFrame(wins, index=["WSM 1-орын, %", "TOPSIS 1-орын, %"]).T.div(n / 100).round(1)

# AHP: Саати шкаласы (1–9). Сараптамалық жұп салыстырулар (болжам).
AHP_PAIRS = np.array([
 [1,   3,   4,   2,   3,   1,   3],   # Тиімділік
 [1/3, 1,   2,   1/2, 1/2, 1/3, 1],   # Шығын
 [1/4, 1/2, 1,   1/3, 1/2, 1/4, 1/2], # Мерзім
 [1/2, 2,   3,   1,   2,   1/2, 2],   # Іске асырылу
 [1/3, 2,   2,   1/2, 1,   1/2, 2],   # Студенттерге әсер
 [1,   3,   4,   2,   2,   1,   3],   # Тұрақтылық
 [1/3, 1,   2,   1/2, 1/2, 1/3, 1],   # Тәуекел
], dtype=float)
RI = {1:0,2:0,3:.58,4:.90,5:1.12,6:1.24,7:1.32,8:1.41,9:1.45}

def ahp(A=AHP_PAIRS) -> dict:
    """Меншікті вектор әдісі: A w = λmax w; CI=(λmax−n)/(n−1); CR=CI/RI (<0,10 қолайлы)."""
    vals, vecs = np.linalg.eig(A); i = np.argmax(vals.real)
    w = np.abs(vecs[:, i].real); w = w / w.sum(); n = len(A); lam = vals[i].real
    ci = (lam - n) / (n - 1)
    return {"weights": dict(zip(CRITERIA, w.round(4))), "lambda_max": lam, "CI": ci, "CR": ci / RI[n]}

def consensus() -> pd.DataFrame:
    """Борда санағы: 4 жүйе (WSM/TOPSIS × базалық/AHP салмақ). Орын балы = (m − рейтинг); қосынды ең үлкені — таңдалады."""
    rows = {}
    for lab, w in [("базалық", BASE_W), ("AHP", ahp()["weights"])]:
        r = ranking(w)
        rows[f"WSM ({lab})"] = r["WSM рейтинг"]; rows[f"TOPSIS ({lab})"] = r["TOPSIS рейтинг"]
    df = pd.DataFrame(rows); m = len(df)
    df["Борда балы"] = (m - df).sum(axis=1)
    df["орташа рейтинг"] = df[list(rows)].mean(axis=1)
    return df.sort_values("Борда балы", ascending=False)
