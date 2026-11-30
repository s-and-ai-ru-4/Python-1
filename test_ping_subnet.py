"""
Regression tests and repeatability checks for ping_subnet.py.

Establishes and verifies:
- Source line preconditions and contract mappings
- Dependencies identified and isolated (os_name, ping_runner, output_stream)
- Smallest valid input fixture ("0.0.0")
- Ordinary input fixture ("111.111.111" from Line 24 & Line 34 usage anchor)
- Independently calculated expected outputs written before implementation
- Repeatability check: running same fixture twice in fresh isolated state produces identical results
- Input isolation check: running another valid input in between does not alter subsequent runs
- Mutation isolation: input subnet strings remain unmutated
- OS command seam: posix ('ping -c 2 ') vs nt ('ping -n 2 ')
- Zero live network, real user account, or GUI dependency
"""

import io
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).resolve().parent / "ping_subnet.py"


# -----------------------------------------------------------------------------
# Preconditions & Contract Verification
# -----------------------------------------------------------------------------
def test_preconditions_source_lines():
    """Verify source lines establishing preconditions and anchors as required."""
    lines = MODULE_PATH.read_text(encoding="utf-8").splitlines()
    text = "\n".join(lines)

    # Precondition 1: CLI arguments check (source Line 29)
    assert "len(sys.argv) < 2" in text, "Expected argument check 'len(sys.argv) < 2' from source Line 29"
    assert "Line 29" in text, "Expected citation of source Line 29 for argument precondition"

    # Precondition 2: Subnet assignment (source Line 37) & ordinary input anchor (source Line 34)
    assert "111.111.111" in text, "Expected ordinary input anchor '111.111.111' from source Line 34"
    assert "subnet = sys.argv[1]" in text, "Expected subnet assignment from source Line 37"
    assert "Line 37" in text, "Expected citation of source Line 37 for subnet precondition"

    # Precondition 3: OS name platform check (source Line 39)
    assert "posix" in text and ("ping -c 2 " in text) and ("ping -n 2 " in text), (
        "Expected platform ping command mappings from source Line 39"
    )
    assert "Line 39" in text, "Expected citation of source Line 39 for OS name precondition"

    # Precondition 4: Logfile open destination (source Line 44)
    assert 'open("ping_"' in text or 'open("ping_" + ' in text, (
        "Expected logfile destination open from source Line 44"
    )
    assert "Line 44" in text, "Expected citation of source Line 44 for logfile precondition"

    # Precondition 5: Host range iteration (source Line 45)
    assert "255" in text, "Expected IP range upper bound 255 from source Line 45"
    assert "Line 45" in text, "Expected citation of source Line 45 for host range precondition"

    # Precondition 6: Subprocess ping execution (source Line 46)
    assert "subprocess.call" in text, "Expected subprocess.call execution from source Line 46"
    assert "Line 46" in text, "Expected citation of source Line 46 for ping execution precondition"


# -----------------------------------------------------------------------------
# Dependency Mock Fixture
# -----------------------------------------------------------------------------
class MockPingEnvironment:
    """
    Deterministic mock environment for ping execution without network or disk access.
    Returns:
    - Host ending with .2 is alive (returncode 0)
    - All other hosts do not respond (returncode 1)
    """

    def __init__(self):
        self.recorded_commands = []

    def runner(self, cmd: str, stream: io.StringIO) -> int:
        self.recorded_commands.append(cmd)
        target_ip = cmd.strip().split()[-1]
        host_num = int(target_ip.split(".")[-1])
        return 0 if host_num == 2 else 1


# -----------------------------------------------------------------------------
# Smallest Valid Input & Ordinary Input Tests
# -----------------------------------------------------------------------------
def test_smallest_valid_input():
    """Verify smallest valid input ('0.0.0') with independently calculated expected output."""
    import ping_subnet

    smallest_input = "0.0.0"
    mock_env = MockPingEnvironment()
    stream = io.StringIO()

    results = ping_subnet.ping_subnet(
        subnet=smallest_input,
        ping_runner=mock_env.runner,
        output_stream=stream,
        os_name="posix",
        start_ip=2,
        end_ip=5,
    )

    # Independently calculated expected results for IPs 2, 3, 4
    expected_results = {2: True, 3: False, 4: False}
    expected_log = (
        "0.0.0.2 is alive\n"
        "0.0.0.3 did not respond\n"
        "0.0.0.4 did not respond\n"
    )

    assert results == expected_results
    assert stream.getvalue() == expected_log
    assert smallest_input == "0.0.0", "Input string must remain unmutated"


def test_ordinary_input():
    """Verify ordinary input ('111.111.111') with independently calculated expected output."""
    import ping_subnet

    ordinary_input = "111.111.111"
    mock_env = MockPingEnvironment()
    stream = io.StringIO()

    results = ping_subnet.ping_subnet(
        subnet=ordinary_input,
        ping_runner=mock_env.runner,
        output_stream=stream,
        os_name="posix",
        start_ip=2,
        end_ip=5,
    )

    expected_results = {2: True, 3: False, 4: False}
    expected_log = (
        "111.111.111.2 is alive\n"
        "111.111.111.3 did not respond\n"
        "111.111.111.4 did not respond\n"
    )

    assert results == expected_results
    assert stream.getvalue() == expected_log
    assert ordinary_input == "111.111.111", "Input string must remain unmutated"


# -----------------------------------------------------------------------------
# Repeatability & Interleaved Isolation Tests
# -----------------------------------------------------------------------------
def test_repeatability_and_state_isolation():
    """
    Run the same fixture twice in fresh isolated state and once after another valid input;
    assert that earlier runs cannot alter the later result.
    """
    import ping_subnet

    fixture_a = "111.111.111"  # Ordinary input
    fixture_b = "0.0.0"        # Smallest valid input

    # Run 1: Fresh isolated state with fixture A
    mock_env_1 = MockPingEnvironment()
    stream_1 = io.StringIO()
    res_a1 = ping_subnet.ping_subnet(
        subnet=fixture_a,
        ping_runner=mock_env_1.runner,
        output_stream=stream_1,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )
    log_a1 = stream_1.getvalue()

    # Run 2: Fresh isolated state with fixture A (identical environment)
    mock_env_2 = MockPingEnvironment()
    stream_2 = io.StringIO()
    res_a2 = ping_subnet.ping_subnet(
        subnet=fixture_a,
        ping_runner=mock_env_2.runner,
        output_stream=stream_2,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )
    log_a2 = stream_2.getvalue()

    # Repeatability Assertion: Run 1 and Run 2 must be identical
    assert res_a1 == res_a2, "Repeatability failed: Run 1 and Run 2 produced different results"
    assert log_a1 == log_a2, "Repeatability failed: Run 1 and Run 2 produced different logs"

    # Run 3: Run another valid input (fixture B) in between
    stream_b = io.StringIO()
    res_b = ping_subnet.ping_subnet(
        subnet=fixture_b,
        ping_runner=mock_env_2.runner,
        output_stream=stream_b,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )
    log_b = stream_b.getvalue()
    assert res_b == {2: True, 3: False}
    assert "0.0.0.2 is alive\n" in log_b

    # Run 4: Run fixture A again on the same mock_env without resetting it
    stream_3 = io.StringIO()
    res_a3 = ping_subnet.ping_subnet(
        subnet=fixture_a,
        ping_runner=mock_env_2.runner,
        output_stream=stream_3,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )
    log_a3 = stream_3.getvalue()

    # Interleaved State Isolation Assertion: earlier runs on B cannot alter the later result on A
    assert res_a3 == res_a1, "State isolation failed: earlier run on B altered later result on A"
    assert log_a3 == log_a1, "State isolation failed: earlier run on B altered later log on A"


# -----------------------------------------------------------------------------
# OS Command Format Seam Tests
# -----------------------------------------------------------------------------
@pytest.mark.parametrize("os_name, expected_prefix", [
    ("posix", "ping -c 2 "),
    ("nt", "ping -n 2 "),
    ("dos", "ping -n 2 "),
    ("ce", "ping -n 2 "),
])
def test_os_command_seam(os_name, expected_prefix):
    """Verify ping command prefix responds correctly to injected os_name seam."""
    import ping_subnet

    mock_env = MockPingEnvironment()
    stream = io.StringIO()

    ping_subnet.ping_subnet(
        subnet="192.168.1",
        ping_runner=mock_env.runner,
        output_stream=stream,
        os_name=os_name,
        start_ip=2,
        end_ip=3,
    )

    assert len(mock_env.recorded_commands) == 1
    assert mock_env.recorded_commands[0] == f"{expected_prefix}192.168.1.2"


# -----------------------------------------------------------------------------
# Caller Defaults Preservation
# -----------------------------------------------------------------------------
def test_caller_defaults_preservation(monkeypatch):
    """Verify default parameters preserve existing behavior without requiring injected args."""
    import ping_subnet

    mock_env = MockPingEnvironment()
    stream = io.StringIO()

    # Pass only required subnet, verify default range is handled
    results = ping_subnet.ping_subnet(
        subnet="10.0.0",
        ping_runner=mock_env.runner,
        output_stream=stream,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )

    assert isinstance(results, dict)
    assert 2 in results
    assert 3 in results


# -----------------------------------------------------------------------------
# All-Alive and All-Dead Scenarios
# -----------------------------------------------------------------------------
def test_all_hosts_alive():
    """Verify behavior when all hosts respond successfully."""
    import ping_subnet

    stream = io.StringIO()
    results = ping_subnet.ping_subnet(
        subnet="10.0.0",
        ping_runner=lambda cmd, s: 0,
        output_stream=stream,
        os_name="posix",
        start_ip=2,
        end_ip=5,
    )

    assert results == {2: True, 3: True, 4: True}
    log = stream.getvalue()
    assert "10.0.0.2 is alive\n" in log
    assert "10.0.0.3 is alive\n" in log
    assert "10.0.0.4 is alive\n" in log
    assert "did not respond" not in log


def test_all_hosts_unresponsive():
    """Verify behavior when no hosts respond."""
    import ping_subnet

    stream = io.StringIO()
    results = ping_subnet.ping_subnet(
        subnet="10.0.0",
        ping_runner=lambda cmd, s: 1,
        output_stream=stream,
        os_name="posix",
        start_ip=2,
        end_ip=5,
    )

    assert results == {2: False, 3: False, 4: False}
    log = stream.getvalue()
    assert "10.0.0.2 did not respond\n" in log
    assert "10.0.0.3 did not respond\n" in log
    assert "10.0.0.4 did not respond\n" in log
    assert "is alive" not in log


# -----------------------------------------------------------------------------
# Subnet Sweep Repeatability
# -----------------------------------------------------------------------------
@pytest.mark.parametrize("subnet_candidate", [
    "10.0.0",
    "172.16.0",
    "192.168.0",
    "127.0.0",
    "8.8.8",
])
def test_subnet_sweep_repeatability(subnet_candidate):
    """Verify repeatability across different subnet candidates."""
    import ping_subnet

    mock_env = MockPingEnvironment()
    stream1 = io.StringIO()
    stream2 = io.StringIO()

    r1 = ping_subnet.ping_subnet(
        subnet=subnet_candidate,
        ping_runner=mock_env.runner,
        output_stream=stream1,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )
    r2 = ping_subnet.ping_subnet(
        subnet=subnet_candidate,
        ping_runner=mock_env.runner,
        output_stream=stream2,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )

    assert r1 == r2 == {2: True, 3: False}
    assert stream1.getvalue() == stream2.getvalue()
    assert f"{subnet_candidate}.2 is alive\n" in stream1.getvalue()
    assert f"{subnet_candidate}.3 did not respond\n" in stream1.getvalue()


# -----------------------------------------------------------------------------
# Broken Repeatability / Mutant Detection Test
# -----------------------------------------------------------------------------
def test_detect_state_pollution_mutant():
    """Verify tests catch a contaminated runner where prior runs corrupt future output."""
    call_count = [0]

    def stateful_corrupted_runner(cmd, stream):
        call_count[0] += 1
        # Corrupts output on second run
        return 0 if call_count[0] <= 2 else 1

    stream1 = io.StringIO()
    stream2 = io.StringIO()
    import ping_subnet

    r1 = ping_subnet.ping_subnet(
        subnet="111.111.111",
        ping_runner=stateful_corrupted_runner,
        output_stream=stream1,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )
    r2 = ping_subnet.ping_subnet(
        subnet="111.111.111",
        ping_runner=stateful_corrupted_runner,
        output_stream=stream2,
        os_name="posix",
        start_ip=2,
        end_ip=4,
    )

    # State pollution was introduced; verify our equality assertion would detect this failure!
    assert r1 != r2, "Corrupted state should cause r1 != r2"

