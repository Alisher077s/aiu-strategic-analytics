"""Барлық кестелер мен графиктерді қайта құру: python run_all.py"""
from pathlib import Path
from analysis import data_loader as dl, export, charts as ch, statistics as st, forecasting as fc, swot, pest, problem_analysis as pa, decision_model as dm, strategy as sg

def main():
    dl.build_processed(); out = Path("charts"); out.mkdir(exist_ok=True)
    pub, g, snap, cmp = dl.load("publications_aiu"), dl.load("graduates_aiu"), dl.load("snapshot_aiu"), dl.load("publications_comparison")
    figs = {"01_pub_dynamics": ch.pub_dynamics(pub), "02_growth": ch.growth_chart(pub), "03_graduates": ch.graduates_chart(g),
        "04_compare": ch.compare_chart(cmp), "05_structure": ch.structure_chart(snap), "06_forecast": ch.forecast_chart(pub, fc.forecast_table(pub)),
        "07_swot": ch.swot_chart(swot.swot_df()), "08_pest_heat": ch.pest_heat(pest.pest_df()), "09_pest_rank": ch.pest_rank(pest.pest_df()),
        "10_problems": ch.problems_matrix(pa.problems_df()), "11_ishikawa": ch.ishikawa(), "12_tree": ch.problem_tree(),
        "13_system_graph": ch.system_graph(), "14_org": ch.org_chart(), "15_ipo": ch.ipo(), "16_stakeholders": ch.stakeholder_chart(),
        "17_wsm_topsis": ch.wsm_chart(dm.ranking()), "18_sensitivity": ch.sens_chart("Шығын"), "19_gantt": ch.gantt(sg.measures_df()),
        "20_risks": ch.risk_matrix(sg.risks_df()), "21_strategy_map": ch.strategy_map(), "22_feedback": ch.feedback_chart()}
    for n, f in figs.items(): f.write_image(out / f"{n}.png", width=1200, height=f.layout.height or 450, scale=2)
    print("Excel:", export.export_excel()); print("Графиктер:", len(figs))

if __name__ == "__main__": main()
