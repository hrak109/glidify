"""Unit tests for Glidify AppSettings config persistence."""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.config import AppSettings


def test_save_and_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path))

    s = AppSettings(step_size=180.0, friction=0.94, easing_curve="spring", invert_vertical=True)
    s.save()

    loaded = AppSettings.load()
    assert loaded.step_size == 180.0
    assert loaded.friction == 0.94
    assert loaded.easing_curve == "spring"
    assert loaded.invert_vertical is True


def test_load_supports_camel_case_and_ignores_unknown_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    cfg_path = AppSettings.get_config_path()
    cfg_path.write_text(
        json.dumps(
            {
                "stepSize": 210.0,
                "trackpadMomentum": 2.5,
                "unknownFutureFlag": True,
            }
        ),
        encoding="utf-8",
    )

    loaded = AppSettings.load()
    assert loaded.step_size == 210.0
    assert loaded.trackpad_momentum == 2.5


def test_to_camel_dict_roundtrip_keys():
    camel = AppSettings().to_camel_dict()
    assert "stepSize" in camel
    assert "easingCurve" in camel
    assert "startWithWindows" in camel
    assert "blacklistedApps" in camel


def test_save_is_atomic_and_leaves_no_tmp_file(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path))

    s = AppSettings(step_size=165.0, easing_curve="appleGlide")
    s.save()

    cfg_path = AppSettings.get_config_path()
    assert cfg_path.exists()
    assert not cfg_path.with_suffix(".json.tmp").exists()
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    assert data["step_size"] == 165.0
