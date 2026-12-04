# Nornir Automation with NetBox

A collection of Python/Nornir scripts that use NetBox as the dynamic inventory source for network devices.

These scripts are intended to simplify common network operations such as pre-change validation, configuration backups, configuration deployment, and post-change verification.

## Scripts

### Pre-Change

Collects operational information from devices prior to performing a network change.

The output can be saved and used as a reference for post-change validation and troubleshooting.

Typical commands may include:

sh run | i hostname
sh run
sh int status
sh ip int bri
sh ip int br | count up.*up
sh vlan 
sh ver
sh inventory
sh mod
sh mac address-table | i Total
sh mac address-table
sh ip arp
sh cdp neighbors
sh ip protocols
sh ip ro*te
sh vpc
sh ip bgp sum
show ip ospf neighbor
show switch detail
show environment power all

---

### PULL

Connects to devices selected from NetBox and retrieves configuration or operational information.

Devices can be filtered using:

- NetBox Site
- Device Role

Only devices with a Primary IP are selected.

Retired devices are excluded from the inventory.

Example:

```text
Enter Netbox Site Name (comma-separated): Pittsburgh

Enter Netbox Device Roles (comma-separated): Access-Switch, Core-Switch
```

Multiple sites can also be entered:

```text
Houston, Orlando, Detroit
```

Or:

```text
ALL
```

to include all sites matching the selected device roles.

---

### PUSH

Connects to devices selected from NetBox and pushes configuration changes.

Devices are selected using the same NetBox filtering used by the PULL script:

- Site
- Device Role
- Primary IP
- Device Status

Only appropriate active devices should be targeted for configuration changes.

> **WARNING**
>
> The PUSH script makes configuration changes to network devices.
> Always verify the NetBox filters and selected devices before proceeding.

---

## NetBox Inventory

NetBox is used as the source of truth for device inventory.

The scripts retrieve device information dynamically rather than maintaining a separate static Nornir hosts file.

Devices can be selected based on information stored in NetBox such as:

```text
Site
Device Role
Primary IP
Device Status
```

This allows devices to be added, removed, or updated in NetBox without having to manually maintain a separate automation inventory.

---

## Requirements

Typical Python modules used by these scripts include:

```text
nornir
nornir-netmiko
nornir-utils
nornir-netbox
netmiko
```

Additional modules may be required depending on the individual script.

---

## Authentication

Device and NetBox credentials are intentionally **not stored in this repository**.

Update the scripts or authentication method as appropriate for your environment.

Never commit:

```text
Device usernames
Device passwords
NetBox API tokens
SSH private keys
Production credentials
```

---

## Typical Workflow

A normal network change workflow would be:

```text
1. Run PRE-CHANGE
        |
        v
2. Review collected output
        |
        v
3. Run PUSH
        |
        v
4. Run PULL / validation
        |
        v
5. Compare results
```

This provides a simple method of capturing the network state before a change, performing the change, and validating the network afterward.

---

## Important

These scripts were developed for use in a specific network environment.

Before using them in another environment, review:

- NetBox URL
- NetBox API authentication
- Device roles
- Site names
- Platform definitions
- Credentials
- Output directories
- Commands being executed

Always test automation against a limited set of devices before running it against a production network.
