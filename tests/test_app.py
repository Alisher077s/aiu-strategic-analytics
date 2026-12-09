import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["Басты бет", "Университет туралы", "Жүйелік модель", "Сандық талдау", "SWOT талдауы", "PEST талдауы", "Мәселелерді талдау",
         "Баламалы шешімдерді салыстыру", "Болжамдау", "Стратегиялық жоспар", "Дереккөздер және деректер сапасы", "Есептерді экспорттау"]

@pytest.fixture(scope="module")
def app():
    return AppTest.from_file("../app.py", default_timeout=90).run()

def test_home_loads(app):
    assert not app.exception and len(app.sidebar.radio[0].options) == 12

@pytest.mark.parametrize("page", PAGES)
def test_page_renders(app, page):
    app.sidebar.radio[0].set_value(page).run()
    assert not app.exception, [e.value for e in app.exception]
