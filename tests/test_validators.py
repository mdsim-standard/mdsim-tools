"""Tests for the MDSim validator."""

import os
import shutil
import tempfile

import pytest

from mdsim.validators import validate_device


GOOD_METADATA ="""device:
  name: "Test Device"
  manufacturer: "TestCo"
  model_number: "T-001"
  version: "1.0.0"
physical:
  mass_kg: 1.0
"""

GOOD_INTERFACE = """signals:
  inputs:
    - name: "activate"
      description: "Activate"
      type: "boolean"
      plc_address: "Q0.0"
  outputs:
    - name: "active"
      description: "Active"
      type: "boolean"
      plc_address: "I0.0"
timing:
  response_time_ms: 10
  max_jitter_ms: 2
"""

GOOD_MJCF = """<?xml version="1.0"?>
<mujoco model="test_device">
  <compiler angle="radian" inertiafromgeom="true"/>
  <option timestep="0.002"/>
  <worldbody>
    <body name="base" pos="0 0 0">
      <geom type="box" size="0.05 0.05 0.05" mass="1.0"/>
    </body>
  </worldbody>
</mujoco>
"""

GOOD_README = "# Test Device\nA test device.\n"


def _make_device(tmp_path, metadata=GOOD_METADATA, interface=GOOD_INTERFACE,
                 mjcf=GOOD_MJCF, readme=GOOD_README, skip_files=None):
    """Create a temporary device folder with given contents."""
    skip_files = skip_files or []
    device_dir = os.path.join(tmp_path, "test_device")
    os.makedirs(device_dir, exist_ok=True)

    files = {
        "metadata.yml": metadata,
        "interface.yml": interface,
        "physics.mjcf": mjcf,
        "README.md": readme,
    }

    for name, content in files.items():
        if name not in skip_files:
            with open(os.path.join(device_dir, name), "w", encoding="utf-8") as f:
                f.write(content)

    return device_dir


class TestValidateDevice:
    def test_valid_device(self, tmp_path):
        device_dir = _make_device(str(tmp_path))
        errors = validate_device(device_dir)
        assert errors == []

    def test_missing_metadata(self, tmp_path):
        device_dir = _make_device(str(tmp_path), skip_files=["metadata.yml"])
        errors = validate_device(device_dir)
        assert any("Missing required file: metadata.yml" in e for e in errors)

    def test_missing_interface(self, tmp_path):
        device_dir = _make_device(str(tmp_path), skip_files=["interface.yml"])
        errors = validate_device(device_dir)
        assert any("Missing required file: interface.yml" in e for e in errors)

    def test_missing_mjcf(self, tmp_path):
        device_dir = _make_device(str(tmp_path), skip_files=["physics.mjcf"])
        errors = validate_device(device_dir)
        assert any("Missing required file: physics.mjcf" in e for e in errors)

    def test_missing_readme(self, tmp_path):
        device_dir = _make_device(str(tmp_path), skip_files=["README.md"])
        errors = validate_device(device_dir)
        assert any("Missing required file: README.md" in e for e in errors)

    def test_invalid_yaml(self, tmp_path):
        device_dir = _make_device(str(tmp_path), metadata="{{invalid: yaml: [")
        errors = validate_device(device_dir)
        assert any("YAML parse error" in e for e in errors)

    def test_invalid_xml(self, tmp_path):
        device_dir = _make_device(str(tmp_path), mjcf="<not valid xml<<<")
        errors = validate_device(device_dir)
        assert any("XML parse error" in e for e in errors)

    def test_wrong_root_element(self, tmp_path):
        bad_mjcf = '<?xml version="1.0"?>\n<notmujoco model="test"></notmujoco>'
        device_dir = _make_device(str(tmp_path), mjcf=bad_mjcf)
        errors = validate_device(device_dir)
        assert any("root element must be <mujoco>" in e for e in errors)

    def test_missing_model_attribute(self, tmp_path):
        bad_mjcf = '<?xml version="1.0"?>\n<mujoco></mujoco>'
        device_dir = _make_device(str(tmp_path), mjcf=bad_mjcf)
        errors = validate_device(device_dir)
        assert any("missing 'model' attribute" in e for e in errors)

    def test_missing_metadata_keys(self, tmp_path):
        incomplete_meta = "device:\n  name: 'Test'\n"
        device_dir = _make_device(str(tmp_path), metadata=incomplete_meta)
        errors = validate_device(device_dir)
        assert any("device.manufacturer" in e for e in errors)
        assert any("device.model_number" in e for e in errors)
        assert any("device.version" in e for e in errors)

    def test_not_a_directory(self, tmp_path):
        fake_path = os.path.join(str(tmp_path), "nonexistent")
        errors = validate_device(fake_path)
        assert any("not a directory" in e for e in errors)
