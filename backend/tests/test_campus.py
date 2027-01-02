from test_academic import login
from test_operations import read


def test_overview():
    client, _ = login("admin")
    assert "riders" in read(client, "operations/overview")["metrics"]
    assert login("student")[0].get("/api/v1/operations/overview").status_code == 403
