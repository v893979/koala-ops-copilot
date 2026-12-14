"""Unit tests for tools. They run offline: no model, no cloud."""

from ops_copilot.tools.orders import list_recent_orders, lookup_order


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
