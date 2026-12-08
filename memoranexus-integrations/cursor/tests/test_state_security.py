import json

from lib.state import write_state


def test_state_write_does_not_follow_predictable_temp_symlink(monkeypatch, tmp_path):
    plugin_data = tmp_path / "plugin-data"
    state_dir = plugin_data / "state"
    state_dir.mkdir(parents=True)
    user_file = tmp_path / "user-file"
    user_file.write_text("user data")
    (state_dir / "last_recall.json.tmp").symlink_to(user_file)
    monkeypatch.setenv("CURSOR_PLUGIN_DATA", str(plugin_data))

    write_state("last_recall.json", {"status": "fake"})

    assert user_file.read_text() == "user data"
    assert json.loads((state_dir / "last_recall.json").read_text()) == {"status": "fake"}
    assert (state_dir / "last_recall.json.tmp").is_symlink()
