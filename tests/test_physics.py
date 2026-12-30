"""Unit tests for Glidify kinetic scroll physics engine."""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.config import AppSettings
from core.physics import ScrollPhysicsEngine


def test_disabled_engine_passes_through():
    eng = ScrollPhysicsEngine()
    settings = AppSettings(enabled=False)
    assert eng.on_input(120, False, False, settings) is False
    assert eng.total_intercepted == 0
    assert eng.update(0.016, settings) == (0, 0)


def test_trackpad_deadzone_swallows_jitter():
    eng = ScrollPhysicsEngine()
    settings = AppSettings(trackpad_mode=True, trackpad_deadzone=2.0)
    assert eng.on_input(1, False, True, settings) is True
    assert eng.vertical.is_gliding is False
    assert eng.update(0.016, settings) == (0, 0)


def test_inversion_and_alt_boost():
    eng_normal = ScrollPhysicsEngine()
    eng_boost = ScrollPhysicsEngine()
    settings = AppSettings(invert_vertical=True, invert_horizontal=True)

    eng_normal.on_input(120, False, False, settings, alt_boost=False)
    eng_boost.on_input(120, False, False, settings, alt_boost=True)

    assert eng_normal.vertical.velocity < 0
    assert abs(eng_boost.vertical.velocity) == abs(eng_normal.vertical.velocity) * 2.0

    eng_normal.on_input(100, True, False, settings)
    assert eng_normal.horizontal.velocity < 0


def test_direction_reversal_cancels_prior_momentum():
    eng = ScrollPhysicsEngine()
    settings = AppSettings()
    eng.on_input(120, False, False, settings)
    assert eng.vertical.velocity > 0
    eng.on_input(-120, False, False, settings)
    assert eng.vertical.velocity < 0


def test_apple_glide_decays_to_rest():
    eng = ScrollPhysicsEngine()
    settings = AppSettings(easing_curve="appleGlide", friction=0.90)
    eng.on_input(120, False, False, settings)

    total_emitted = 0
    for _ in range(400):
        v, _ = eng.update(0.016, settings)
        total_emitted += v
        if not eng.vertical.is_gliding:
            break

    assert total_emitted > 0
    assert eng.vertical.is_gliding is False
    assert eng.vertical.velocity == 0.0


def test_spring_and_linear_curves_terminate():
    for curve in ("spring", "linear"):
        eng = ScrollPhysicsEngine()
        settings = AppSettings(easing_curve=curve)
        eng.on_input(120, False, False, settings)
        steps = 0
        for _ in range(600):
            eng.update(0.016, settings)
            steps += 1
            if not eng.vertical.is_gliding:
                break
        assert eng.vertical.is_gliding is False, f"{curve} curve did not settle"
        assert steps > 0


def test_dt_clamping_prevents_explosions():
    eng_huge = ScrollPhysicsEngine()
    eng_clamped = ScrollPhysicsEngine()
    settings = AppSettings(easing_curve="appleGlide")
    eng_huge.on_input(120, False, False, settings)
    eng_clamped.on_input(120, False, False, settings)

    assert eng_huge.update(10.0, settings) == eng_clamped.update(0.033, settings)
