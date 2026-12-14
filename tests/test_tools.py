"""Unit tests for tools. They run offline: no model, no cloud."""

from ops_copilot.tools.actions import create_return_label, issue_refund
from ops_copilot.tools.orders import list_recent_orders, lookup_order
from ops_copilot.tools.policies import search_policies


def test_lookup_own_order(ctx):
    r = lookup_order("KO-10042", ctx)
    assert r["status"] == "found"
    assert r["order"]["sku"] == "JKT-RAIN-M"
    assert ctx.state["last_order_id"] == "KO-10042"


def test_cannot_see_other_customers_order(ctx):
    # KO-10044 belongs to C-002. The model may ask; the tool must refuse.
    assert lookup_order("KO-10044", ctx)["status"] == "not_found"


def test_no_customer_in_session(make_ctx):
    assert lookup_order("KO-10042", make_ctx(None))["status"] == "error"


def test_recent_orders_sorted(ctx):
    orders = list_recent_orders(ctx)["orders"]
    dates = [o["order_date"] for o in orders]
    assert dates == sorted(dates, reverse=True)


def test_policy_search_cites_source():
    r = search_policies("can I return a sale item")
    assert r["status"] == "found"
    assert r["passages"][0]["source"] == "returns.md"
    assert "14 days" in r["passages"][0]["text"]


def test_refund_rules(ctx):
    assert issue_refund("KO-10042", 20, "zip broken", ctx)["status"] == "issued"
    assert issue_refund("KO-10057", 20, "late", ctx)["status"] == "rejected"   # shipped
    assert issue_refund("KO-10042", 500, "x", ctx)["status"] == "rejected"     # > total
    assert issue_refund("KO-10041", 300, "x", ctx)["status"] == "escalate"     # > hard limit
    assert len(ctx.state["refunds"]) == 1


def test_return_label_only_for_delivered(ctx):
    assert create_return_label("KO-10041", ctx)["status"] == "created"
    assert create_return_label("KO-10063", ctx)["status"] == "rejected"
