# Mallora C2 Framework

A high-performance, minimalist Command and Control (C2) interface for research and educational purposes.

## Features

- **Professional CLI**: Structured, high-density table output (Gemini CLI style).
- **Asynchronous Tasking**: Track long-running operations with a persistent task management system.
- **Modular Registry**: Dynamic loading of collection, exploit, and delivery modules.
- **Robust Core**: Integrated device management and automated cleanup.

## Installation

```bash
pip install mallora
```

## Usage

### Device Management

```bash
# Register a new device
mallora devices add "target-01" --platform android --version 13

# List all devices
mallora devices list
```

### Operational Modules

```bash
# Launch a simulated exploit
mallora run exploit stagefright 10.0.0.5

# Run data collection
mallora run collect location target-01 --param accuracy=high
```

### Task Monitoring

```bash
# Monitor status of all issued commands
mallora tasks list
```

## Development

Run tests:
```bash
PYTHONPATH=. python3 -m unittest discover tests
```

## Disclaimer

This tool is for educational and research purposes only. Use it responsibly and only on systems you own or have explicit permission to test.
