def test_firmware_boots(boot_log):
    assert "Connected Vehicle Lab" in boot_log
    assert "ESP32 booted successfully" in boot_log

def test_oled_detected_on_i2c(boot_log):
    assert "I2C device found at address 0x3C" in boot_log, "OLED not found on the I2C bus"

def test_vehicle_starts_in_safe_state(boot_log):
    state = next((line for line in boot_log if line.startswith("Vehicle state:")), None)
    assert state is not None, "Vehicle state line never printed"
    assert "ignition=OFF" in state
    assert "speed=0.0 km/h" in state    
