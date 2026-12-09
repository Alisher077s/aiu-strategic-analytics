"""Деректерді құру, жүктеу және валидациялау."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, PROC = ROOT / "data" / "raw", ROOT / "data" / "processed"
MISSING = "Дерек қолжетімсіз"
RETRIEVED = "2026-12-09"

SOURCES = [
 ("S01","AIU ресми сайты: Университет туралы","Astana International University","https://www.aiu.kz/about?lang=en","Дата жоқ","2026","Миссия, пайымы, басым бағыттар","мәтін","Жоғары (бастапқы ресми)","Құрылымдық және сандық деректер бетте жоқ"),
 ("S02","OpenAlex: AIU институты (I4403928190)","OurResearch / OpenAlex","https://api.openalex.org/institutions?search=Astana%20International%20University","2026-12-09","2018–2026","Жарияланымдар және дәйексөздер саны","жұмыс/жыл","Орташа-жоғары (агрегатор)","2026 жылы толық емес болуы және индекстеу кешігуі мүмкін; аффилиацияны автоматты тану қателері"),
 ("S03","OpenAlex: салыстырмалы ЖОО (NU, AITU, KBTU, Narxoz)","OurResearch / OpenAlex","https://api.openalex.org/institutions","2026-12-09","2021–2026","Жарияланымдар саны","жұмыс/жыл","Орташа-жоғары (агрегатор)","Аффилиация тануға тәуелді; ЖОО көлемі әртүрлі"),
 ("S04","Univision.kz: AIU профилі (ЖОО коды 185)","Univision.kz","https://univision.kz/kk/univ/120-astana-halykaralyk-universiteti/","Дата жоқ (алу күні 2026-12-09)","Күні көрсетілмеген (бір кесінді)","Студент саны, ППС, дәрежелер, білім беру бағдарламалары, түлектер","адам; бағдарлама","Орташа (үшінші тарап агрегаторы)","Есепті кезең көрсетілмеген; ресми статистикамен міндетті түрде салыстыру қажет"),
 ("S05","Univision.kz: бағдарламалар мен факультеттер","Univision.kz","https://univision.kz/kk/univ/120-astana-halykaralyk-universiteti/edu-program","Дата жоқ","2026","Білім беру бағдарламалары тізімі","бағдарлама","Орташа","Ресми тізіммен тексеру қажет"),
 ("S06","2026/27 оқу жылына білім беру гранттарының иегерлері тізімі (алдыңғы жұмыс, АРАЛЫҚ БАҚЫЛАУ 1)","ҚР Ғылым және жоғары білім министрлігі (PDF) / автор өңдеуі","materials/ → data/raw/grants_2026_prev_summary.json","2026","2026/27","AIU (ЖОО коды 185) грант иегерлері","адам","Жоғары (ресми PDF, автор есебі, SHA256 бар)","Бір жылдық кесінді; PDF сілтемесі түпнұсқада; қабылдау бұйрығы емес"),
 ("S07","EQAR/DEQAR: AIU институционалдық аккредитациясы","EQAR","https://eqar.eu/qa-results/search/by-institution/institution/?id=7345","2022-06-18","2019–2027","Аккредитация шешімдері (24.06.2019; 18.06.2022 – 17.06.2027)","шешім","Жоғары","Іздеу нәтижесі бойынша; толық мәтін қайта тексерілуі тиіс"),
 ("S08","AIU жаңалығы: QS Asia Rankings 2026","Astana International University","https://aiu.kz/news/1118?lang=en","2025-11","2026","Орталық Азия бойынша 73/455; 1401–1500 тобы","орын","Орташа (өз хабарламасы + Astana Times)","Жаңалық беті сілтеме бойынша кейін қолжетімсіз болуы мүмкін"),
 ("S09","The Astana Times: QS Asia Rankings 2026","The Astana Times","https://astanatimes.com/2025/11/qs-asia-rankings-2026-kazakhstan-marks-record-entry-with-10-universities/","2025-11","2026","Қазақстан ЖОО-ларының QS Asia нәтижесі","–","Орташа-жоғары","Екінші дереккөз"),
 ("S10","ҚР Ұлттық статистика бюросы: білім статистикасы","Стратегиялық жоспарлау және реформалар агенттігі БҰС","https://stat.gov.kz/industries/social-statistics/stat-edu-science-inno/publications/196781/","2025","2024/25","ҚР студенттер 624,5 мың; ЖОО оқытушылар 37 599","адам","Жоғары (ресми)","Ұлттық деңгей; AIU-ға тікелей қатысты емес"),
 ("S11","Univision.kz: 2025 жылғы гранттар саны","Univision.kz","https://univision.kz/kk/grant/count","2025","2025","ҚР бойынша гранттар 78 125 (бакалавриат 63 622; магистратура 12 688; PhD 1 815)","грант","Орташа","Министрлік бұйрығымен салыстыру қажет"),
 ("S12","ҚР ҒЖБМ: шетелдік студенттер","ҚР Ғылым және жоғары білім министрлігі","https://www.gov.kz/memleket/entities/sci/press/news/details/1116754","2025","2025","Шетелдік студенттер 35 075 (88 ел)","адам","Жоғары (ресми)","Ұлттық деңгей"),
 ("S14","Astana International University: IT бойынша шолу (құрылу 2018, бастапқы базасы, түлектер)","The-Tech.kz","https://the-tech.kz/vysshee-obrazovanie-v-it-obzor-na-astana-international-university/","Дата тексерілмеді","2018–2019","Құрылу жылы (2018), 14 ғылыми институт базасы, алғашқы түлектер (2019)","–","Орташа (БАҚ шолуы)","Бастапқы құжатпен (құрылтай құжаттары) салыстыру қажет"),
 ("S13","IQAA/DEQAR: AIU бағдарламалық аккредиттеу есептері","IQAA","https://backend.deqar.eu/reports/IQAA/","2026-02-27","2025–2026","Бағдарламалық аудит (6B06120, 6B04102, 7M04101 т.б.)","есеп","Жоғары","Мазмұны толық оқылған жоқ"),
]
SRC_COLS = ["source_id","title","organization","url","publication_date","data_period","indicator","unit","reliability","limitations"]

def build_processed() -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(SOURCES, columns=SRC_COLS).assign(retrieved=RETRIEVED).to_csv(ROOT/"data"/"sources.csv", index=False, encoding="utf-8-sig")
    oa = json.loads((RAW/"openalex_aiu_2026-12-09.json").read_text())["results"][0]
    pub = pd.DataFrame(oa["counts_by_year"])[["year","works_count","cited_by_count"]].sort_values("year")
    pub.columns = ["year","works","citations"]
    pub["source_id"] = "S02"; pub["note"] = ["Толық емес жыл (деректер 2026-12-09 күні алынды)" if y==2026 else "" for y in pub.year]
    pub.to_csv(PROC/"publications_aiu.csv", index=False, encoding="utf-8-sig")
    cmp = json.loads((RAW/"openalex_comparison_2026-12-09.json").read_text())
    rows = [("Astana International University", c["year"], c["works_count"]) for c in oa["counts_by_year"]]
    for k, v in cmp.items():
        rows += [(v["display_name"], c["year"], c["works_count"]) for c in v["counts_by_year"]]
    pd.DataFrame(rows, columns=["university","year","works"]).query("year>=2021").sort_values(["university","year"]).to_csv(PROC/"publications_comparison.csv", index=False, encoding="utf-8-sig")
    grad = {2019:186,2020:15,2021:77,2022:206,2023:531,2024:827,2025:1118}
    pd.DataFrame({"year":list(grad),"graduates":list(grad.values()),"source_id":"S04"}).to_csv(PROC/"graduates_aiu.csv", index=False, encoding="utf-8-sig")
    snap = [
     ("Студенттердің жалпы саны",6978,"адам","S04","Күні көрсетілмеген кесінді"),
     ("Ақылы негізде",4438,"адам","S04",""),("Грант/тегін негізде",2540,"адам","S04",""),
     ("Бакалавриат",6721,"адам","S04",""),("Магистратура",226,"адам","S04",""),("Докторантура",31,"адам","S04",""),
     ("ППС жалпы саны",505,"адам","S04",""),("PhD докторы",100,"адам","S04",""),("Ғылым докторы",28,"адам","S04",""),
     ("Профильдік доктор",1,"адам","S04",""),("Ғылым кандидаты",129,"адам","S04",""),("Магистр",241,"адам","S04",""),("Бакалавр",6,"адам","S04",""),
     ("Бакалавриат бағдарламалары",51,"бірлік","S04",""),("Докторантура PhD бағдарламалары",12,"бірлік","S04",""),("Ғылыми-педагогикалық магистратура бағдарламалары",28,"бірлік","S04",""),
     ("Түлектер жалпы (барлық уақытта)",2960,"адам","S04",""),
     ("2026/27 жылғы грант иегерлері (ЖОО коды 185)",2019,"адам","S06","Бірінші курс қабылдауы; PDF бойынша"),
     ("Пекин тіл және мәдениет университеті филиалы (KZ-CHN-185)",100,"адам","S06",""),
    ]
    pd.DataFrame(snap, columns=["indicator","value","unit","source_id","note"]).to_csv(PROC/"snapshot_aiu.csv", index=False, encoding="utf-8-sig")
    nat = [("ҚР студенттер саны, 2024/25",624500,"адам","S10"),("ҚР ЖОО оқытушылар, 2024/25",37599,"адам","S10"),
           ("ҚР шетелдік студенттер, 2025",35075,"адам","S12"),("ҚР білім гранттары, 2025",78125,"грант","S11"),
           ("ҚР бакалавриат гранттары, 2025",63622,"грант","S11"),("ҚР магистратура гранттары, 2025",12688,"грант","S11"),("ҚР докторантура гранттары, 2025",1815,"грант","S11")]
    pd.DataFrame(nat, columns=["indicator","value","unit","source_id"]).to_csv(PROC/"national_context.csv", index=False, encoding="utf-8-sig")
    # Дерек қолжетімсіз кестесі
    gaps = [("Студент саны (жылдар бойынша 2022–2026)","Ашық ресми дереккөзде жылдық қатар табылмады"),
            ("AIU гранттары 2022–2025","Тек 2026/27 кесіндісі бар"),
            ("Халықаралық жобалар, академиялық ұтқырлық саны","Ашық сандық дерек табылмады"),
            ("Түлектердің жұмысқа орналасуы","Ашық сандық дерек табылмады"),
            ("Қаржылық көрсеткіштер (кіріс/шығыс)","Ашық дерек табылмады"),
            ("Ректор және ресми ұйымдық құрылым схемасы","Ресми құрылым құжаты расталмады")]
    pd.DataFrame(gaps, columns=["indicator","status"]).assign(value=MISSING).to_csv(PROC/"data_gaps.csv", index=False, encoding="utf-8-sig")

def load(name: str) -> pd.DataFrame:
    return pd.read_csv(PROC/f"{name}.csv")

def validate(df: pd.DataFrame, numeric_cols: list[str]) -> list[str]:
    """Валидация: теріс мән, NaN және типтерді тексеру. Қателер тізімін қайтарады."""
    errs = []
    for c in numeric_cols:
        if c not in df: errs.append(f"{c}: баған жоқ"); continue
        if df[c].isna().any(): errs.append(f"{c}: бос мәндер бар")
        elif (df[c] < 0).any(): errs.append(f"{c}: теріс мән бар")
    return errs

if __name__ == "__main__":
    build_processed(); print("data/processed дайын")
