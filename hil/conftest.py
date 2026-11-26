import os
import time

import pytest
import serial

PORT = os.environ.get("ESP32_PORT", "/dev/esp32")
BAUD = 115200
BOOT_TIMEOUT_S = 15

@pytest.fixture(scope="module")
def boot_log():
    """Reset the ESP32 over USB and return the lines it prints while booting."""
    ser = serial.Serial()
    ser.port = PORT
    ser.baudrate = BAUD
    ser.timeout = 0.5
    ser.dtr = False # keep GPIO high: normal boot, not flashing mode
    ser.rts = False
    ser.open()
    try:
        ser.reset_input_buffer()
        ser.rts = True # pull EN low: hold the chip in reset
        time.sleep(0.1)
        ser.rts = False # release EN: the chips boots

        lines = []
        deadline = time.monotonic() + BOOT_TIMEOUT_S
        while time.monotonic() < deadline:
            raw = ser.readline()
            if not raw:
                continue
            line = raw.decode("utf-8", errors="replace").strip()
            lines.append(line)
            if line.startswith("Vehicle state:"):
                break # last line of the boot sequence

        print("\n--- boot log ---\n" + "\n".join(lines))
        return lines
    finally:
        ser.close()