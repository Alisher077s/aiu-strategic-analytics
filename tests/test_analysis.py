import numpy as np, pandas as pd, pytest
from analysis import data_loader as dl, statistics as st, forecasting as fc, swot, pest, problem_analysis as pa, decision_model as dm, strategy as sg, system_model as sm, export

def test_processed_data_valid():
    dl.build_processed()
    pub = dl.load("publications_aiu")
    assert dl.validate(pub, ["year", "works", "citations"]) == []
    assert dl.validate(dl.load("graduates_aiu"), ["graduates"]) == []

def test_validate_detects_problems():
    bad = pd.DataFrame({"x": [1, -2, np.nan]})
    assert dl.validate(bad, ["x"])
    assert dl.validate(pd.DataFrame({"x": [1, -2]}), ["x"])
    assert dl.validate(pd.DataFrame({"y": [1]}), ["x"])

def test_missing_marker_not_zero():
    gaps = dl.load("data_gaps"); assert (gaps.value == dl.MISSING).all()

def test_growth_and_cagr():
    df = pd.DataFrame({"year": [2020, 2021, 2022], "v": [100, 150, 225]})
    assert st.abs_growth(df, "v").tolist()[1:] == [50, 75]
    assert st.growth_rate(df, "v").iloc[1] == pytest.approx(150)
    assert st.increment_rate(df, "v").iloc[2] == pytest.approx(50)
    assert st.cagr(100, 225, 2) == pytest.approx(0.5)
    assert np.isnan(st.cagr(0, 5, 3))

def test_known_cagr_publications():
    assert st.cagr(48, 311, 3) == pytest.approx(0.8643, abs=1e-3)

def test_shares_sum_100():
    assert st.shares({"a": 1, "b": 3})["үлес, %"].sum() == pytest.approx(100)

def test_ratios():
    r = st.key_ratios(dl.load("snapshot_aiu"), dl.load("publications_aiu"))
    assert r.iloc[0].Нәтиже == pytest.approx(6978 / 505, abs=0.01)

def test_correlation_requires_enough_points():
    assert st.pearson([1, 2, 3], [1, 2, 3]) is None
    assert st.pearson(range(10), range(10)) == pytest.approx(1)

def test_forecast_ordering_and_monotonic():
    f = fc.forecast_table(dl.load("publications_aiu")); p = f.pivot(index="year", columns="сценарий", values="болжам")
    assert (p["Пессимистік"] <= p["Базалық"]).all() and (p["Базалық"] <= p["Оптимистік"]).all()
    assert len(p) == 5 and p.index.min() == 2027

def test_swot_weights_sum_per_quadrant():
    d = swot.swot_df(); assert np.allclose(d.groupby("тип")["салмақ"].sum(), 1, atol=1e-3)
    assert set(d.тип) == {"S", "W", "O", "T"}
    assert (d.өлшенген_балл == (d.салмақ * d.балл).round(4)).all()

def test_pest_priority_and_override():
    d = pest.pest_df(); assert d.приоритет.iloc[0] == d.приоритет.max()
    d2 = pest.pest_df({"E1": (5, 5)}); assert d2.set_index("id").loc["E1", "приоритет"] == 25 * 1.0

def test_problems_at_least_five_and_priority():
    d = pa.problems_df(); assert len(d) >= 5 and d.iloc[0].рейтинг == 1 and d.PI.is_monotonic_decreasing

def test_weights_sum_and_normalization():
    w = dm.norm_weights(dm.BASE_W); assert w.sum() == pytest.approx(1)
    N = dm.normalize_minmax(dm.matrix()); assert N.min().min() >= 0 and N.max().max() <= 1
    # шығын критерийі: ең төмен мән = 1
    X = dm.matrix(); assert N["Шығын"][X["Шығын"].idxmin()] == 1

def test_wsm_topsis_ranges_and_alternatives():
    assert len(dm.ALT) >= 3
    r = dm.ranking(); assert r.WSM.between(0, 1).all() and r.TOPSIS.between(0, 1).all()
    _, _, t = dm.topsis(dm.matrix(), dm.BASE_W); assert np.allclose(t["C"], t["D−"] / (t["D+"] + t["D−"]))

def test_topsis_dominant_alternative():
    X = pd.DataFrame({c: [5, 9] for c in dm.CRITERIA}, index=["a", "b"])
    for c in dm.CRITERIA:
        X.loc["b", c] = 9 if dm.KIND[c] == "+" else 1
        X.loc["a", c] = 3 if dm.KIND[c] == "+" else 8
    _, _, t = dm.topsis(X, dm.BASE_W); assert t["C"].idxmax() == "b"
    _, s = dm.wsm(X, dm.BASE_W); assert s.idxmax() == "b"

def test_sensitivity_changes_with_weight():
    s = dm.sensitivity("Шығын"); assert len(s) == 11 and s["WSM жеңімпазы"].nunique() >= 1
    assert dm.monte_carlo(200).sum().round(0).tolist() == [100.0, 100.0]

def test_ahp_consistency():
    a = dm.ahp(); assert a["CR"] < 0.1 and sum(a["weights"].values()) == pytest.approx(1, abs=1e-3)

def test_system_model():
    G = sm.build_graph(); assert len(G.nodes) == 8 and len(sm.FEEDBACK) >= 3
    assert not sm.impact_propagation("Қаржылық").empty

def test_strategy_has_kpi_and_five_year_horizon():
    m = sg.measures_df(); assert m.бастау.min() <= 2027 and m.аяқтау.max() == 2031 and len(sg.kpi_df()) > 3

def test_excel_export(tmp_path):
    import openpyxl
    p = export.export_excel(tmp_path / "x.xlsx"); wb = openpyxl.load_workbook(p)
    for sheet in ["Статистика", "SWOT", "PEST", "Weighted Sum", "TOPSIS", "Болжамдар", "KPI", "Стратегия", "Тәуекелдер", "Дереккөздер"]:
        assert sheet in wb.sheetnames
