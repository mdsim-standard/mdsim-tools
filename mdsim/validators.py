"""Device package validation logic."""

import os
import xml.etree.ElementTree as ET

import yaml


REQUIRED_FILES = ["metadata.yml", "interface.yml", "physics.mjcf", "README.md"]

REQUIRED_METADATA_KEYS = ["device.name", "device.manufacturer", "device.model_number", "device.version"]


def _get_nested(data: dict, dotted_key: str):
    """Get a value from a nested dict using dot notation."""
    keys = dotted_key.split(".")
    current = data
    for key in keys:
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def validate_device(device_path: str) -> list[str]:
    """Validate a device folder and return a list of error strings.

    Returns an empty list if the device is valid.
    """
    errors: list[str] = []
    device_path = os.path.abspath(device_path)

    if not os.path.isdir(device_path):
        return [f"Device path is not a directory: {device_path}"]

    # Check required files exist
    for filename in REQUIRED_FILES:
        filepath = os.path.join(device_path, filename)
        if not os.path.isfile(filepath):
            errors.append(f"Missing required file: {filename}")

    # Validate YAML files
    for yml_file in ["metadata.yml", "interface.yml"]:
        filepath = os.path.join(device_path, yml_file)
        if os.path.isfile(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                if data is None:
                    errors.append(f"{yml_file}: file is empty or contains no YAML data")
                elif not isinstance(data, dict):
                    errors.append(f"{yml_file}: top-level must be a YAML mapping")
            except yaml.YAMLError as e:
                errors.append(f"{yml_file}: YAML parse error: {e}")

    # Validate optional datasheet.yml if present
    datasheet_path = os.path.join(device_path, "datasheet.yml")
    if os.path.isfile(datasheet_path):
        try:
            with open(datasheet_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            if data is None:
                errors.append("datasheet.yml: file is empty or contains no YAML data")
        except yaml.YAMLError as e:
            errors.append(f"datasheet.yml: YAML parse error: {e}")

    # Validate metadata.yml required keys
    metadata_path = os.path.join(device_path, "metadata.yml")
    if os.path.isfile(metadata_path):
        try:
            with open(metadata_path, "r", encoding="utf-8") as f:
                metadata = yaml.safe_load(f)
            if isinstance(metadata, dict):
                for key in REQUIRED_METADATA_KEYS:
                    if _get_nested(metadata, key) is None:
                        errors.append(f"metadata.yml: missing required key '{key}'")
        except yaml.YAMLError:
            pass  # Already reported above

    # Validate physics.mjcf as XML
    mjcf_path = os.path.join(device_path, "physics.mjcf")
    if os.path.isfile(mjcf_path):
        try:
            tree = ET.parse(mjcf_path)
            root = tree.getroot()
            if root.tag != "mujoco":
                errors.append(f"physics.mjcf: root element must be <mujoco>, found <{root.tag}>")
            elif root.get("model") is None:
                errors.append("physics.mjcf: <mujoco> element missing 'model' attribute")
        except ET.ParseError as e:
            errors.append(f"physics.mjcf: XML parse error: {e}")

    return errors
