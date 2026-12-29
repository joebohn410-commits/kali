#!/usr/bin/env python3
"""
AntiGuard CyberVM
Android / Termux / Kali userspace

Features:
- Metasploit console launcher
- OSINT lookups
- Offline ICMP packet construction
- Authorized host monitoring
- Local network neighbor inspection
- Virtual workspace
"""

import os
import sys
import json
import time
import socket
import struct
import shutil
import subprocess
import ipaddress
from pathlib import Path
from datetime import datetime

HOME = Path.home() / "AntiGuardCyberVM"
HOME.mkdir(exist_ok=True)

HOSTS_FILE = HOME / "hosts.json"
LOG_FILE = HOME / "monitor.log"

GREEN = "\033[92m"
CYAN = "\033[96m"
RED = "\033[91m"
RESET = "\033[0m"


def run(command, timeout=15):
    try:
        p = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        print(p.stdout or p.stderr or "(No output)")
    except FileNotFoundError:
        print("Utility not installed:", command[0])
    except subprocess.TimeoutExpired:
        print("Command timed out.")


def banner():
    os.system("clear")
    print(CYAN + r"""
    ___        _  _______  ____
   / _ |      / |/ /  _/ |/ / /
  / __ |     /    // //    / /
 /_/ |_|    /_/|_/___/_/|_/_/

       ANTIGUARD CYBERVM
        ANDROID EDITION
    """ + RESET)
    print(GREEN + "CyberVM 1.0 | Python security environment" + RESET)


# ---------------- METASPLOIT ----------------

def metasploit():
    print("\nMETASPLOIT LAB CONSOLE")
    print("Only use isolated systems you own or have permission to test.")

    executable = shutil.which("msfconsole")

    if not executable:
        print("msfconsole not found.")
        print("Install Metasploit in your Kali/NetHunter userspace first.")
        return

    try:
        subprocess.run([executable], check=False)
    except KeyboardInterrupt:
        print("\nReturned to AntiGuard.")


# ---------------- OSINT ----------------

def osint():
    while True:
        print("""
OSINT TERMINAL
1. Domain DNS lookup
2. IP address information
3. WHOIS lookup
4. Reverse DNS lookup
0. Back
""")

        choice = input("OSINT> ").strip()

        if choice == "0":
            return

        if choice == "1":
            domain = input("Domain: ").strip()

            try:
                answers = socket.getaddrinfo(domain, None)
                for answer in sorted(set(x[4][0] for x in answers)):
                    print("Address:", answer)
            except socket.gaierror as e:
                print("DNS error:", e)

        elif choice == "2":
            address = input("IP address: ").strip()

            try:
                ip = ipaddress.ip_address(address)
                print("Address:", ip)
                print("Version:", ip.version)
                print("Private:", ip.is_private)
                print("Global:", ip.is_global)
                print("Loopback:", ip.is_loopback)
                print("Reverse DNS:")

                try:
                    print(socket.gethostbyaddr(address))
                except socket.herror:
                    print("No reverse DNS record")

            except ValueError:
                print("Invalid IP address")

        elif choice == "3":
            domain = input("Domain/IP: ").strip()

            if not domain or any(c.isspace() for c in domain):
                print("Invalid input")
                continue

            if shutil.which("whois"):
                run(["whois", domain], 30)
            else:
                print("Install whois in your Linux userspace.")

        elif choice == "4":
            address = input("IP address: ").strip()

            try:
                ipaddress.ip_address(address)
                print(socket.gethostbyaddr(address))
            except (ValueError, socket.herror):
                print("Reverse lookup unavailable.")


# ---------------- ICMP PACKET LAB ----------------

def checksum(data):
    if len(data) % 2:
        data += b"\x00"

    total = sum(
        struct.unpack("!H", data[i:i + 2])[0]
        for i in range(0, len(data), 2)
    )

    total = (total >> 16) + (total & 0xffff)
    total += total >> 16

    return (~total) & 0xffff


def icmp_packet_lab():
    print("\nICMP PACKET CONSTRUCTOR")
    print("Offline packet construction only; nothing is transmitted.")

    try:
        kind = int(input("ICMP type (8=echo request): "))
        code = int(input("ICMP code: "))
        identifier = int(input("Identifier (0-65535): "))
        sequence = int(input("Sequence (0-65535): "))
        payload = input("Payload text: ").encode()

        if not (0 <= kind <= 255 and 0 <= code <= 255):
            raise ValueError("Invalid type/code")

        if not (0 <= identifier <= 65535):
            raise ValueError("Invalid identifier")

        if not (0 <= sequence <= 65535):
            raise ValueError("Invalid sequence")

        header = struct.pack(
            "!BBHHH",
            kind, code, 0, identifier, sequence
        )

        packet = bytearray(header + payload)

        value = checksum(bytes(packet))

        struct.pack_into("!H", packet, 2, value)

        print("\nICMP HEADER")
        print("Type:", kind)
        print("Code:", code)
        print("Checksum:", hex(value))
        print("Identifier:", identifier)
        print("Sequence:", sequence)
        print("Packet length:", len(packet))
        print("HEX:", packet.hex())

    except ValueError as error:
        print("Invalid input:", error)


# ---------------- NETWORK MONITOR ----------------

def load_hosts():
    if HOSTS_FILE.exists():
        try:
            data = json.loads(HOSTS_FILE.read_text())
            if isinstance(data, list):
                return data
        except Exception:
            pass
    return []


def save_hosts(hosts):
    HOSTS_FILE.write_text(json.dumps(hosts, indent=2))


def add_host():
    hosts = load_hosts()
    address = input("Authorized host IP: ").strip()

    try:
        ipaddress.ip_address(address)
    except ValueError:
        print("Invalid IP.")
        return

    if address not in hosts:
        hosts.append(address)
        save_hosts(hosts)
        print("Host added:", address)
    else:
        print("Host already registered.")


def check_host(address):
    system = platform_system()

    if system == "Windows":
        command = ["ping", "-n", "1", "-w", "2000", address]
    else:
        command = ["ping", "-c", "1", "-W", "2", address]

    start = time.monotonic()

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=4
        )

        elapsed = (time.monotonic() - start) * 1000
        online = result.returncode == 0

        return online, elapsed if online else None

    except (OSError, subprocess.TimeoutExpired):
        return False, None


def platform_system():
    return sys.platform


def monitor():
    hosts = load_hosts()

    if not hosts:
        print("No hosts registered. Add authorized hosts first.")
        return

    print("Monitoring registered hosts. Ctrl+C to stop.")

    try:
        while True:
            print("\n", datetime.now().isoformat(timespec="seconds"))

            for host in hosts:
                online, latency = check_host(host)

                if online:
                    message = f"ONLINE {host} {latency:.1f} ms"
                    print(GREEN + message + RESET)
                else:
                    message = f"OFFLINE {host}"
                    print(RED + message + RESET)

                with LOG_FILE.open("a") as file:
                    file.write(message + "\n")

            time.sleep(5)

    except KeyboardInterrupt:
        print("\nMonitoring stopped.")


def network_neighbors():
    print("\nLOCAL NETWORK NEIGHBORS")

    if shutil.which("ip"):
        run(["ip", "neigh", "show"])
    elif shutil.which("arp"):
        run(["arp", "-a"])
    else:
        print("Neither ip nor arp is installed.")


# ---------------- MAIN TERMINAL ----------------

def main():
    banner()

    while True:
        print(CYAN + """
=====================================
          ANTIGUARD CYBERVM
=====================================
1. Metasploit terminal
2. OSINT terminal
3. ICMP packet lab
4. Network monitor
5. Add authorized host
6. Local network neighbors
7. Open Linux shell
8. View monitor log
0. Exit
=====================================
""" + RESET)

        choice = input("root@antiguard:~# ").strip()

        if choice == "1":
            metasploit()

        elif choice == "2":
            osint()

        elif choice == "3":
            icmp_packet_lab()

        elif choice == "4":
            monitor()

        elif choice == "5":
            add_host()

        elif choice == "6":
            network_neighbors()

        elif choice == "7":
            shell = shutil.which("bash") or shutil.which("sh")

            if shell:
                subprocess.run([shell])
            else:
                print("Linux shell not found.")

        elif choice == "8":
            if LOG_FILE.exists():
                print(LOG_FILE.read_text()[-12000:])
            else:
                print("No monitor logs yet.")

        elif choice == "0":
            print("AntiGuard shutting down.")
            break

        else:
            print("Unknown option.")


if __name__ == "__main__":
    main()
