# Wi-Fi IP Checker

A simple Python tool to find devices responding to ping on your local Wi-Fi/LAN.

## Run on Windows
1. Extract the ZIP.
2. Open Command Prompt in the extracted folder.
3. Run `python wifi_ip_checker.py`.

No extra Python packages are required. Python 3.9+ is recommended.

The tool shows your local IP, scans the assumed `/24` subnet, and displays
responding IP addresses, hostnames (when reverse DNS is available), and MAC
addresses (when present in the operating system's ARP cache).

**Limitations:** This is a local-network scanner, not a public-IP tracker.
It assumes a `/24` subnet. Devices that block ping may not appear, and MAC
addresses may be unavailable. Use only on networks you own or are authorized
to inspect.
