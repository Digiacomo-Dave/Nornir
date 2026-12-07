# Standalone Nornir Automation

This directory contains Python-based network automation scripts
using the Nornir framework with locally maintained device inventory.

These scripts operate independently of NetBox or any external
source-of-truth platform.

## Overview

Standalone Nornir automation uses local inventory files to define
network devices, connection parameters, and device groups.

This approach provides a simple and flexible way to automate
network tasks without requiring an external inventory system.

## Inventory Management

Device inventory is maintained locally using YAML files.

Nornir's SimpleInventory plugin typically uses three files:

- `hosts.yaml` - Defines individual network devices.
- `groups.yaml` - Defines shared device attributes and settings.
- `defaults.yaml` - Defines default inventory values.

These files allow devices to be organized and managed without
requiring changes to the Python automation scripts.

## Example Inventory Structure

### hosts.yaml

```yaml
SWITCH01:
  hostname: 192.168.1.10
  platform: ios
  groups:
    - cisco

SWITCH02:
  hostname: 192.168.1.11
  platform: ios
  groups:
    - cisco
```

### groups.yaml

```yaml
cisco:
  platform: ios
```

### defaults.yaml

```yaml
username: YOUR_USERNAME
password: YOUR_PASSWORD
```

Note: Credentials shown above are placeholders. Avoid storing
actual passwords or sensitive information in GitHub.

## Requirements

- Python 3
- Nornir
- Nornir Netmiko plugin (if required by the script)
- Local YAML inventory files
- Network connectivity to managed devices

Additional Python dependencies may be required depending on
the individual script.

## Running Scripts

Scripts are executed directly using Python.

Example:

```bash
python3 script_name.py
```

Ensure the inventory files are properly configured and accessible
to the script before execution.

## Benefits

- No dependency on NetBox or external inventory platforms.
- Simple YAML-based device management.
- Easy to modify or expand the device inventory.
- Suitable for small or large network environments.
- Portable across different network environments.

## Notes

- Review inventory files before executing automation tasks.
- Validate scripts before running against production devices.
- Do not store production credentials in the repository.
- Individual scripts may have additional requirements or configuration options.

## Purpose

The purpose of this directory is to maintain reusable Nornir
automation scripts that can operate independently of NetBox.

This ensures network automation capabilities remain available
regardless of whether an external source-of-truth platform
is deployed.
