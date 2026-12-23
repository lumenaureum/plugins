import importlib.util
import os
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PLUGINS = HERE.parent / "plugins"

def _core():
    if os.environ.get("LA_PUBLIC"):
        return Path(os.environ["LA_PUBLIC"]).resolve()
    for d in HERE.parents:
        if (d / "app.py").is_file() and (d / "tests" / "helpers.py").is_file():
            return d
    return HERE.parent.parent / "lumenaureum"

CORE = _core()
os.environ["CRM_TESTING"] = "1"
os.environ["CRM_PLUGIN_DIRS"] = str(PLUGINS)
sys.path[:0] = [str(CORE), str(CORE / "tests"), str(HERE)]

if (CORE / "tests") not in HERE.parents:
    _spec = importlib.util.spec_from_file_location("la_core_conftest", CORE / "tests" / "conftest.py")
    _core_conftest = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_core_conftest)
    globals().update({k: v for k, v in vars(_core_conftest).items() if not k.startswith("__")})

import flask
from helpers import HttpsClient

flask.Flask.test_client_class = HttpsClient

import clockpin as _clockpin

_core_namespaces = _clockpin._our_namespaces

def _namespaces_with_this_repo():

    out = _core_namespaces()
    saved, _clockpin._REPO = _clockpin._REPO, str(HERE.parent)
    try:
        extra = _core_namespaces()
    finally:
        _clockpin._REPO = saved
    seen = {id(d) for d in out}
    return out + [d for d in extra if id(d) not in seen]

_clockpin._our_namespaces = _namespaces_with_this_repo

@pytest.fixture(autouse=True)
def _plugins_from_this_repo(monkeypatch):

    monkeypatch.setenv("CRM_PLUGIN_DIRS", str(PLUGINS))

    import plugin_guard
    watch = plugin_guard.register
    monkeypatch.setattr(plugin_guard, "register", lambda name, path, *a, **kw: None if Path(path).resolve().is_relative_to(
        PLUGINS) else watch(name, path, *a, **kw))

