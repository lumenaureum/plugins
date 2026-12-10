import ast
import re
from pathlib import Path

import pytest
from core_tests import bring

PRINTS = Path(__file__).resolve().parent.parent / "plugins" / "prints.py"
PICKS_SESSIONS = re.compile(r"\b(FROM|JOIN)\s+sessions\s+s\b", re.I)
READS = "reads for the photographer, or by one session or gallery ID: publishes nothing"
REVIEWED = {"invoice_data": READS, "today_items": READS, "client_of": READS, "invoice_mail_lines": READS}
MUST_FILTER = {"refresh_offers"}

bring("test_arca_exclusive", globals(), names=(
    "test_every_publishing_route_is_guarded_or_exempt_with_a_reason",
    "test_every_guarded_route_is_refused_for_a_sealed_file_session_before_it_runs",
    "test_the_guard_answers_by_session_gallery_id_and_print_order"))

def _session_queries():
    out, stack = [], []

    class V(ast.NodeVisitor):
        def visit_FunctionDef(self, n):
            stack.append(n.name)
            self.generic_visit(n)
            stack.pop()

        def visit_Constant(self, n):
            if isinstance(n.value, str) and PICKS_SESSIONS.search(n.value):
                out.append((stack[-1] if stack else "", n.value))
    V().visit(ast.parse(PRINTS.read_text(encoding="utf-8")))
    return out

def test_every_query_in_prints_that_picks_sessions_for_publishing_leaves_sealed_file_sessions_out():
    found = _session_queries()
    unfiltered = sorted({fn for fn, sql in found if "delivery IS NULL" not in sql} - set(REVIEWED))
    assert not unfiltered, f"a query in prints.py picks sessions with no s.delivery IS NULL and no review: {unfiltered}"
    assert MUST_FILTER <= {fn for fn, sql in found if "delivery IS NULL" in sql}
    assert not set(REVIEWED) - {fn for fn, _ in found}, "a reviewed query is no longer there"

def test_the_prints_routes_are_the_ones_the_core_guards():
    import arca_session
    import test_arca_exclusive as T
    assert T.PLUGIN_ROUTES <= set(arca_session.ROUTES)
    src = PRINTS.read_text(encoding="utf-8")
    for ep in T.PLUGIN_ROUTES:
        assert f'endpoint="{ep}"' in src or f"def {ep}(" in src, ep

MUST_NOT_MISS = [
    ("The issued invoice stays as issued", "money: the lab charged more shipping than invoiced"),
    ("more than the balance, so the order now", "money: a credit owed back"),
]

@pytest.mark.parametrize("needle,why", MUST_NOT_MISS, ids=[m[1][:40] for m in MUST_NOT_MISS])
def test_a_must_not_miss_notice_in_prints_is_marked_for_a_banner(needle, why):
    src = PRINTS.read_text(encoding="utf-8").split("\n")
    at = next(i for i, l_ in enumerate(src) if needle in l_)
    branch = "\n".join(src[at:at + 8]).split("return ")[0]
    assert re.search(r"notice_refused|refused\s*=\s*True", branch), f"prints.py:{at + 1} ({why}) is a fading quiet line"

