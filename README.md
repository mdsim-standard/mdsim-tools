# MDSim Tools

CLI tools for the [MDSim](https://github.com/mdsim-standard/mdsim-spec) manufacturing device simulation standard.

## Installation

```bash
pip install -e .
```

## Usage

### Validate a device package

```bash
mdsim validate path/to/device_folder
```

The validator checks:
- Required files exist: `metadata.yml`, `interface.yml`, `physics.mjcf`, `README.md`
- YAML files parse correctly (PyYAML)
- `physics.mjcf` is valid XML

Exit code is non-zero on failure.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License
Apache 2.0
