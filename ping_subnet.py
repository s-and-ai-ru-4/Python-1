from __future__ import print_function  # noqa: UP010

import os  # Load the Library Module
import subprocess  # Load the Library Module
import sys  # Load the Library Module

# Script Name		: ping_subnet.py
# Author				: Craig Richards
# Created				: 12th January 2012
# Last Modified		:
# Version				: 1.0
# Modifications		:
# Description			: After supplying the first 3 octets it will scan the final range for available addresses


def ping_subnet(
    subnet=None,
    ping_runner=None,
    output_stream=None,
    os_name=None,
    start_ip=2,
    end_ip=255,
):
    """Scan subnet range for available addresses with injectable seams for testing.

    Preconditions and Contracts:
    - Precondition (Line 29): argument validation requires at least one argument when run directly.
    - Precondition (Line 37): subnet specifies the first 3 octets (e.g. '111.111.111').
    - Precondition (Line 39): os.name or os_name determines ping command ('ping -c 2 ' vs 'ping -n 2 ').
    - Precondition (Line 44): output destination receives status logs ('ping_<subnet>.log' or output_stream).
    - Precondition (Line 45): range of host numbers iterates from start_ip to end_ip (default: 2 to 255).
    - Precondition (Line 46): ping_runner or subprocess.call executes ping checks.

    Observable dependencies:
    - os_name (default: os.name): platform detection for ping options.
    - ping_runner (default: subprocess.call): ICMP network execution.
    - output_stream (default: open('ping_<subnet>.log', 'w')): filesystem write destination.
    - sys.argv / sys.exit: CLI argument parsing and termination when run as script.
    """
    if subnet is None:
        if len(sys.argv) < 2:
            filename = sys.argv[0] if sys.argv else "ping_subnet.py"
            sys.exit(
                " You need to supply the first octets of the address Usage : "
                + filename
                + " 111.111.111"
            )
        subnet = sys.argv[1]

    if os_name is None:
        os_name = os.name

    if os_name == "posix":  # Check the os, if it's linux then
        myping = "ping -c 2 "  # This is the ping command
    elif os_name in ("nt", "dos", "ce"):  # Check the os, if it's windows then
        myping = "ping -n 2 "  # This is the ping command
    else:
        myping = "ping -c 2 "

    def _run_scan(target_stream):
        results = {}
        for ip in range(start_ip, end_ip):  # Set the ip variable for the range of numbers
            cmd = myping + str(subnet) + "." + str(ip)
            if ping_runner is not None:
                ret = ping_runner(cmd, target_stream)
            else:
                ret = subprocess.call(
                    cmd,
                    shell=True,
                    stdout=target_stream,
                    stderr=subprocess.STDOUT,
                )  # Run the command pinging the servers
            if ret == 0:  # Depending on the response
                target_stream.write(
                    str(subnet) + "." + str(ip) + " is alive\n"
                )  # Write out that you can receive a reponse
                results[ip] = True
            else:
                target_stream.write(
                    str(subnet) + "." + str(ip) + " did not respond\n"
                )  # Write out you can't reach the box
                results[ip] = False
        return results

    if output_stream is None:
        with open("ping_" + str(subnet) + ".log", "w") as f:  # Open a logfile
            return _run_scan(f)
    return _run_scan(output_stream)


def main():
    filename = sys.argv[0]  # Sets a variable for the script name

    if (
        "-h" in sys.argv
        or "--h" in sys.argv
        or "-help" in sys.argv
        or "--help" in sys.argv
    ):  # Help Menu if called
        print(
            """
You need to supply the first octets of the address Usage : """
            + filename
            + """ 111.111.111 """
        )
        sys.exit(0)
    else:
        if (
            len(sys.argv) < 2
        ):  # If no arguments are passed then display the help and instructions on how to run the script
            sys.exit(
                " You need to supply the first octets of the address Usage : "
                + filename
                + " 111.111.111"
            )

        subnet = sys.argv[1]  # Set the variable subnet as the three octets you pass it
        ping_subnet(subnet)


if __name__ == "__main__":
    main()
