import json
import sqlite3
from pathlib import Path

import pytest

import catalog_env as K
from test_385 import FIX_PASSWORD, MOVED, _alerts, _fixture_app, _sign_in, running, text

pytestmark = pytest.mark.real_clock("the list's dates, the local HTTPS server's certificate, and the two-factor codes "
                                    "are checked against the real clock")
REPO = Path(__file__).resolve().parent.parent
SOURCE = json.loads((REPO / "catalog.json").read_text())

@pytest.fixture
def shop(tmp_path, monkeypatch):
    K.use_test_key(monkeypatch)
    s = K.Shop(tmp_path, monkeypatch)
    yield s
    s.close()

def _restart(tmp_path, monkeypatch, copy=False):

    A, c = _fixture_app(tmp_path, monkeypatch, copy)
    import plugin_install
    monkeypatch.setattr(plugin_install, "app_version", lambda: "1.8.4")
    _sign_in(A, c)
    return A, c

def _offer_all(shop):
    out = []
    for e in SOURCE["plugins"]:
        files = {f"{e['name']}.py": (REPO / "plugins" / f"{e['name']}.py").read_bytes()}
        got = shop.offer(e["name"], files, version=e["version"], title=e["title"], about=e["about"],
                         min_app=e["min_app"])
        out.append(dict(got, price=e["price"]))
    return out

def test_the_four_are_added_again_from_the_list_and_find_their_records(shop, tmp_path, monkeypatch):
    monkeypatch.delenv("CRM_PLUGIN_DIRS", raising=False)
    A, c = _restart(tmp_path, monkeypatch, copy=True)
    assert _alerts(c).count("Dismiss") == 4 and not set(MOVED) & running(A)
    shop.publish(K.catalog(_offer_all(shop)))
    K.browse(c)
    page = text(c.get("/settings/plugins", environ_base=K.E))
    for e in SOURCE["plugins"]:
        assert f"Add {e['title']}" in page and e["min_app"] == "1.8.4", e["name"]
        assert c.get(f"/settings/plugins/catalog/{e['name']}", environ_base=K.E).status_code == 200
    for e in SOURCE["plugins"]:
        K.add_listed(A, c, e["name"], password=FIX_PASSWORD)
        assert f"Added {e['name']} {e['version']}. It is on, as it was before." in K.notice(c), K.notice(c)
    assert "Dismiss" not in _alerts(c)
    A, c = _restart(tmp_path, monkeypatch)
    assert set(MOVED) <= running(A) and not A.PLUGIN_ERRORS, A.PLUGIN_ERRORS
    assert "Camera body" in text(c.get("/equipment", environ_base=K.E))
    assert "Second Shooter" in text(c.get("/crew", environ_base=K.E))
    for url in ("/settings/prints", "/prints/review", "/settings/calendar-send"):
        assert c.get(url, environ_base=K.E).status_code == 200, url
    assert "now a plugin you add" not in _alerts(c)
    assert [q["path"] for q in shop.requests][0] == K.FIRST

def test_each_plugin_makes_exactly_the_tables_the_core_keeps_for_it(tmp_path, monkeypatch):

    import re
    from helpers import fresh_modules
    for k, v in (("CRM_DB", "crm.db"), ("CRM_STORAGE_CFG", "storage.json"), ("CRM_PHOTOS_ROOT", "photos")):
        monkeypatch.setenv(k, str(tmp_path / v))
    fresh_modules()
    import app as A
    base = "CREATE TABLE sessions (id INTEGER PRIMARY KEY); CREATE TABLE expenses (id INTEGER PRIMARY KEY);"

    def tables(sql):
        con = sqlite3.connect(":memory:")
        con.executescript(base + sql)
        return {t: [r[1:6] for r in con.execute(f"PRAGMA table_info({t})")]
                for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'")
                if t not in ("sessions", "expenses")}
    made = {}
    for n in ("equipment", "crew", "calendar_send"):
        src = (REPO / "plugins" / f"{n}.py").read_text()
        sql = re.search(r'ctx\.migrate\("""(.*?)"""\)', src, re.S).group(1)
        made.update(tables(sql))
    assert made == tables(A.KEPT_PLUGIN_TABLES)

