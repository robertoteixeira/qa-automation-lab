import os
import time

import pytest
import serial

PORT = os.environ.get("ESP32_PORT", "/dev/esp32")
BAUD = 115200
BOOT_TIMEOUT_S = 15

def collapse_repeats(lines):
    """Turn runs of identical lines into one line with a count, e.g. 'try 0x400805e4  (x4186)'."""
    collapsed = []
    for line in lines:
        if collapsed and collapsed[-1][0] == line:
            collapsed[-1][1] += 1
        else:
            collapsed.append([line, 1])
    return [f"{text}  (x{count})" if count > 1 else text for text, count in collapsed]


def read_boot_lines(ser, timeout_s):
    """Read raw bytes and split them into lines ourselves (avoids readline() replaying stale data)."""
    buffer = b""
    lines = []
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        chunk = ser.read(ser.in_waiting or 1)
        if not chunk:
            continue
        buffer += chunk
        while b"\n" in buffer:
            raw, buffer = buffer.split(b"\n", 1)
            line = raw.decode("utf-8", errors="replace").strip()
            lines.append(line)
            if line.startswith("Vehicle state:"):
                return lines  # last line of the boot sequence
    return lines


def lines_since_last_reset(lines):
    """Keep only what the chip printed after its last reset ('rst:...' is the ROM's first line)."""
    starts = [i for i, line in enumerate(lines) if line.startswith("rst:")]
    return lines[starts[-1]:] if starts else lines


@pytest.fixture(scope="module")
def boot_log():
    """Reset the ESP32 over USB and return the lines it prints while booting."""
    ser = serial.Serial()
    ser.port = PORT
    ser.baudrate = BAUD
    ser.timeout = 0.5
    ser.dtr = False  # keep GPIO0 high: normal boot, not flashing mode
    ser.rts = False
    ser.open()
    try:
        time.sleep(0.1)  # let the port settle before clearing it
        ser.reset_input_buffer()
        ser.rts = True  # pull EN low: hold the chip in reset
        time.sleep(0.1)
        ser.rts = False  # release EN: the chip boots

        lines = lines_since_last_reset(read_boot_lines(ser, BOOT_TIMEOUT_S))
        print("\n--- boot log ---\n" + "\n".join(collapse_repeats(lines)))
        return lines
    finally:
        ser.close()
