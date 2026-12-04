#!/usr/bin/env python3

import os
import getpass
from netmiko import ConnectHandler

# You can use this script when you want to execute commands onb devices NOT listed in Netbox
# This will execute any commands on device Ip's listed in the devices.txt file


# --- Setup directories ---
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, "output")
os.makedirs(output_dir, exist_ok=True)

# --- Prompt for credentials ---
username = input("Enter username: ")
password = getpass.getpass("Enter password: ")

enable_password = getpass.getpass(
    "Enter enable password (leave blank if not needed): "
)

# --- Load commands ---
commands_file = os.path.join(script_dir, "commands.txt")

with open(commands_file, "r") as f:
    commands = [line.strip() for line in f if line.strip()]

if not commands:
    print("No commands found in commands.txt!")
    exit(1)

# --- Load devices ---
devices_file = os.path.join(script_dir, "devices.txt")

with open(devices_file, "r") as f:
    devices = [line.strip() for line in f if line.strip()]

if not devices:
    print("No devices found in devices.txt!")
    exit(1)

# --- Store results ---
all_results = {}

print("\nRunning commands...\n")

for device in devices:

    print(f"Connecting to {device}")

    try:

        net_connect = ConnectHandler(
            device_type="cisco_ios",
            host=device,
            username=username,
            password=password,
            secret=enable_password,
            global_delay_factor=2,
        )

        # Enter enable mode if supplied
        if enable_password.strip():
            try:
                net_connect.enable()
            except Exception as e:
                print(
                    f"{device}: Failed to enter enable mode: {e}"
                )

        output = []

        for command in commands:

            print(f"  Executing: {command}")

            result = net_connect.send_command(
                command,
                read_timeout=120
            )

            output.append(
                f"{command}\n{'-' * 80}\n"
                f"{result}\n"
            )

        device_output = "\n".join(output)

        all_results[device] = device_output

        net_connect.disconnect()

    except Exception as e:

        error_output = f"ERROR: {e}"

        all_results[device] = error_output

        print(f"{device}: {e}")

# --- Display results ---
print("\n=== Results Summary ===\n")

for device, output in all_results.items():

    status = "SUCCESS"

    if output.startswith("ERROR:"):
        status = "FAILED"

    print(f"{device:<20} {status}")

# --- Per-host files ---
for device, output in all_results.items():

    host_file = os.path.join(
        output_dir,
        f"{device}.txt"
    )

    with open(host_file, "w") as f:
        f.write(output)

# --- Combined file ---
combined_file = os.path.join(
    output_dir,
    "all_hosts_output.txt"
)

with open(combined_file, "w") as combined:

    for device, output in all_results.items():

        combined.write(
            f"=== {device} ===\n"
            f"{output}\n\n"
        )

print(f"\n✅ Output saved in {output_dir}")
