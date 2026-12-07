#!/usr/bin/env python3
from nornir import InitNornir
from nornir_netmiko.tasks import netmiko_send_command
from nornir_utils.plugins.functions import print_result
from nornir.core.task import Task, Result
import getpass
import os

# --- Setup directories ---
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, "output")
os.makedirs(output_dir, exist_ok=True)

# --- Prompt for credentials ---
username = input("Enter username: ")
password = getpass.getpass("Enter password: ")

# Define the show commands you want to execute on this device
commands = ['sh run | i hostname','sh run','sh int status','sh int desc','sh ip int bri','sh vlan','sh ver','sh inventory','sh mod','sh mac address-table','sh ip arp','sh cdp neighbors','sh ip protocols','sh ip route','sh vpc','sh ip bgp sum','show ip ospf neighbor']

# --- Initialize Nornir ---
nr = InitNornir(config_file="config.yaml")
nr.inventory.defaults.username = username
nr.inventory.defaults.password = password

# --- Interactive filtering ---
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
    site_values = [g.strip() for g in input("Enter site code (comma-separated): ").split(",")]
    nr = nr.filter(lambda host: host.get("site") in site_values)

elif choice == "3":
    region_values = [r.strip() for r in input("Enter region(s) (comma-separated): ").split(",")]
    nr = nr.filter(lambda host: host.get("region") in region_values)

elif choice == "4":
    group_values = [g.strip() for g in input("Enter group names (comma-separated):").split(",")]
    nr = nr.filter(lambda host: any(g in host.groups for g in group_values))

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
        r = task.run(task=netmiko_send_command, command_string=cmd)
        output.append(f"{cmd}\n{r.result}\n")
    return Result(host=task.host, result="\n".join(output))

# --- Execute commands in parallel ---
print("\nRunning commands...")
results = nr.run(task=run_multiple_commands, commands=commands)

# --- Display results ---
print_result(results)

# Per-host files 
for host, result in results.items():
    host_file = os.path.join(output_dir, f"{host}.txt")
    with open(host_file, "w") as f:
        f.write(result.result)

# Combined files
combined_file = os.path.join(output_dir, "all_hosts_output.txt")
with open(combined_file, "w") as combined:
    for host, result in results.items():
        combined.write(f"=== {host} ===\n{result.result}\n\n")

print(f"\n✅ Output saved in {output_dir}")
