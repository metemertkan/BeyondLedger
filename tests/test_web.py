"""The site: the series and every episode page load, an episode that hasn't run shows no numbers, and only an
episode's own result files are served."""
import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from web import episodes as registry  # noqa: E402
from web.app import _html, app  # noqa: E402

client = TestClient(app)


def test_the_series_lists_every_episode_in_order():
    series = client.get("/api/series").json()
    assert [e["n"] for e in series["episodes"]] == list(range(1, 8))
    assert series["company"]["name"] == "Acme Digital" and series["rules"]
    for e in series["episodes"]:
        assert e["status"] in series["statuses"], e["n"]


def test_every_episode_has_a_question_designs_in_all_three_acts_and_measures():
    for ep in registry.EPISODES:
        page = client.get(f"/api/episodes/{ep['n']}").json()
        assert page["question"].endswith("?") and page["why"] and page["setup"] and page["measures"], ep["n"]
        assert {d["act"] for d in page["designs"]} == {1, 2, 3}, ep["n"]


def test_an_episode_that_has_not_run_shows_no_numbers():
    for ep in registry.EPISODES:
        if ep["status"] != "done":
            assert not ep["facts"] and not ep["found"], ep["n"]
            assert all(not d["result"] for d in ep["designs"]), ep["n"]
            assert "answer" not in ep, ep["n"]


def test_episode_one_lists_its_official_sources_and_its_writeup():
    page = client.get("/api/episodes/1").json()
    assert len(page["sources"]) == 5 and all(s["url"].startswith("https://") for s in page["sources"])
    assert page["has_writeup"]
    assert "MiCA" in client.get("/api/episodes/1/writeup").json()["html"]


def test_only_listed_result_files_are_served_and_unknown_episodes_404(tmp_path, monkeypatch):
    (tmp_path / "ep01").mkdir()
    (tmp_path / "ep01" / "summary.md").write_text("| a |\n| - |\n| 1 |\n", encoding="utf-8")
    (tmp_path / "secret.md").write_text("no", encoding="utf-8")
    monkeypatch.setattr(registry, "RESULTS", tmp_path)
    monkeypatch.setattr("web.app.RESULTS", tmp_path)
    assert client.get("/api/episodes/1").json()["files"] == ["ep01/summary.md"]
    assert "<table>" in client.get("/api/episodes/1/file", params={"path": "ep01/summary.md"}).json()["html"]
    assert client.get("/api/episodes/1/file", params={"path": "secret.md"}).status_code == 404
    assert client.get("/api/episodes/1/file", params={"path": "../README.md"}).status_code == 404
    assert client.get("/api/episodes/8").status_code == 404


def test_links_into_results_open_in_the_viewer_and_code_links_go_to_github():
    assert 'data-result="ep01/summary.md"' in _html("[table](results/ep01/summary.md)")
    assert 'href="https://github.com/metemertkan/BeyondLedger/tree/main/scripts"' in _html("[code](scripts)")
