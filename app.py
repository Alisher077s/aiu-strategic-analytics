"""AIU Strategic Analytics — Streamlit дашборды (қазақ тілінде)."""
from __future__ import annotations
from pathlib import Path
import pandas as pd, streamlit as st
from analysis import data_loader as dl, statistics as stt, forecasting as fc, system_model as sm, swot as sw, pest as pe, problem_analysis as pa, decision_model as dm, strategy as sg, charts as ch, export as ex

ROOT = Path(__file__).parent
st.set_page_config(page_title="AIU Strategic Analytics", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")
CSS = """
<style>
.block-container{padding-top:1.2rem;max-width:1350px}
[data-testid=stSidebar]{background:linear-gradient(180deg,#2E2E78 0%,#3D3D8F 60%,#4b4bb0 100%)}
[data-testid=stSidebar] *{color:#f0f1ff !important}
[data-testid=stSidebar] [role=radiogroup] label{padding:.45rem .7rem;border-radius:10px;margin:2px 0;transition:.15s}
[data-testid=stSidebar] [role=radiogroup] label:hover{background:rgba(255,255,255,.14)}
.hero{background:linear-gradient(120deg,#3D3D8F,#5a5ad0);color:#fff;border-radius:18px;padding:1.4rem 1.8rem;margin-bottom:1rem}
.hero h1{color:#fff;margin:0;font-size:1.9rem}.hero p{margin:.3rem 0 0;opacity:.9}
.kpi{background:#fff;border-radius:14px;padding:.9rem 1.1rem;box-shadow:0 2px 10px rgba(61,61,143,.10);border-left:5px solid #E8A33D}
.kpi .v{font-size:1.7rem;font-weight:700;color:#3D3D8F}.kpi .l{font-size:.82rem;color:#5b6080}.kpi .s{font-size:.72rem;color:#8a8fa3}
.note{background:#FFF7E8;border-left:4px solid #E8A33D;padding:.6rem .9rem;border-radius:8px;font-size:.88rem;margin:.5rem 0}
.tag{display:inline-block;padding:2px 9px;border-radius:20px;font-size:.72rem;background:#EEF0FB;color:#3D3D8F;margin-right:4px}
h2,h3{color:#3D3D8F}
@media (max-width:800px){.hero h1{font-size:1.3rem}.kpi .v{font-size:1.3rem}}
</style>"""
st.markdown(CSS, unsafe_allow_html=True)

@st.cache_data
def D():
    return dict(pub=dl.load("publications_aiu"), grad=dl.load("graduates_aiu"), snap=dl.load("snapshot_aiu"), cmp=dl.load("publications_comparison"),
                nat=dl.load("national_context"), gaps=dl.load("data_gaps"), src=pd.read_csv(ROOT / "data" / "sources.csv"))
d = D()
snap_v = dict(zip(d["snap"].indicator, d["snap"].value))

def kpi(col, v, l, s=""):
    col.markdown(f'<div class="kpi"><div class="v">{v}</div><div class="l">{l}</div><div class="s">{s}</div></div>', unsafe_allow_html=True)
def note(t): st.markdown(f'<div class="note">{t}</div>', unsafe_allow_html=True)
def hero(t, sub): st.markdown(f'<div class="hero"><h1>{t}</h1><p>{sub}</p></div>', unsafe_allow_html=True)
def show(fig, key): st.plotly_chart(fig, width="stretch", key=key)

PAGES = ["Басты бет", "Университет туралы", "Жүйелік модель", "Сандық талдау", "SWOT талдауы", "PEST талдауы", "Мәселелерді талдау",
         "Баламалы шешімдерді салыстыру", "Болжамдау", "Стратегиялық жоспар", "Дереккөздер және деректер сапасы", "Есептерді экспорттау"]
with st.sidebar:
    st.image(str(ROOT / "assets" / "logo.png"), width=170)
    st.markdown("### AIU Strategic Analytics")
    st.caption("Университеттің стратегиялық дамуын талдау және басқарушылық шешімдерді қолдау жүйесі")
    page = st.radio("Навигация", PAGES, label_visibility="collapsed", key="nav")
    st.markdown("---"); st.caption("Орындаған: Сембек Әлішер · ИС24A\nТексерген: Тасболатұлы Нұрболат\nSATPR 122252-1-SRSP · 2026")

# ------------------------------------------------------------------ 1
if page == PAGES[0]:
    hero("Астана халықаралық университетіне жүйелік талдау", "Аралық бақылау №2 · Жүйелік талдау және шешім қабылдау теориясы · барлық есептеулер Python-да орындалған")
    pub = d["pub"]; c = st.columns(5)
    kpi(c[0], f"{snap_v['Студенттердің жалпы саны']:,.0f}".replace(",", " "), "Студенттер", "Univision.kz, күні көрсетілмеген кесінді")
    kpi(c[1], f"{snap_v['ППС жалпы саны']:.0f}", "Оқытушылар (ППС)", f"Студент/ППС = {snap_v['Студенттердің жалпы саны']/snap_v['ППС жалпы саны']:.1f}")
    kpi(c[2], f"{snap_v['2026/27 жылғы грант иегерлері (ЖОО коды 185)']:.0f}".replace(".0", ""), "Грант иегерлері 2026/27", "ҚР ҒЖБМ PDF, автор есебі")
    kpi(c[3], f"{int(pub.works.iloc[-2])} → {int(pub.works.iloc[-1])}", "Жарияланымдар 2025 → 2026", "OpenAlex")
    kpi(c[4], f"{stt.cagr(48, 311, 3)*100:.0f} %", "Жарияланымдар CAGR 2022–2025", "формула бойынша")
    st.markdown("")
    a, b = st.columns([3, 2])
    with a: show(ch.pub_dynamics(pub), "home1")
    with b:
        st.subheader("Негізгі қорытындылар")
        r = pa.priority_problem(); rk = dm.consensus()
        st.markdown(f"- **Басым мәселе:** {r['мәселе']} (PI = {r['PI']}).\n- **Ұсынылатын шешім:** {rk.index[0]} және {rk.index[1]} — екі кезеңді модель (Борда балы бірдей көшбасшылар).\n- **SWOT баланс:** ішкі {sw.totals(sw.swot_df())['ішкі_баланс']:+.2f}; сыртқы {sw.totals(sw.swot_df())['сыртқы_баланс']:+.2f}.\n- **Деректер олқылары:** студент динамикасы, грант қатарлары, қаржы — «Дерек қолжетімсіз».")
        note("Сараптамалық баллдар мен KPI мақсаттары — зерттеу ұсынысы, AIU ресми бекіткен көрсеткіштер емес.")
    st.subheader("Тапсырма талаптарының орындалуы")
    st.dataframe(pd.DataFrame({"№": range(1, 9), "Талап": ["Университеттің жалпы сипаттамасы", "Университетті жүйе ретінде талдау", "Сандық көрсеткіштерді талдау", "SWOT", "PEST", "≥ 5 мәселе, Исикава/ағаш", "≥ 3 баламалы шешім", "5 жылдық ұсыныстар"],
        "Бөлім": PAGES[1:3] + [PAGES[3], PAGES[4], PAGES[5], PAGES[6], PAGES[7], PAGES[9]], "Статус": ["✔ орындалды"] * 8}), hide_index=True, width="stretch")

# ------------------------------------------------------------------ 2
elif page == PAGES[1]:
    hero("Университет туралы", "Тарихы, миссиясы, стратегиялық бағыттары, құрылымы және қызмет бағыттары")
    t1, t2, t3 = st.tabs(["Тарих және миссия", "Құрылым", "Қызмет бағыттары"])
    with t1:
        st.markdown("""**Тарихи кезеңдер** *(дереккөз: S14, S07, S01)*
- **2018** — AIU құрылды; бастапқы база — Астана халықаралық ғылыми кешенінің ғылыми институттары мен орталықтары (S14, орташа сенім).
- **2019** — алғашқы түлектер; институционалдық аккредиттеудің алғашқы шешімі — 24.06.2019 (S07).
- **2022** — қайта институционалдық аккредиттеу (18.06.2022), қолданыс мерзімі **17.06.2027** дейін (S07).
- **2025–2026** — бағдарламалық аккредиттеу аудиттері (IQAA, S13); QS Asia 2026: Орталық Азияда 73/455, әлемдік 1401–1500 тобы (S08, S09).""")
        c1, c2 = st.columns(2)
        c1.info("**Миссиясы (S01):** білім мен құзыреттіліктің жоғары деңгейін қамтамасыз ету, адамгершілігі жоғары әлем азаматтарын тәрбиелеу, академиялық үздіктік, зерттеу және инновация арқылы елге және әлемге қызмет ету.")
        c2.info("**Пайымы (S01):** Еуразия кеңістігі үшін білім, зерттеу және инновация жасайтын және таратушы, Еуразияның үздік 20 университетінің қатарындағы заманауи жаһандық университет.")
        st.markdown("**Басым даму бағыттары (S01):** бакалавр/магистр/PhD кадрларын даярлау; экономика талаптарына сай түлектер; іргелі және қолданбалы зерттеулер; жұмыс берушілерді тарту; шетелдік ғалымдарды тарту; Еуразиялық ғылыми-білім кеңістігіне интеграция; студент/оқытушы академиялық алмасуы; **University 4.0** моделі.")
    with t2:
        show(ch.org_chart(), "org"); note("Ректордың аты және ресми құрылымдық схема ашық дереккөзде расталмады — «Дерек қолжетімсіз». Диаграмма тек расталған бағдарлама атауларына негізделген.")
    with t3:
        show(ch.structure_chart(d["snap"]), "struct")
        st.markdown("**Білім беру:** 51 бакалавриат, 28 ғыл.-пед. магистратура, 12 PhD бағдарламасы (S04). **Ғылым:** OpenAlex бойынша 1 201 жұмыс, 3 041 дәйексөз. **Халықаралық:** БЛКУ филиалы (100 грант иегері, S06), 2025 жылғы швейцариялық институтпен меморандум. **Цифрландыру:** Data Science, ИС бағдарламалары, University 4.0 бағыты.")

# ------------------------------------------------------------------ 3
elif page == PAGES[2]:
    hero("Жүйелік модель", "AIU — ашық күрделі әлеуметтік-экономикалық жүйе: кіріс, процесс, шығыс, кері байланыс")
    tabs = st.tabs(["IPO", "Ішкі жүйелер", "Кері байланыс", "Мүдделі тараптар", "Әсер таралуы"])
    with tabs[0]:
        show(ch.ipo(), "ipo")
        c = st.columns(3)
        c[0].markdown("**Басқарушы әсерлер**\n" + "\n".join(f"- {x}" for x in sm.CONTROLS)); c[1].markdown("**Сыртқы факторлар**\n" + "\n".join(f"- {x}" for x in sm.EXTERNAL)); c[2].markdown("**Шектеулер**\n" + "\n".join(f"- {x}" for x in sm.CONSTRAINTS))
        st.markdown("**Жүйе шекарасы:** университет (бағдарламалар, ППС, студенттер, ғылым, әкімшілік, ИТ). Шекарадан тыс: мемлекет, еңбек нарығы, шетелдік ЖОО, рейтинг және аккредиттеу агенттіктері, отбасылар.")
    with tabs[1]:
        show(ch.system_graph(), "sg"); st.dataframe(pd.DataFrame(sm.EDGES, columns=["Бастау", "Соңы", "Байланыс", "Таңба", "Күш"]), hide_index=True, width="stretch")
        st.subheader("Желілік көрсеткіштер (NetworkX)"); st.dataframe(sm.centrality_table(), hide_index=True, width="stretch")
    with tabs[2]:
        show(ch.feedback_chart(), "fb"); st.markdown("**Басқарушылық кері байланыс:** " + " → ".join(sg.FEEDBACK_LOOP))
    with tabs[3]:
        show(ch.stakeholder_chart(), "sh"); st.dataframe(sm.stakeholder_table(), hide_index=True, width="stretch")
    with tabs[4]:
        s0 = st.selectbox("Шешім қабылданатын ішкі жүйе", list(sm.SUBSYSTEMS)); dec = st.slider("Әсердің әлсіреуі (қадам сайын)", 0.2, 0.9, 0.5)
        r = sm.impact_propagation(s0, 3, dec); st.dataframe(r, hide_index=True, width="stretch")
        import plotly.express as px; show(px.bar(r, x="ішкі жүйе", y="әсер индексі", color_discrete_sequence=[ch.BRAND]), "prop")
        note("Әсер индексі = Σ(жол салмағы/3 × әлсіреу^қадам) — граф негізінде есептелген салыстырмалы бағалау.")

# ------------------------------------------------------------------ 4
elif page == PAGES[3]:
    hero("Сандық көрсеткіштерді талдау", "Динамика, өсу қарқыны, CAGR, үлестер, қатынастар және Астана ЖОО-мен салыстыру")
    pub = d["pub"]; y0, y1 = st.slider("Жылдар аралығы", 2018, 2026, (2022, 2025))
    sub = pub[(pub.year >= y0) & (pub.year <= y1)].reset_index(drop=True)
    t = st.tabs(["Жарияланымдар", "Түлектер", "Контингент және ППС", "Салыстыру", "Қатынастар", "Деректер олқылары"])
    with t[0]:
        c = st.columns(2)
        with c[0]: show(ch.pub_dynamics(sub), "p1")
        with c[1]: show(ch.growth_chart(pub), "p2")
        st.dataframe(stt.dynamics_table(sub, "works"), hide_index=True, width="stretch")
        if len(sub) > 1 and sub.works.iloc[0] > 0:
            s = stt.summary_stats(pub, "works", y0, y1); st.json({k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items()})
            st.code(stt.worked_example(s["бастапқы мән"], s["соңғы мән"], y1 - y0), language="text")
        st.markdown("**Формулалар:** Δ = yₜ − yₜ₋₁; T = yₜ/yₜ₋₁·100 %; Tпр = T − 100; CAGR = (yₙ/y₀)^(1/n) − 1.")
        note("2026 жыл — толық емес жыл болуы мүмкін (индекстеу). Өсімнің бір бөлігі аффилиацияны тану жақсаруына байланысты болуы мүмкін.")
    with t[1]:
        show(ch.graduates_chart(d["grad"]), "g1"); st.dataframe(stt.dynamics_table(d["grad"], "graduates"), hide_index=True, width="stretch")
        g = d["grad"]; st.caption(f"Түлектер CAGR 2020–2025: {stt.cagr(15, 1118, 5)*100:.1f} % (2020 жыл — төмен база, COVID және бағдарламалар ерекшелігі: гипотеза). Дереккөз: Univision.kz (S04).")
    with t[2]:
        show(ch.structure_chart(d["snap"]), "s1")
        sh = stt.shares({"Бакалавриат": 6721, "Магистратура": 226, "Докторантура": 31}); st.dataframe(sh.round(2), width="stretch")
        st.markdown("Студенттер, гранттар үшін жылдық қатар ашық дереккөзде жоқ → тек бір кесінді + 2026/27 грант иегерлері (2 019).")
        st.dataframe(d["nat"], hide_index=True, width="stretch")
    with t[3]:
        show(ch.compare_chart(d["cmp"]), "c1"); st.dataframe(stt.compare_universities(d["cmp"]), hide_index=True, width="stretch")
        note("OpenAlex аффилиациясына негізделген; ЖОО көлемі әртүрлі, сондықтан абсолюттік емес, өсу қарқыны салыстырылады.")
    with t[4]:
        st.dataframe(stt.key_ratios(d["snap"], pub), hide_index=True, width="stretch")
        note("Корреляциялық талдау жүргізілмеді: сәйкес жылдық қатарлар саны жеткіліксіз (n < 8).")
    with t[5]:
        st.dataframe(d["gaps"], hide_index=True, width="stretch")

# ------------------------------------------------------------------ 5
elif page == PAGES[4]:
    hero("SWOT талдауы", "Күшті/әлсіз жақтар, мүмкіндіктер, қауіптер — сандық модель және TOWS")
    note("Салмақтар мен баллдар сауалнамадан алынбаған — олар зерттеушінің сараптамалық болжамдары. Төмендегі кестеде өзгертуге болады.")
    base = sw.swot_df()
    ed = st.data_editor(base[["id", "тип", "фактор", "салмақ_шикі", "балл"]], hide_index=True, width="stretch", disabled=["id", "тип", "фактор"], key="swed",
                        column_config={"балл": st.column_config.NumberColumn(min_value=1, max_value=5), "салмақ_шикі": st.column_config.NumberColumn(min_value=1, max_value=10)})
    full = sw.score(base.drop(columns=["салмақ", "өлшенген_балл", "басымдық"]).assign(салмақ_шикі=ed.салмақ_шикі.values, балл=ed.балл.values))
    c = st.columns(2)
    with c[0]: show(ch.swot_chart(full), "sw1")
    with c[1]:
        tt = sw.totals(full); st.metric("Ішкі баланс: S − (6−W)", f"{tt['ішкі_баланс']:+.2f}"); st.metric("Сыртқы баланс: O − (6−T)", f"{tt['сыртқы_баланс']:+.2f}")
    names = {"S": "Күшті жақтары (Strengths)", "W": "Әлсіз жақтары (Weaknesses)", "O": "Мүмкіндіктері (Opportunities)", "T": "Қауіптері (Threats)"}
    for k, v in names.items():
        with st.expander(v, expanded=(k == "S")):
            st.dataframe(full[full.тип == k][["id", "фактор", "негіздеме", "дереккөз", "салмақ", "балл", "өлшенген_балл", "басымдық", "салдар"]], hide_index=True, width="stretch")
    st.subheader("TOWS матрицасы")
    cols = st.columns(2)
    for i, (k, v) in enumerate(sw.TOWS.items()):
        with cols[i % 2]: st.markdown(f"**{k}-стратегиялар**\n" + "\n".join(f"- {x}" for x in v))

# ------------------------------------------------------------------ 6
elif page == PAGES[5]:
    hero("PEST талдауы", "Саяси, экономикалық, әлеуметтік, технологиялық факторлар")
    note("Бағалар — сараптамалық болжам. Приоритет = ықтималдық × күш × горизонт коэффициенті (қысқа 1,0; орта 0,8; ұзақ 0,6). Оларды өзгертіңіз.")
    base = pe.pest_df().sort_values("id")
    ed = st.data_editor(base[["id", "санат", "фактор", "ықтималдық", "күш", "горизонт", "бағыт"]], hide_index=True, width="stretch", disabled=["id", "санат", "фактор", "горизонт", "бағыт"], key="peed",
                        column_config={"ықтималдық": st.column_config.NumberColumn(min_value=1, max_value=5), "күш": st.column_config.NumberColumn(min_value=1, max_value=5)})
    full = pe.pest_df({r.id: (r.ықтималдық, r.күш) for r in ed.itertuples()})
    c = st.columns(2)
    with c[0]: show(ch.pest_heat(full), "ph")
    with c[1]: show(ch.pest_rank(full), "pr")
    st.dataframe(full[["рейтинг", "id", "санат", "фактор", "ықтималдық", "күш", "горизонт", "бағыт", "приоритет", "дереккөз"]], hide_index=True, width="stretch")
    st.dataframe(pe.category_summary(full), hide_index=True)

# ------------------------------------------------------------------ 7
elif page == PAGES[6]:
    hero("Мәселелерді талдау", "7 мәселе/тәуекел, себеп-салдар, Исикава, мәселелер ағашы, приоритет")
    with st.expander("Приоритет салмақтарын өзгерту"):
        c = st.columns(4); w = {k: c[i].slider(k, 0.0, 1.0, v, 0.05) for i, (k, v) in enumerate(pa.W.items())}
    df = pa.problems_df(w if sum(w.values()) > 0 else None)
    st.dataframe(df[["рейтинг", "id", "мәселе", "мәртебе", "ықтималдық", "маңыздылық", "шұғылдық", "басқарылымдылық", "PI", "дәлел", "дереккөз"]], hide_index=True, width="stretch")
    top = df.iloc[0]; st.success(f"Басым мәселе: **{top['мәселе']}** · PI = {top['PI']}")
    t = st.tabs(["Исикава", "Мәселелер ағашы", "Матрица", "Себеп-салдар кестесі"])
    with t[0]: show(ch.ishikawa(), "ish")
    with t[1]: show(ch.problem_tree(), "tree")
    with t[2]: show(ch.problems_matrix(df), "pm")
    with t[3]: st.dataframe(df[["id", "мәселе", "себептер", "салдарлар", "қатысушылар", "ішкі_жүйелер"]].astype(str), hide_index=True, width="stretch")
    note("«Дерек негізделген» — көрсеткіш дереккөзде бар; «Талдамалық гипотеза/Потенциалды тәуекел» — дәлел жеткіліксіз, расталуы керек.")

# ------------------------------------------------------------------ 8
elif page == PAGES[7]:
    hero("Баламалы шешімдерді салыстыру", "Басым мәселе: ғылыми дәрежелі ППС әлеуетін арттыру · WSM · TOPSIS · AHP · сезімталдық")
    X = dm.matrix()
    with st.sidebar:
        st.markdown("#### Критерий салмақтары")
        use_ahp = st.checkbox("AHP салмақтарын қолдану", False); ahp_w = dm.ahp()["weights"]
        W = {c: st.slider(f"{c} ({dm.KIND[c]})", 0.0, 1.0, float((ahp_w if use_ahp else dm.BASE_W)[c]), 0.01, key=f"w_{c}_{use_ahp}") for c in dm.CRITERIA}
    if sum(W.values()) == 0: W = dm.BASE_W
    st.markdown("**Баламалар:**"); st.dataframe(pd.DataFrame([(k, *v) for k, v in dm.DESC.items()], columns=["Балама", "Мазмұны", "Мерзім", "Ресурс", "Артықшылығы", "Тәуекел"]), hide_index=True, width="stretch")
    t = st.tabs(["Шешім матрицасы", "Weighted Sum", "TOPSIS", "Рейтинг", "Сезімталдық", "AHP", "Негіздеме"])
    N, ws = dm.wsm(X, W); R, V, tp = dm.topsis(X, W); rk = dm.ranking(W)
    with t[0]:
        st.dataframe(X, width="stretch"); st.caption("Бірліктер: " + "; ".join(f"{k}: {v}" for k, v in dm.UNITS.items()) + ". Баллдар — сараптамалық болжам; шығын — қатысты индекс (теңгемен емес).")
        st.dataframe(pd.DataFrame({"Салмақ (нормаланған)": dm.norm_weights(W).round(4), "Түрі": pd.Series(dm.KIND)}).T, width="stretch")
    with t[1]:
        st.markdown("Пайда: (x − min)/(max − min); шығын: (max − x)/(max − min); WSM = Σ wⱼ·rᵢⱼ"); st.dataframe(N.round(4), width="stretch"); st.dataframe(ws.round(4).to_frame(), width="stretch")
    with t[2]:
        st.markdown("rᵢⱼ = xᵢⱼ/√Σxᵢⱼ²; vᵢⱼ = wⱼ·rᵢⱼ; C = D⁻/(D⁺+D⁻)"); st.dataframe(R.round(4), width="stretch"); st.dataframe(V.round(4), width="stretch"); st.dataframe(tp.round(4), width="stretch")
    with t[3]:
        show(ch.wsm_chart(rk), "rk"); st.dataframe(rk, width="stretch"); st.success(f"WSM көшбасшысы: **{rk.index[0]}**")
    with t[4]:
        crit = st.selectbox("Критерий", dm.CRITERIA, index=1); show(ch.sens_chart(crit), "sn")
        st.markdown("**Монте-Карло (2 000 қайталау, салмақтар ±50 %)**"); st.dataframe(dm.monte_carlo(), width="stretch")
    with t[5]:
        a = dm.ahp(); st.dataframe(pd.DataFrame(dm.AHP_PAIRS.round(3), index=dm.CRITERIA, columns=dm.CRITERIA), width="stretch")
        st.write({"λmax": round(a["lambda_max"], 3), "CI": round(a["CI"], 4), "CR": round(a["CR"], 4)}, "CR < 0,10 → келісімділік қолайлы" if a["CR"] < .1 else "CR жоғары")
        st.dataframe(pd.Series(a["weights"]).to_frame("AHP салмағы"), width="stretch")
    with t[6]:
        cs = dm.consensus(); st.dataframe(cs, width="stretch")
        st.markdown(f"**Қорытынды:** әдістер толық келіспейді (WSM — A3, TOPSIS — A4/A1). Төрт жүйенің Борда санағы бойынша **{cs.index[0]}** және **{cs.index[1]}** тең көшбасшылар → **екі кезеңді шешім**: алдымен A1 (ішкі әлеует), параллель A3 (халықаралық бірлескен PhD). A2 — барлық жүйеде соңғы орында (қымбат және тәуекелді).")

# ------------------------------------------------------------------ 9
elif page == PAGES[8]:
    hero("Болжамдау 2027–2031", "Жарияланымдар бойынша сценарийлік болжам (пессимистік / базалық / оптимистік)")
    pub = d["pub"]; c = st.columns(3)
    dd = {n: c[i].slider(f"{n}: өсу әлсіреу коэффициенті d", 0.1, 1.0, v, 0.05) for i, (n, v) in enumerate(fc.SCENARIOS.items())}
    f = fc.forecast_table(pub, dd); show(ch.forecast_chart(pub, f), "fc")
    st.dataframe(f.pivot(index="year", columns="сценарий", values="болжам"), width="stretch")
    lf = fc.loglinear_fit(pub); st.markdown(f"**Референс:** ln y = a + b·t (2022–2026): b = {lf['b']:.3f} (95 % СА: {lf['b_low']:.2f}–{lf['b_high']:.2f}), R² = {lf['R2']:.3f}, n = {lf['n']}; тұрақты өсу ≈ {lf['implied_growth_%']:.0f} %/жыл (болжам үшін қолданылмаған — тым оптимистік экстраполяция).")
    st.markdown("**Модель:** yₜ₊₁ = yₜ·(1+gₜ), gₜ₊₁ = gₜ·d. **Шектеулер:**\n" + "\n".join(f"- {x}" for x in fc.LIMITATIONS))

# ------------------------------------------------------------------ 10
elif page == PAGES[9]:
    hero("Стратегиялық жоспар 2027–2031", "Мақсаттар, дорожная карта, Ганта, KPI, тәуекелдер, мониторинг")
    note("Барлық мақсатты KPI — зерттеу ұсынысы, AIU ресми бекіткен мақсаттар емес.")
    m = sg.measures_df(); prio = st.multiselect("Приоритет", ["Жоғары", "Орта", "Төмен"], ["Жоғары", "Орта"])
    t = st.tabs(["Стратегиялық карта", "Іс-шаралар", "Жол картасы (Ганта)", "KPI", "Тәуекелдер", "Мониторинг"])
    with t[0]: show(ch.strategy_map(), "smap"); st.dataframe(sg.goals_df(), hide_index=True, width="stretch")
    with t[1]: st.dataframe(m[m.приоритет.isin(prio)], hide_index=True, width="stretch")
    with t[2]: show(ch.gantt(m[m.приоритет.isin(prio)]), "gantt")
    with t[3]: st.dataframe(sg.kpi_df(), hide_index=True, width="stretch")
    with t[4]: show(ch.risk_matrix(sg.risks_df()), "rm"); st.dataframe(sg.risks_df(), hide_index=True, width="stretch")
    with t[5]: st.markdown("**Басқарушылық кері байланыс циклі**\n" + "\n".join(f"{x}" for x in sg.FEEDBACK_LOOP)); st.markdown("Мониторинг құралы: осы дашборд + OpenAlex автоматты жаңарту; жиілігі: айлық/тоқсандық/жылдық.")

# ------------------------------------------------------------------ 11
elif page == PAGES[10]:
    hero("Дереккөздер және деректер сапасы", "Расталған фактілер · есептелген көрсеткіштер · гипотезалар · сараптамалық бағалар")
    st.dataframe(d["src"], hide_index=True, width="stretch")
    c = st.columns(2)
    c[0].markdown("**Деректер түрлері**\n1. Расталған ресми фактілер (S01, S06, S07, S10, S12)\n2. Есептелген көрсеткіштер (CAGR, қатынастар)\n3. Аналитикалық гипотезалар (W1, M4, M7)\n4. Сараптамалық бағалар (SWOT/PEST/критерийлер)\n5. Сценарийлік болжамдар\n6. Ұсынылатын мақсатты көрсеткіштер")
    c[1].markdown("**Сапа тексерулері**\n- Теріс және бос мәндерге валидация (`validate`)\n- Жоқ деректер нөлмен емес, «Дерек қолжетімсіз»\n- 2026 толық емес жыл ескертуі\n- Univision.kz кесіндісінің күні белгісіз → ресми статистикамен салыстыру қажет")
    st.dataframe(d["gaps"], hide_index=True, width="stretch")

# ------------------------------------------------------------------ 12
else:
    hero("Есептерді экспорттау", "Excel, CSV; барлық кестелер Python есептеулерінен")
    if st.button("Excel файлын қайта құру"):
        p = ex.export_excel(); st.success(f"Құрылды: {p.name}")
    p = ex.export_excel(ROOT / "reports" / "AIU_Analytics_Results.xlsx")
    st.download_button("⬇ AIU_Analytics_Results.xlsx жүктеу", p.read_bytes(), file_name=p.name, mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    tabs = ex.build_tables(); sel = st.selectbox("Кестені алдын ала қарау / CSV", list(tabs))
    st.dataframe(tabs[sel], hide_index=True, width="stretch")
    st.download_button("⬇ CSV жүктеу", tabs[sel].to_csv(index=False).encode("utf-8-sig"), file_name=f"{sel}.csv")
    st.caption(f"Парақтар: {', '.join(tabs)}")
