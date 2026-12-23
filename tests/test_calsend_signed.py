import plugin_guard
from fake_calendars import FakeGoogle, rsa_key_json
from helpers import add_signed_plugin, fresh_modules, signed_in_client
from conftest import PLUGINS
from test_264_160 import _studio, run
from test_calsend_plugin import _setup_google

def test_the_signed_package_sends_to_the_calendar(tmp_path, monkeypatch):
    monkeypatch.undo()
    for k, v in (("CRM_DB", "crm.db"), ("CRM_STORAGE_CFG", "storage.json"), ("CRM_PHOTOS_ROOT", "photos"),
                 ("CRM_GALLERY_ROOT", "galleries")):
        monkeypatch.setenv(k, str(tmp_path / v))
    monkeypatch.delenv("CRM_PLUGIN_DIRS", raising=False)
    fresh_modules()
    import app as A
    c = signed_in_client(A)
    add_signed_plugin(A, monkeypatch, PLUGINS / "calendar_send.py")
    assert "calendar_send" in A.ADDED and "calendar_send" not in A.FOLDER_PLUGINS
    import calsend as S
    key, public = rsa_key_json()
    g = FakeGoogle(tmp_path, public, email=key["client_email"])
    try:
        monkeypatch.setattr(S, "CA_FILE", g.cafile)
        monkeypatch.setattr(S.GoogleConnection, "TOKEN_URL", g.url + "/token")
        monkeypatch.setattr(S.GoogleConnection, "API", g.url)
        run(A, "INSERT INTO households (id, name) VALUES (1, 'Morgan')")
        _studio(A)
        assert _setup_google(c, g, key).status_code == 302
        assert len(g.live()) == 3 and not plugin_guard.blocks("calendar_send")
    finally:
        g.close()

