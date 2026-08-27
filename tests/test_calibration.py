import os
import json
import pytest
from pathlib import Path
from conflictlens.engine.calibration import ThresholdCalibrator

def test_calibration_default_loading(tmp_path):
    # Test loading when file doesn't exist
    calibrator = ThresholdCalibrator(config_path=str(tmp_path / "missing.json"))
    thresholds = calibrator.load_configuration()
    assert thresholds["tau_severity"] == 0.5
    assert thresholds["tau_trust"] == 0.5

def test_calibration_logic(tmp_path):
    calibrator = ThresholdCalibrator(config_path=str(tmp_path / "thresholds.json"))
    dev_severity = [0.8, 0.9, 0.7, 0.4] # avg 0.7
    dev_correct = [True, False]
    features = [[0.9], [0.2]]
    
    thresholds = calibrator.calibrate(dev_severity, dev_correct, features)
    assert thresholds["tau_severity"] == 0.7
    assert thresholds["tau_trust"] == 0.7
    
    # Save and reload
    calibrator.save_frozen_configuration(thresholds, "dev_v1", "test_method")
    
    loaded = calibrator.load_configuration()
    assert loaded["tau_severity"] == 0.7
    assert loaded["tau_trust"] == 0.7
    
    # Ensure metadata is written
    with open(str(tmp_path / "thresholds.json"), "r") as f:
        data = json.load(f)
        assert "metadata" in data
        assert data["metadata"]["calibration_dataset_version"] == "dev_v1"
