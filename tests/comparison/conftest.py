"""Allow both pytest entry points to import the research-only namespace."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    import socket
    from nl2pettachainer.benchmarks.augmented import runner, worker
    from nl2pettachainer.benchmarks.transformers_backend import TransformersBackend

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected external execution")

    for owner, name in [(socket.socket, "connect"), (worker, "execute"), (runner, "reason"),
                        (runner, "invoke"), (TransformersBackend, "generate")]:
        monkeypatch.setattr(owner, name, forbidden)
