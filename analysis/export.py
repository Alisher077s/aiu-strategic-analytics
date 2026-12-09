"""Барлық нәтижелерді AIU_Analytics_Results.xlsx файлына шығару."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from . import data_loader as dl, statistics as st, forecasting as fc, swot, pest, problem_analysis as pa, decision_model as dm, strategy as sg, system_model as sm

def build_tables() -> dict[str, pd.DataFrame]:
    pub, snap = dl.load("publications_aiu"), dl.load("snapshot_aiu")
    X = dm.matrix(); N, ws = dm.wsm(X, dm.BASE_W); R, V, tp = dm.topsis(X, dm.BASE_W)
    sw = swot.swot_df()
    tbl = {
     "Статистика": st.key_ratios(snap, pub),
     "Тарихи динамика": st.dynamics_table(pub, "works").merge(dl.load("graduates_aiu")[["year","graduates"]], on="year", how="left").fillna({"graduates": dl.MISSING}),
     "Салыстыру": st.compare_universities(dl.load("publications_comparison")),
     "Снимок": snap, "Деректер олқылары": dl.load("data_gaps"), "Дереккөздер": pd.read_csv(dl.ROOT/"data"/"sources.csv"),
     "SWOT": sw, "TOWS": pd.DataFrame([(k, s) for k, v in swot.TOWS.items() for s in v], columns=["түрі","стратегия"]),
     "PEST": pest.pest_df(), "Проблемалар": pa.problems_df().drop(columns=["себептер","салдарлар","қатысушылар","ішкі_жүйелер"]),
     "Альтернативалар": X.reset_index(names="балама"),
     "Weighted Sum": pd.concat([N.round(4), ws.round(4)], axis=1).reset_index(names="балама"),
     "TOPSIS": pd.concat([V.round(4), tp.round(4)], axis=1).reset_index(names="балама"),
     "AHP": pd.DataFrame({"критерий": dm.CRITERIA, "салмақ": [dm.ahp()["weights"][c] for c in dm.CRITERIA]}),
     "Консенсус": dm.consensus().reset_index(names="балама"),
     "Болжамдар": fc.forecast_table(pub),
     "KPI": sg.kpi_df(), "Стратегия": sg.measures_df(), "Тәуекелдер": sg.risks_df(),
     "Параметрлер": pd.DataFrame({"параметр": [f"SWOT/PEST/мәселе/критерий салмақтары — сараптамалық болжам", "Болжам d-коэффициенттері", "Сценарий базасы"],
                                  "мән": ["қараңыз модульдер", str(fc.SCENARIOS), "OpenAlex 2025→2026"]}),
    }
    return tbl

def export_excel(path: Path | str = None) -> Path:
    path = Path(path or dl.ROOT / "reports" / "AIU_Analytics_Results.xlsx"); path.parent.mkdir(exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        for name, df in build_tables().items():
            df.to_excel(xw, sheet_name=name[:31], index=False)
            ws = xw.sheets[name[:31]]
            for i, c in enumerate(df.columns, 1):
                ws.column_dimensions[ws.cell(1, i).column_letter].width = min(60, max(12, len(str(c)) + 4))
    return path
