import threading

import pytest

from src import calendar_store
from src.api import make_server


@pytest.fixture(scope="session")
def users():
    return calendar_store.load()


@pytest.fixture()
def server(users):
    srv = make_server(users=users, port=0)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
    srv.server_close()
