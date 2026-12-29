#!/usr/bin/env python3
import os
import sys
import shlex
import platform
import subprocess
from pathlib import Path
from datetime import datetime

VERSION = "1.0"
HOME = Path.home() / "AntiGuardKali"
HOME.mkdir(parents=True, exist_ok=True)

cwd = HOME
history = []

GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
RESET = "\033[0m"


def banner():
    os.system("clear")
    print(CYAN + r"""
     _         _   _  ____ _   _  ___
    / \  _ __ | |_(_)Guar| | | |/ _ \
   / _ \| '_ \| __| | |  | |_| | | | |
  / ___ \ | | | |_| | |  |  _  | |_| |
 /_/   \_\_| |_|\__|_|  |_| |_|\___/

       KALI VIRTUAL TERMINAL
          ANDROID EDITION
    """ + RESET)
    print(GREEN + " AntiGuard Kali Virtual OS " + VERSION + RESET)
    print(" Type help to see commands.\n")


def run_system(command):
    """Run only fixed, read-only Android system utilities."""
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=8
        )
        print(result.stdout or result.stderr or "(No output)")
    except FileNotFoundError:
        print(RED + "Utility not installed: " + command[0] + RESET)
    except subprocess.TimeoutExpired:
        print(RED + "Command timed out." + RESET)


def safe_path(name="."):
    """Keep virtual file operations inside the workspace."""
    path = (cwd / name).resolve()

    if path != HOME.resolve() and HOME.resolve() not in path.parents:
        raise ValueError("Access outside virtual workspace denied")

    return path


def help_menu():
    print(CYAN + """
ANTI GUARD COMMANDS
-------------------
help          Show help
clear         Clear terminal
about         About this environment
pwd           Current directory
ls            List workspace files
cd DIR        Change directory
mkdir DIR     Create directory
touch FILE    Create empty file
cat FILE      Read a text file
history       Show command history
whoami        Show current Android user
date          Show date and time

SYSTEM UTILITIES
----------------
sysinfo       System information
interfaces    Network interfaces
routes        Network routes
dns           DNS configuration
processes     Process information
storage       Storage information
tools         Security utility index
exit          Exit terminal
""" + RESET)


def sysinfo():
    print("Platform:", platform.platform())
    print("System:", platform.system())
    print("Release:", platform.release())
    print("Architecture:", platform.machine())
    print("Python:", sys.version.split()[0])
    print("CPU count:", os.cpu_count())
    print("Root:", hasattr(os, "geteuid") and os.geteuid() == 0)


def interfaces():
    run_system(["ip", "addr", "show"])


def routes():
    run_system(["ip", "route", "show"])


def dns():
    print("DNS configuration:")
    try:
        with open("/etc/resolv.conf") as file:
            print(file.read())
    except OSError:
        print("Resolver file unavailable on this Android device.")
    print("\nAndroid properties:")
    run_system(["getprop", "net.dns1"])
    run_system(["getprop", "net.dns2"])


def processes():
    run_system(["ps", "-A"])


def storage():
    run_system(["df", "-h"])


def tools_menu():
    print(CYAN + """
ANTIGUARD SECURITY TOOL INDEX
-----------------------------
1. System information
2. Network interfaces
3. Routing information
4. DNS inspection
5. Process inspection
6. Storage inspection

These modules inspect your local Android
environment. No remote scanning is performed.
""" + RESET)


def execute(line):
    global cwd

    try:
        args = shlex.split(line)
    except ValueError as error:
        print("Syntax error:", error)
        return True

    if not args:
        return True

    command = args[0].lower()
    params = args[1:]

    if command == "help":
        help_menu()

    elif command == "clear":
        os.system("clear")

    elif command == "about":
        print("AntiGuard Kali Virtual Terminal")
        print("Version:", VERSION)
        print("Environment: Android / Python")
        print("Workspace:", HOME)

    elif command == "pwd":
        print(cwd)

    elif command == "ls":
        try:
            for item in sorted(cwd.iterdir()):
                suffix = "/" if item.is_dir() else ""
                print(item.name + suffix)
        except OSError as error:
            print(error)

    elif command == "cd":
        target = params[0] if params else "."
        try:
            new_path = safe_path(target)
            if new_path.is_dir():
                cwd = new_path
            else:
                print("Directory not found")
        except ValueError as error:
            print(error)

    elif command == "mkdir":
        if not params:
            print("Usage: mkdir DIR")
        else:
            try:
                safe_path(params[0]).mkdir(parents=True, exist_ok=True)
                print("Directory created.")
            except (ValueError, OSError) as error:
                print(error)

    elif command == "touch":
        if not params:
            print("Usage: touch FILE")
        else:
            try:
                safe_path(params[0]).touch(exist_ok=True)
                print("File created.")
            except (ValueError, OSError) as error:
                print(error)

    elif command == "cat":
        if not params:
            print("Usage: cat FILE")
        else:
            try:
                file = safe_path(params[0])
                if file.is_file() and file.stat().st_size <= 1_000_000:
                    print(file.read_text(errors="replace"))
                else:
                    print("File unavailable or too large.")
            except (ValueError, OSError) as error:
                print(error)

    elif command == "history":
        for index, item in enumerate(history, 1):
            print(index, item)

    elif command == "whoami":
        run_system(["id"])

    elif command == "date":
        print(datetime.now().astimezone().isoformat())

    elif command == "sysinfo":
        sysinfo()

    elif command == "interfaces":
        interfaces()

    elif command == "routes":
        routes()

    elif command == "dns":
        dns()

    elif command == "processes":
        processes()

    elif command == "storage":
        storage()

    elif command == "tools":
        tools_menu()

    elif command in ("exit", "quit"):
        print("Closing AntiGuard Kali...")
        return False

    else:
        print(RED + "Unknown command: " + command + RESET)
        print("Type help for available commands.")

    return True


def main():
    banner()

    while True:
        try:
            prompt = (
                GREEN + "root@antiguard" +
                RESET + ":" + CYAN +
                str(cwd).replace(str(HOME), "~") +
                RESET + "# "
            )

            line = input(prompt).strip()

            if not line:
                continue

            history.append(line)

            if not execute(line):
                break

        except KeyboardInterrupt:
            print("\nUse exit to close.")
        except EOFError:
            break


if __name__ == "__main__":
    main()
