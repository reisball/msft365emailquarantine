# Copyright 2026 Kai Seidenschnur
# Licensed under the Apache License, Version 2.0.

"""Use the version stamped by the native SDK packager."""

import json
import tomllib
from pathlib import Path


def read_app_version(root: Path) -> str:
    manifest = root / "manifest.json"
    if manifest.is_file():
        return json.loads(manifest.read_text(encoding="utf-8"))["app_version"]
    with (root / "pyproject.toml").open("rb") as project:
        return tomllib.load(project)["project"]["version"]


APP_VERSION = read_app_version(Path(__file__).resolve().parents[1])
