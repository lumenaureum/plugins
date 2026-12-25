import html
import re

import pytest

import prints_env as PE
from prints_env import E
from test_bugbash_prints import _orders, _paid_order

@pytest.fixture
def dl(tmp_path, monkeypatch):
    return PE.make(tmp_path, monkeypatch)

def money(e, oid, kind, cents):
    e.c.post(f"/prints/order/{oid}/payment", data={"kind": kind, "amount": f"{cents / 100:.2f}", "received": ""}, environ_base=E)

def page(e, url):
    t = html.unescape(e.c.get(url, environ_base=E, follow_redirects=True).get_data(as_text=True))
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)))

def figures(e, oid):
    with e.A.app.test_request_context():
        f = e.A.app.config["prints_figures"](oid)
        return f["paid"], f["credit"], f["balance"], e.A.app.config["prints_paid_in_full"](oid)

def test_part_of_it_given_back(dl):
    e = dl
    o = _paid_order(e)
    total = figures(e, o["id"])[0]
    money(e, o["id"], "refund", 200)
    assert figures(e, o["id"]) == (total - 200, 200, 0, True)
    assert _orders(e)[0]["state"] == "paid"
    p = page(e, f"/prints/order/{o['id']}")
    assert "Refunded, not owed $2.00" in p and "Balance $0.00" in p
    assert "$2.00 of it refunded" in page(e, f"/prints/order/{o['id']}/invoice")

def test_all_of_it_given_back_and_twice(dl):
    e = dl
    o = _paid_order(e)
    total = figures(e, o["id"])[0]
    money(e, o["id"], "refund", 200)
    money(e, o["id"], "refund", total - 200)
    assert figures(e, o["id"]) == (0, total, 0, False)
    today = page(e, "/")
    assert "refunded in full. Cancel it if nothing is printed" in today and "waiting for payment" not in today
    assert "to pay" not in page(e, f"/prints/order/{o['id']}/invoice").split("How to pay")[0]
    con = e.A.connect()
    con.execute("UPDATE print_orders SET invoice_issued='2020-01-01'")
    con.commit()
    con.close()
    with e.A.app.test_request_context():
        e.A.app.config["prints_pass"]()
    o = _orders(e)[0]
    assert o["state"] == "invoiced" and not o["invoice_void"]
    e.c.post(f"/prints/order/{o['id']}/cancel", data={"lab": "not_ordered"}, environ_base=E)
    assert _orders(e)[0]["state"] in ("canceled", "invoiced")

def test_more_than_the_price_paid_and_the_extra_given_back(dl):
    e = dl
    o = _paid_order(e)
    total = figures(e, o["id"])[0]
    money(e, o["id"], "payment", 150)
    assert figures(e, o["id"])[2] == -150
    money(e, o["id"], "refund", 150)
    assert figures(e, o["id"]) == (total, 0, 0, True)

def test_the_page_and_the_apps_statement_reckon_alike(dl):
    e = dl
    P = pytest.importorskip("printorders")
    if not hasattr(P, "refund_credits"):
        pytest.skip("this Lumen Aureum has no refund line for print orders")
    o = _paid_order(e)
    money(e, o["id"], "refund", 700)
    rows = [dict(r) for r in PE.q(e, "SELECT * FROM print_payments WHERE voided IS NULL ORDER BY received, id")]
    assert sum(P.refund_credits(rows, figures(e, o["id"])[0] + 700)) == figures(e, o["id"])[1] == 700

