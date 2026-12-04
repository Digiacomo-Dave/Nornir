#!/usr/bin/env python3
import os
import sys
import getpass
from nornir import InitNornir
from nornir_netmiko.tasks import netmiko_send_command
from nornir_utils.plugins.functions import print_result
from nornir.core.task import Task, Result

# This script will execute commands on devices that are listed in Netbox
# You can specify indivudal devices that are listed in Netbox
# Or you can execute commands on devices in a specific Site or device that share a common role "ie: Access Switches


# --- Setup directories ---
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, "output")
os.makedirs(output_dir, exist_ok=True)

# --- Add Scripts folder to Python path ---
scripts_dir = os.path.dirname(script_dir)
sys.path.insert(0, scripts_dir)

# --- Prompt for credentials ---
username = input("Enter username: ")
password = getpass.getpass("Enter password: ")

# --- Load commands ---
commands_file = os.path.join(script_dir, "commands.txt")
with open(commands_file, "r") as f:
    commands = [line.strip() for line in f if line.strip()]

if not commands:
    print("No commands found in commands.txt!")
    exit(1)

# --- Standardize Platform type for Nornir ---
def normalize_platform(platform_name):

    if not platform_name:
        return "ios"
    p = platform_name.upper()
    if "NXOS" in p or "NX-OS" in p or "NEXUS" in p:
        return "nxos"
    if "FTD" in p:
        return "cisco_ftd"
    if "CITRIX" in p:
        return "netscaler"
    return "ios"

def get_device_hostname(host):

    vc = host.data.get("virtual_chassis")
    if vc:
        return vc.get("name", host.name)
    return host.name


# --- Initialize Nornir ---
nr = InitNornir(config_file="config.yaml")
nr.inventory.defaults.username = username
nr.inventory.defaults.password = password

# --- Normalize platforms from NetBox ---
for host in nr.inventory.hosts.values():

    platform_name = (
        host.data.get("platform", {}) or {}
    ).get("name", "")

    host.platform = normalize_platform(platform_name)

# --- Interactive filtering ---
print("\nChoose a filter:")
print("1. Devices (Hostnames in devices.txt)")
print( )
print("2. Site Name (EX: Denver, Michigan) and Device Type (EX: Access-Switch, BGP-Router, Core-Switch)")
print( )
choice = input("Enter choice (1 / 2): ").strip()

if choice == "1":
    devices_file = os.path.join(script_dir, "devices.txt")
    with open(devices_file, "r") as f:
        requested_hosts = [line.strip() for line in f if line.strip()]
    nr = nr.filter(
    lambda host:
        get_device_hostname(host) in requested_hosts
        and (
            host.data.get("virtual_chassis") is None
            or host.name ==
               host.data["virtual_chassis"]["master"]["name"]
        )
    )

elif choice == "2":

    site_values = [
        s.strip().lower()
        for s in input(
            "Enter Netbox Site Name (comma-separated): (EX: Bridgewater, Warsaw or 'ALL') "
        ).split(",")
        if s.strip()
    ]

    role_values = [
        r.strip().lower()
        for r in input(
            "Enter Netbox Device Roles (comma-separated): (EX: Access-Switch, Core-Switch, Dmz-Switch) "
        ).split(",")
        if r.strip()
    ]

    nr = nr.filter(
        lambda host:
            (
              "all" in site_values
               or host.get("site", {})
                .get("name", "")
                .lower()
                in site_values
            )
            and
            (
                host.get("role", {})
                .get("name", "")
                .lower()
                in role_values
            )
            and
            host.data.get("primary_ip") is not None
            and
            host.get("status", {})
            .get("value", "")
            .lower()
            == "active"
    )


else:
    print("Invalid choice!")
    exit(1)

if len(nr.inventory.hosts) == 0:
    print("No matching hosts found!")
    exit(1)

# --- Custom task to run multiple commands per host ---
def run_multiple_commands(task: Task, commands):
    output = []
    for cmd in commands:
        r = task.run(task=netmiko_send_command,command_string=cmd)
        output.append(f"{cmd}\n{r.result}\n")
    return Result(host=task.host, result="\n".join(output))

# --- Execute commands in parallel ---
print("\nRunning commands...")
results = nr.run(task=run_multiple_commands, commands=commands)

# --- Display results ---
print_result(results)

# Per-host files
for host, result in results.items():
    display_name = get_device_hostname(
        nr.inventory.hosts[host]
    )
    host_file = os.path.join(
        output_dir,
        f"{display_name}.txt"
    )
    with open(host_file, "w") as f:
        f.write(result.result)

# Combined files
combined_file = os.path.join(output_dir, "all_hosts_output.txt")

with open(combined_file, "w") as combined:
    for host, result in results.items():
        display_name = get_device_hostname(
            nr.inventory.hosts[host]
        )
        combined.write(
            f"=== {display_name} ===\n{result.result}\n\n"
        )

print(f"\n✅ Output saved in {output_dir}")
