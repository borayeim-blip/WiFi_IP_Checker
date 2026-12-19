#!/usr/bin/env python3
"""Find responding devices on your own local Wi-Fi/LAN network."""
import concurrent.futures
import ipaddress
import platform
import re
import socket
import subprocess
import sys

def local_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("1.1.1.1", 80))
        return sock.getsockname()[0]
    finally:
        sock.close()

def ping(address):
    if platform.system().lower() == "windows":
        command = ["ping", "-n", "1", "-w", "700", str(address)]
    else:
        command = ["ping", "-c", "1", "-W", "1", str(address)]
    try:
        result = subprocess.run(command, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, timeout=2)
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False

def get_hostname(address):
    try:
        return socket.gethostbyaddr(str(address))[0]
    except (socket.herror, socket.gaierror, OSError):
        return "Unknown"

def get_arp_table():
    try:
        command = ["arp", "-a"] if platform.system().lower() == "windows" else ["arp", "-an"]
        output = subprocess.check_output(command, text=True, errors="ignore")
    except Exception:
        return {}
    result = {}
    for line in output.splitlines():
        match = re.search(r'(\\d{1,3}(?:\\.\\d{1,3}){3}).*?([0-9a-fA-F]{2}(?:[:-][0-9a-fA-F]{2}){5})', line)
        if match:
            result[match.group(1)] = match.group(2).replace("-", ":").upper()
    return result

def main():
    try:
        my_ip = local_ip()
        network = ipaddress.ip_network(my_ip + "/24", strict=False)
    except Exception as error:
        print("Could not determine local network:", error)
        sys.exit(1)

    print("\\nWi-Fi / LAN IP Checker")
    print("=" * 54)
    print("Your computer IP:", my_ip)
    print("Scan range:", network)
    print("Scanning... Some devices may block ping.\\n")

    devices = []
    targets = [host for host in network.hosts() if str(host) != my_ip]
    with concurrent.futures.ThreadPoolExecutor(max_workers=64) as executor:
        future_map = {executor.submit(ping, host): host for host in targets}
        for future in concurrent.futures.as_completed(future_map):
            try:
                if future.result():
                    devices.append(future_map[future])
            except Exception:
                pass

    arp = get_arp_table()
    print(f"{'IP ADDRESS':<18} {'HOSTNAME':<35} MAC ADDRESS")
    print("-" * 75)
    print(f"{my_ip:<18} {'This computer':<35} {arp.get(my_ip, 'Unknown')}")
    for address in sorted(devices, key=lambda item: int(item)):
        ip = str(address)
        print(f"{ip:<18} {get_hostname(ip)[:34]:<35} {arp.get(ip, 'Unknown')}")
    print("-" * 75)
    print(f"Found {len(devices)} responding device(s), plus this computer.")
    print("Note: Devices that block ping may not appear; MACs may be unavailable.")

if __name__ == "__main__":
    main()
