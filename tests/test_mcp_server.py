import importlib.util
from pathlib import Path


def _load(tmp_path, monkeypatch):
    monkeypatch.setenv("TICKET_STORE", str(tmp_path / "t.json"))
    path = Path(__file__).parent.parent / "mcp_servers" / "ticketing_server.py"
    spec = importlib.util.spec_from_file_location("ticketing_server", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_ticket_round_trip(tmp_path, monkeypatch):
    srv = _load(tmp_path, monkeypatch)
    t = srv.create_ticket("Refund over limit", "Customer wants AUD 300", "urgent", "KO-10041")
    assert t["priority"] == "normal"  # invalid priority is normalised
    assert srv.get_ticket(t["ticket_id"].lower())["order_id"] == "KO-10041"
    assert srv.get_ticket("TK-NOPE")["status"] == "not_found"
