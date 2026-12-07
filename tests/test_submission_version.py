# Copyright 2026 Kai Seidenschnur
# Licensed under the Apache License, Version 2.0.

from src.version import read_app_version


def test_upstream_version_tracks_project_and_sdk_manifest(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nversion = "1.1.2"\n')
    assert read_app_version(tmp_path) == "1.1.2"
    (tmp_path / "manifest.json").write_text('{"app_version": "1.2.0"}')
    assert read_app_version(tmp_path) == "1.2.0"
