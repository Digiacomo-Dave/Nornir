# Nornir Network Automation

This repository contains Python-based network automation scripts
using the Nornir framework.

The repository is organized into two categories based on how
network device inventory is managed.

## Repository Structure

Nornir/
├── Netbox/
│   └── NetBox-based automation scripts
│
├── Standalone/
│   └── Local inventory-based automation scripts
│
└── README.md

## NetBox-Based Automation

Scripts in the `Netbox` directory use NetBox as the source of truth
for network device inventory.

These scripts dynamically retrieve device information from NetBox,
allowing automation tasks to run against devices based on inventory
attributes such as:

- Site
- Device Role
- Device Status
- IP Address

### Requirements
- Python 3
- Nornir
- NetBox
- NetBox API connectivity
- Required Python dependencies

## Standalone Nornir Automation

Scripts in the `Standalone` directory operate independently of
NetBox and use locally maintained inventory files.

This approach allows network automation to function without
requiring a NetBox installation or API connectivity.

Device inventory is managed through local configuration files,
typically using YAML.

### Requirements
- Python 3
- Nornir
- Local inventory files
- Required Python dependencies

## Purpose

The goal of this repository is to maintain reusable network
automation scripts while supporting two inventory approaches:

1. Dynamic inventory management through NetBox.
2. Independent automation using locally maintained inventory.

Both approaches allow network automation tasks to be executed
without requiring changes to the underlying automation framework.

## Notes

- Scripts may require modification for individual environments.
- Authentication credentials should not be stored directly in GitHub.
- Review and validate scripts before running them against production devices.
- Individual directories may contain additional documentation.
