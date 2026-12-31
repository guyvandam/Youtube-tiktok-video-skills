from tools.naming import slugify_name, next_output_dir


def test_slugify_channel_then_title():
    assert slugify_name("Kai Cenat", "GTA 6 Stream!") == "kai_cenat_gta_6_stream"


def test_next_output_dir_uses_suffix_when_folder_exists(tmp_path, monkeypatch):
    monkeypatch.setattr("tools.naming.output_root", lambda: tmp_path)
    first = next_output_dir("Kai Cenat", "GTA 6 Stream!")
    first.mkdir()
    second = next_output_dir("Kai Cenat", "GTA 6 Stream!")
    assert first.name == "kai_cenat_gta_6_stream"
    assert second.name == "kai_cenat_gta_6_stream_2"
    assert not second.exists()


def test_override_name_is_slugified(tmp_path, monkeypatch):
    monkeypatch.setattr("tools.naming.output_root", lambda: tmp_path)
    path = next_output_dir("Kai Cenat", "Ignored", override="My Folder")
    assert path.name == "my_folder"
