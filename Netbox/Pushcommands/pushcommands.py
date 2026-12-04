#!/usr/bin/env python3
import os
import sys
import getpass
from nornir import InitNornir
from nornir_netmiko.tasks import netmiko_send_config, netmiko_send_command, netmiko_save_config
from nornir_utils.plugins.functions import print_result
from nornir.core.task import Task, Result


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
    commands = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]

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
print("2. Site Name (EX: Helena, Glendale) and Device Type (EX: Access-Switch, BGP-Router, Core-Switch)")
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
            "Enter Netbox Site Name (comma-separated): (EX: Helena, Glendale or 'ALL') "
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

# --- Optional: Save config after apply ---
save_choice = input("Save configuration after apply? (Y/N): ").strip().lower()
do_save = save_choice == "y"

# --- Task to push configuration ---
def push_config(task: Task, commands, do_save=False):
    output_chunks = []

    # Apply config (enters/exits config mode automatically)
    cfg_res = task.run(task=netmiko_send_config, config_commands=commands)
    output_chunks.append("### Config Applied ###\n")
    output_chunks.append(str(cfg_res.result) + "\n")

    # Optionally save
    if do_save:
        # Default to IOS-style; adjust if needed for mixed platforms
        save_res = task.run(task=netmiko_save_config)
        output_chunks.append("### Save Output ###\n")
        output_chunks.append("Configuration saved successfully.\n")

    return Result(host=task.host, result="".join(output_chunks))

# --- Execute in parallel (per Nornir config) ---
print("\nApplying configuration...")
results = nr.run(task=push_config, commands=commands, do_save=do_save)

# --- Display results on console (like your pull script) ---
print_result(results)

# --- Combined output only ---
combined_file = os.path.join(output_dir, "all_hosts_output.txt")

with open(combined_file, "w") as combined:
    for host, result in results.items():
        display_name = get_device_hostname(
            nr.inventory.hosts[host]
        )
        combined.write(
            f"=== {display_name} ===\n{result.result}\n\n"
        )

print(f"\n✅ Combined output saved to: {combined_file}")
