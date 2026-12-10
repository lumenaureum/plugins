import importlib

from _pytest.fixtures import FixtureFunctionDefinition

def bring(module, into, names=()):

    exact = {n for n in names if not n.endswith("*")}
    prefixes = tuple(n[:-1] for n in names if n.endswith("*"))
    m = importlib.import_module(module)
    found = []
    for k, v in vars(m).items():
        if isinstance(v, FixtureFunctionDefinition):
            into.setdefault(k, v)
        elif k in exact or (prefixes and k.startswith(prefixes)) or (k.startswith("test_") and any(
                getattr(mk, "name", "") == "needs_plugin" for mk in getattr(v, "pytestmark", ()))):
            into[k] = v
            found.append(k)
    assert found, f"{module} has no needs_plugin test: drop this file"
    return found

