"""Playwright: жұмыс істеп тұрған дашбордтың нақты скриншоттары. Қолдану: python take_screenshots.py [порт]"""
import sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else "8599"
OUT = Path("screenshots/dashboard"); OUT.mkdir(parents=True, exist_ok=True)
PAGES = ["Басты бет", "Университет туралы", "Жүйелік модель", "Сандық талдау", "SWOT талдауы", "PEST талдауы", "Мәселелерді талдау",
         "Баламалы шешімдерді салыстыру", "Болжамдау", "Стратегиялық жоспар", "Дереккөздер және деректер сапасы", "Есептерді экспорттау"]
TABS = {"Университет туралы": ["Құрылым", "Қызмет бағыттары"], "Жүйелік модель": ["Ішкі жүйелер", "Кері байланыс", "Мүдделі тараптар"],
        "Сандық талдау": ["Түлектер", "Контингент және ППС", "Салыстыру", "Қатынастар"], "Мәселелерді талдау": ["Исикава", "Мәселелер ағашы", "Матрица"],
        "Баламалы шешімдерді салыстыру": ["Weighted Sum", "TOPSIS", "Рейтинг", "Сезімталдық", "AHP", "Негіздеме"], "Стратегиялық жоспар": ["Іс-шаралар", "Жол картасы (Ганта)", "KPI", "Тәуекелдер"]}
def main():
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1500, "height": 2300})
        pg.goto(f"http://localhost:{PORT}"); pg.wait_for_selector("text=AIU Strategic Analytics", timeout=60000); n = 0
        for i, name in enumerate(PAGES, 1):
            pg.locator(f'[data-testid="stSidebar"] label:has-text("{name}")').first.click(); time.sleep(5); n += 1
            pg.screenshot(path=str(OUT / f"{i:02d}_{name.split()[0]}_0.png"), full_page=True)
            for j, t in enumerate(TABS.get(name, []), 1):
                pg.get_by_role("tab", name=t).first.click(); time.sleep(3.5)
                pg.screenshot(path=str(OUT / f"{i:02d}_{name.split()[0]}_{j}.png"), full_page=True); n += 1
        b.close()
    print("скриншот:", n)
main()
