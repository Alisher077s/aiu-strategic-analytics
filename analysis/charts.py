"""Plotly графиктері: бәрі деректер мен Python есептеулерінен тікелей құрылады."""
from __future__ import annotations
import networkx as nx, numpy as np, pandas as pd, plotly.graph_objects as go, plotly.express as px
from . import statistics as st, forecasting as fc, system_model as sm, problem_analysis as pa, decision_model as dm, strategy as sg, pest as pe

BRAND, ACCENT, TEAL, RED, GREY = "#3D3D8F", "#E8A33D", "#1F9E89", "#C8553D", "#8A8FA3"
SEQ = [BRAND, ACCENT, TEAL, RED, "#6C8EBF", GREY]
def _lay(fig, title="", h=420):
    fig.update_layout(title=dict(text=title, x=0.01, font=dict(size=16, color=BRAND)), height=h, template="plotly_white",
                      font=dict(family="Inter, Arial, sans-serif", size=13), margin=dict(l=40, r=20, t=60, b=40),
                      legend=dict(orientation="h", y=-0.2), colorway=SEQ)
    return fig

def pub_dynamics(pub):
    f = go.Figure()
    f.add_bar(x=pub.year, y=pub.works, name="Жарияланымдар", marker_color=BRAND)
    f.add_scatter(x=pub.year, y=pub.citations, name="Дәйексөздер", mode="lines+markers", line=dict(color=ACCENT, width=3))
    return _lay(f, "AIU: жарияланымдар мен дәйексөздер (OpenAlex), 2018–2026")

def growth_chart(pub):
    d = st.dynamics_table(pub, "works"); d = d[d.year >= 2020]
    f = go.Figure(go.Bar(x=d.year, y=d["өсім_қарқыны_%"], marker_color=TEAL, text=d["өсім_қарқыны_%"].round(0), textposition="outside"))
    f.update_yaxes(title="Өсім қарқыны, %"); return _lay(f, "Жарияланымдардың жылдық өсім қарқыны, %")

def graduates_chart(g):
    f = go.Figure(go.Bar(x=g.year, y=g.graduates, marker_color=ACCENT, text=g.graduates, textposition="outside"))
    return _lay(f, "AIU түлектерінің саны (Univision.kz), 2019–2025")

def compare_chart(cmp, y0=2021):
    f = px.line(cmp[cmp.year >= y0], x="year", y="works", color="university", markers=True)
    f.update_traces(line=dict(width=3)); return _lay(f, "Астана ЖОО жарияланымдарының салыстыруы (OpenAlex)", 440)

def structure_chart(snap):
    v = dict(zip(snap.indicator, snap.value))
    f = make_pies(v); return f

def make_pies(v):
    from plotly.subplots import make_subplots
    f = make_subplots(rows=1, cols=3, specs=[[{"type": "domain"}] * 3], subplot_titles=["Деңгей бойынша", "Қаржыландыру", "ППС дәрежесі"])
    f.add_pie(labels=["Бакалавриат", "Магистратура", "Докторантура"], values=[v["Бакалавриат"], v["Магистратура"], v["Докторантура"]], hole=.45, row=1, col=1)
    f.add_pie(labels=["Ақылы", "Грант/тегін"], values=[v["Ақылы негізде"], v["Грант/тегін негізде"]], hole=.45, row=1, col=2)
    f.add_pie(labels=["PhD", "Ғылым докторы", "Кандидат", "Магистр", "Бакалавр+проф."], values=[v["PhD докторы"], v["Ғылым докторы"], v["Ғылым кандидаты"], v["Магистр"], v["Бакалавр"] + v["Профильдік доктор"]], hole=.45, row=1, col=3)
    return _lay(f, "Контингент және ППС құрылымы (Univision.kz кесіндісі)", 400)

def forecast_chart(pub, fct):
    f = go.Figure(); h = pub[pub.year >= 2022]
    f.add_scatter(x=h.year, y=h.works, name="Факт", mode="lines+markers", line=dict(color=BRAND, width=4))
    for (n, g), c in zip(fct.groupby("сценарий"), [RED, BRAND, TEAL]):
        g = pd.concat([pd.DataFrame({"year": [2026], "болжам": [pub.works.iloc[-1]]}), g])
        f.add_scatter(x=g.year, y=g.болжам, name=n, mode="lines+markers", line=dict(dash="dash", width=3))
    return _lay(f, "Жарияланымдар болжамы 2027–2031 (шартты сценарийлер)", 440)

def swot_chart(df):
    f = px.bar(df.sort_values("өлшенген_балл"), x="өлшенген_балл", y="id", color="тип", orientation="h", hover_data=["фактор"],
               color_discrete_map={"S": TEAL, "W": RED, "O": BRAND, "T": ACCENT})
    return _lay(f, "SWOT факторларының өлшенген баллдары", 520)

def pest_heat(df):
    d = df.sort_values("id").copy(); d["pos"] = d.groupby("санат").cumcount() + 1
    cats = ["Саяси", "Экономикалық", "Әлеуметтік", "Технологиялық"]
    z = [[(d[(d.санат == c) & (d.pos == k)].приоритет.tolist() or [None])[0] for k in (1, 2, 3)] for c in cats]
    t = [[(d[(d.санат == c) & (d.pos == k)].id.tolist() or [""])[0] for k in (1, 2, 3)] for c in cats]
    tv = [[f"{t[i][j]}: {z[i][j]}" if z[i][j] is not None else "" for j in range(3)] for i in range(4)]
    f = go.Figure(go.Heatmap(z=z, x=["1", "2", "3"], y=cats, text=tv, texttemplate="%{text}", colorscale="YlOrRd", colorbar=dict(title="Приоритет")))
    f.update_yaxes(autorange="reversed")
    return _lay(f, "PEST тепловая картасы: приоритет = ықтималдық × күш × горизонт", 360)

def pest_rank(df):
    d = df.sort_values("приоритет"); f = px.bar(d, x="приоритет", y="id", color="санат", orientation="h", hover_data=["фактор"])
    return _lay(f, "PEST факторларының рейтингі", 520)

def problems_matrix(df):
    f = px.scatter(df, x="басқарылымдылық", y="маңыздылық", size="PI", color="мәртебе", text="id", size_max=40)
    f.update_traces(textposition="middle center"); return _lay(f, "Мәселелер матрицасы (өлшем = приоритет индексі)", 440)

def ishikawa():
    f = go.Figure(); cats = list(pa.ISHIKAWA)
    f.add_shape(type="line", x0=0, y0=0, x1=15, y1=0, line=dict(color=BRAND, width=4))
    f.add_annotation(x=15.2, y=0, text="<b>Ғылыми дәрежелі ППС<br>әлеуетінің<br>жеткіліксіздігі</b>", showarrow=False, xanchor="left", bgcolor=BRAND, font=dict(color="white"), borderpad=6)
    for i, c in enumerate(cats):
        top = i % 2 == 0; x = 4.5 + (i // 2) * 5; y = 3.4 if top else -3.4
        f.add_shape(type="line", x0=x, y0=y, x1=x + 1.8, y1=0, line=dict(color=GREY, width=2))
        f.add_annotation(x=x, y=y + (0.4 if top else -0.4), text=f"<b>{c}</b>", showarrow=False, font=dict(color=ACCENT, size=14))
        for j, t in enumerate(pa.ISHIKAWA[c]):
            yy = y * (0.75 - 0.25 * j); bx = x + 1.8 * (1 - yy / y)
            f.add_annotation(x=bx - 0.1, y=yy, text=t, showarrow=False, xanchor="right", font=dict(size=10.5))
    f.update_xaxes(visible=False, range=[-3.5, 18.5]); f.update_yaxes(visible=False, range=[-4.4, 4.4])
    return _lay(f, "Исикава диаграммасы: басым мәселенің себептері", 600)

def problem_tree():
    t = pa.TREE; f = go.Figure(); G = []
    f.add_annotation(x=5, y=0, text=f"<b>{t['core']}</b>", showarrow=False, bgcolor=BRAND, font=dict(color="white", size=13), borderpad=8)
    for i, c in enumerate(t["causes"]):
        x = 1 + i * 2.7; f.add_shape(type="line", x0=x, y0=-2, x1=5, y1=-0.3, line=dict(color=GREY))
        f.add_annotation(x=x, y=-2.2, text=c, showarrow=False, bgcolor="#EEF0FB", bordercolor=TEAL, borderpad=6, font=dict(size=11))
    for i, e in enumerate(t["effects"]):
        x = 1 + i * 2.7; f.add_shape(type="line", x0=x, y0=2, x1=5, y1=0.3, line=dict(color=GREY))
        f.add_annotation(x=x, y=2.2, text=e, showarrow=False, bgcolor="#FFF2DE", bordercolor=ACCENT, borderpad=6, font=dict(size=11))
    f.add_annotation(x=0, y=-3.3, text="Себептер (түбі)", showarrow=False, font=dict(color=TEAL)); f.add_annotation(x=0, y=3.2, text="Салдарлар (діңгегі)", showarrow=False, font=dict(color=ACCENT))
    f.update_xaxes(visible=False, range=[-0.5, 10.5]); f.update_yaxes(visible=False, range=[-3.6, 3.6])
    return _lay(f, "Мәселелер ағашы", 480)

def system_graph():
    G = sm.build_graph(); pos = nx.circular_layout(G); f = go.Figure()
    for a, b, d in G.edges(data=True):
        f.add_annotation(ax=pos[a][0], ay=pos[a][1], x=pos[b][0], y=pos[b][1], xref="x", yref="y", axref="x", ayref="y", showarrow=True,
                         arrowhead=3, arrowwidth=d["weight"] * 0.9, arrowcolor="#9aa0c8", standoff=22, startstandoff=22)
    f.add_scatter(x=[pos[n][0] for n in G], y=[pos[n][1] for n in G], mode="markers+text", text=list(G), textposition="top center",
                  marker=dict(size=32, color=BRAND), hovertext=[G.nodes[n]["desc"] for n in G], textfont=dict(size=13, color="#222"))
    f.update_xaxes(visible=False, range=[-1.5, 1.5]); f.update_yaxes(visible=False, range=[-1.4, 1.4]); f.update_layout(showlegend=False)
    return _lay(f, "Ішкі жүйелердің өзара әрекеттесу моделі (NetworkX)", 560)

def org_chart():
    """Расталған құрылым: AIU → академиялық бағыттар (Univision.kz бағдарлама тізіміндегі атаулар). Ресми құрылым құжаты расталмады."""
    groups = {"Педагогика және білім": "Бастауыш, мектепке дейінгі, музыка, тіл және әдебиет, психология",
              "Жаратылыстану-математика": "Математика, физика, химия, биология, география, информатика",
              "Экономика және бизнес": "Экономика, қаржы, менеджмент, маркетинг, халықаралық сауда",
              "Құқық және халықаралық қатынас": "Юриспруденция, халықаралық құқық, халықаралық қатынас",
              "ИТ және дизайн": "Ақпараттық жүйелер, Data Science, ВТ және БҚ, дизайн"}
    f = go.Figure(); f.add_annotation(x=5, y=3, text="<b>Астана халықаралық университеті</b><br>(ЖОО коды 185)", bgcolor=BRAND, font=dict(color="white"), showarrow=False, borderpad=8)
    f.add_annotation(x=5, y=2, text="Басқару және сапа: ректорат · академиялық кеңес · сапа бөлімі<br><i>(ресми құрылым схемасы расталмады: Дерек қолжетімсіз)</i>", bgcolor="#EEF0FB", showarrow=False, font=dict(size=11), borderpad=5)
    for i, (g, k) in enumerate(groups.items()):
        x = 1 + i * 2; f.add_shape(type="line", x0=5, y0=1.6, x1=x, y1=0.9, line=dict(color=GREY))
        f.add_annotation(x=x, y=0.3, text=f"<b>{g}</b><br>" + "<br>".join(k.split(", ")), bgcolor="#FFF2DE", bordercolor=ACCENT, showarrow=False, font=dict(size=10), borderpad=5)
    f.add_annotation(x=5, y=-1.7, text="Бағыттарға топтау — зерттеушінің жіктеуі (Univision.kz бағдарлама атауларына негізделген), AIU ресми бөлімдері емес.", showarrow=False, font=dict(size=10, color=GREY))
    f.update_xaxes(visible=False, range=[0, 10]); f.update_yaxes(visible=False, range=[-2.1, 3.6]); return _lay(f, "Академиялық бағыттар құрылымы (расталған деректер негізінде)", 520)

def ipo():
    f = go.Figure(); cols = [(0, "КІРІС", [i[0] for i in sm.INPUTS], TEAL), (1, "ПРОЦЕСС (8 ішкі жүйе)", list(sm.SUBSYSTEMS), BRAND), (2, "ШЫҒЫС", [o[0] for o in sm.OUTPUTS], ACCENT)]
    for x, h, items, c in cols:
        f.add_annotation(x=x, y=9.2, text=f"<b>{h}</b>", showarrow=False, font=dict(color=c, size=15))
        for i, t in enumerate(items): f.add_annotation(x=x, y=len(items) - i - 0 + 0.0, text=t, showarrow=False, bgcolor="#F4F5FB", bordercolor=c, borderpad=5, font=dict(size=11))
    f.add_annotation(x=0.5, y=0.2, ax=0.45, ay=0.2, text="→", showarrow=False, font=dict(size=24))
    f.add_annotation(x=1, y=-0.8, text="Басқару: " + "; ".join(sm.CONTROLS[:3]) + " | Сыртқы орта: " + "; ".join(sm.EXTERNAL[:3]), showarrow=False, font=dict(size=10, color=GREY))
    f.update_xaxes(visible=False, range=[-0.5, 2.5]); f.update_yaxes(visible=False, range=[-1.5, 9.5]); return _lay(f, "Input–Process–Output моделі", 560)

def feedback_chart():
    d = pd.DataFrame(sm.FEEDBACK, columns=["id", "цикл", "түрі", "ішкі жүйелер"])
    f = go.Figure(go.Table(header=dict(values=["Цикл", "Сипаттамасы", "Түрі"], fill_color=BRAND, font=dict(color="white")),
                           cells=dict(values=[d.id, d.цикл, d["түрі"]], align="left", height=32)))
    return _lay(f, "Кері байланыс контурлары", 340)

def stakeholder_chart():
    d = sm.stakeholder_table()
    f = px.scatter(d, x="Қызығушылық (1–5)", y="Ықпал (1–5)", text="Мүдделі тарап", color="Стратегия")
    f.update_traces(textposition="top center", marker=dict(size=14)); f.update_xaxes(range=[0, 6]); f.update_yaxes(range=[0, 6])
    return _lay(f, "Мүдделі тараптар картасы (ықпал–қызығушылық)", 480)

def wsm_chart(rank):
    d = rank.reset_index(names="балама").melt(id_vars="балама", value_vars=["WSM", "TOPSIS"])
    d["балама"] = d["балама"].str.slice(0, 3)
    return _lay(px.bar(d, x="балама", y="value", color="variable", barmode="group"), "Баламалар рейтингі: WSM және TOPSIS", 400)

def sens_chart(criterion):
    d = dm.sensitivity(criterion); d["WSM"] = d["WSM жеңімпазы"].str[:2]; d["TOPSIS"] = d["TOPSIS жеңімпазы"].str[:2]
    f = go.Figure(go.Table(header=dict(values=["Салмақ", "WSM жеңімпазы", "TOPSIS жеңімпазы"], fill_color=BRAND, font=dict(color="white")), cells=dict(values=[d.салмақ, d.WSM, d.TOPSIS])))
    return _lay(f, f"Сезімталдық: «{criterion}» салмағы", 420)

def gantt(m):
    d = m.copy(); d["start"] = pd.to_datetime(d.бастау.astype(str) + "-01-01"); d["end"] = pd.to_datetime(d.аяқтау.astype(str) + "-12-31")
    d["label"] = d.id + " " + d["іс-шара"].str.slice(0, 55)
    f = px.timeline(d, x_start="start", x_end="end", y="label", color="приоритет", color_discrete_map={"Жоғары": RED, "Орта": ACCENT, "Төмен": TEAL})
    f.update_yaxes(autorange="reversed", title=""); return _lay(f, "Ганта диаграммасы: 2027–2031 іс-шаралары", 460)

def risk_matrix(r):
    f = px.scatter(r, x="ықтималдық", y="әсер", text="тәуекел", size="балл", color="деңгей",
                   color_discrete_map={"Төмен": TEAL, "Орташа": ACCENT, "Жоғары": RED}, size_max=35)
    f.update_traces(textposition="top center"); f.update_xaxes(range=[0, 6]); f.update_yaxes(range=[0, 6]); return _lay(f, "Тәуекелдер матрицасы", 480)

def strategy_map():
    g = sg.goals_df(); f = go.Figure()
    layers = [("Қаржылық / тұрақтылық", ["G5"], 3), ("Тұтынушы / студент және әріптес", ["G2", "G4"], 2), ("Ішкі процестер", ["G3"], 1), ("Оқу және даму (кадрлар)", ["G1"], 0)]
    for name, ids, y in layers:
        f.add_annotation(x=-0.5, y=y, text=f"<b>{name}</b>", showarrow=False, xanchor="right", font=dict(color=BRAND))
        for i, gid in enumerate(ids): f.add_annotation(x=2 + i * 4, y=y, text=g.set_index("id").loc[gid, "мақсат"], showarrow=False, bgcolor="#EEF0FB", bordercolor=BRAND, borderpad=8, font=dict(size=11))
    for y in (0, 1, 2): f.add_annotation(x=3, y=y + 1, ax=3, ay=y + 0.2, xref="x", yref="y", axref="x", ayref="y", text="", showarrow=True, arrowhead=3, arrowcolor=GREY)
    f.update_xaxes(visible=False, range=[-4, 9]); f.update_yaxes(visible=False, range=[-0.7, 3.7]); return _lay(f, "Стратегиялық карта (BSC логикасы)", 460)
