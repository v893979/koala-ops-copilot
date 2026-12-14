import pytest


class FakeToolContext:
    """Just enough of ToolContext for unit tests: a state dict."""

    def __init__(self, customer_id="C-001"):
        self.state = {"user:customer_id": customer_id} if customer_id else {}


@pytest.fixture
def ctx():
    return FakeToolContext()


@pytest.fixture
def make_ctx():
    return FakeToolContext
