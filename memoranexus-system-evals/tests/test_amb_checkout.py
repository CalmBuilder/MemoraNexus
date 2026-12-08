"""Exercise explicit benchmark source selection using only local Git repos."""

import subprocess

import pytest

from memoranexus_system_evals.amb import ensure_checkout


def _git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


@pytest.fixture
def source_repo(tmp_path):
    repo = tmp_path / "source"
    repo.mkdir()
    _git("init", "-b", "main", cwd=repo)
    _git("config", "user.name", "Benchmark test", cwd=repo)
    _git("config", "user.email", "benchmark-test@example.invalid", cwd=repo)
    (repo / "fixture.txt").write_text("local benchmark fixture\n")
    _git("add", "fixture.txt", cwd=repo)
    _git("commit", "-m", "fixture", cwd=repo)
    return repo


def test_missing_source_does_not_create_checkout(monkeypatch, tmp_path):
    monkeypatch.delenv("AMB_REPO_URL", raising=False)
    checkout = tmp_path / "missing" / "amb"
    with pytest.raises(ValueError, match="Set AMB_REPO_URL or provide an existing"):
        ensure_checkout(checkout, "main", with_submodules=False)
    assert not checkout.parent.exists()


def test_existing_checkout_without_url_uses_local_ref(monkeypatch, source_repo):
    monkeypatch.delenv("AMB_REPO_URL", raising=False)
    assert ensure_checkout(source_repo, "main", with_submodules=False) == source_repo
    assert (source_repo / "fixture.txt").read_text() == "local benchmark fixture\n"


def test_configured_repository_is_used_instead_of_checkout_origin(monkeypatch, source_repo, tmp_path):
    checkout = tmp_path / "clone"
    monkeypatch.setenv("AMB_REPO_URL", str(source_repo))
    ensure_checkout(checkout, "main", with_submodules=False)
    _git("remote", "set-url", "origin", str(tmp_path / "wrong-origin"), cwd=checkout)
    ensure_checkout(checkout, "main", with_submodules=False)
    assert (checkout / "fixture.txt").read_text() == "local benchmark fixture\n"
