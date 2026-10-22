"""Endpoint availability modeling uses training-only preprocessing."""

import runpy
from pathlib import Path

import pytest

EXPERIMENTS = Path(__file__).resolve().parents[2] / "experiments"


def statistics(monkeypatch):
    monkeypatch.syspath_prepend(str(EXPERIMENTS))
    return runpy.run_path(str(EXPERIMENTS / "stats.py"))


def test_scaling_can_transform_new_compounds_in_training_coordinates(monkeypatch):
    module = statistics(monkeypatch)
    scaled, parameters = module["standardize"]([{"x": 0.0}, {"x": 2.0}], ["x"])
    assert isinstance(parameters, dict)
    held_out, reused = module["standardize"]([{"x": 3.0}], ["x"], parameters = parameters)
    assert held_out[0]["x"] == pytest.approx(2 ** 0.5)
    assert reused == parameters
    assert scaled[0]["x"] < 0 < scaled[1]["x"]


def test_rare_or_single_class_targets_have_no_cross_validated_accuracy(monkeypatch):
    module = statistics(monkeypatch)
    rows = [{"x": float(i), "target": int(i == 9)} for i in range(10)]
    assert module["cross_validated_accuracy"](rows, ["x"], "target") is None
    assert module["cross_validated_accuracy"](rows[:-1], ["x"], "target") is None


def test_separable_target_has_reproducible_held_out_accuracy(monkeypatch):
    module = statistics(monkeypatch)
    rows = [{"x": float(label), "target": label} for label in [0, 1] for _ in range(5)]
    accuracy = module["cross_validated_accuracy"](rows, ["x"], "target")
    assert accuracy == 1.0
    assert module["cross_validated_accuracy"](rows, ["x"], "target") == accuracy
