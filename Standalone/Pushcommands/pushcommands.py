
#!/usr/bin/env python3
import os
import getpass
from nornir import InitNornir
from nornir_netmiko.tasks import netmiko_send_config, netmiko_send_command
from nornir_utils.plugins.functions import print_result
from nornir.core.task import Task, Result

# --- Setup directories ---
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, "output")
os.makedirs(output_dir, exist_ok=True)

# --- Prompt for credentials ---
username = input("Enter username: ")
password = getpass.getpass("Enter password: ")

# --- Load commands ---
commands_file = os.path.join(script_dir, "commands.txt")
with open(commands_file, "r") as f:
    # ignore empty lines & comment lines
    commands = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]

if not commands:
    print("No commands found in commands.txt!")
    exit(1)

# --- Initialize Nornir ---
nr = InitNornir(config_file="config.yaml")
nr.inventory.defaults.username = username
nr.inventory.defaults.password = password

# --- Interactive filtering (same four options) ---
print("\nChoose a filter:")
print("1. Devices from devices.txt")
print("2. Site")
print("3. Region")
print("4. Group")
choice = input("Enter choice (1/2/3/4): ").strip()

if choice == "1":
    devices_file = os.path.join(script_dir, "devices.txt")
    with open(devices_file, "r") as f:
        requested_hosts = [line.strip() for line in f if line.strip()]
    nr = nr.filter(lambda host: host.name in requested_hosts)

elif choice == "2":
    site_values = [g.strip() for g in input("Enter site code(s) (comma-separated): ").split(",")]
    nr = nr.filter(lambda host: host.get("site") in site_values)

elif choice == "3":
    region_values = [r.strip() for r in input("Enter region(s) (comma-separated): ").split(",")]
    nr = nr.filter(lambda host: host.get("region") in region_values)

elif choice == "4":
    group_values = [g.strip() for g in input("Enter group names (comma-separated): ").split(",")]
    nr = nr.filter(lambda host: any(g in host.groups for g in group_values))

else:
    print("Invalid choice!")
    exit(1)

if len(nr.inventory.hosts) == 0:
    print("No matching hosts found!")
    exit(1)

# --- Optional: Save config after apply ---
save_choice = input("Save configuration after apply? (y/N): ").strip().lower()
do_save = save_choice == "y"

# --- Task to push configuration ---
def push_config(task: Task, commands, do_save=False):
    output_chunks = []

    # Apply config (enters/exits config mode automatically)
    cfg_res = task.run(task=netmiko_send_config, config_commands=commands)
    output_chunks.append("### Config Applied ###\n")
    output_chunks.append(cfg_res.result + "\n")

    # Optionally save
    if do_save:
        # Default to IOS-style; adjust if needed for mixed platforms
        save_cmd = "write memory"
        save_res = task.run(task=netmiko_send_command, command_string=save_cmd)
        output_chunks.append("### Save Output ###\n")
        output_chunks.append(save_res.result + "\n")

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
        combined.write(f"=== {host} ===\n{result.result}\n\n")

print(f"\n✅ Combined output saved to: {combined_file}")
