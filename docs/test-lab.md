# Test lab

The lab is a laptop turned into an always-on Linux test server. It runs a
self-hosted GitHub Actions runner with an ESP32 board on USB, plus the Docker
services used by the API and performance tests.

```text
GitHub Actions ──► self-hosted runner (qa-lab, Ubuntu)
                     ├─ PlatformIO ── USB ──► ESP32 (/dev/esp32) ── I2C ──► OLED
                     ├─ pytest + pyserial (hil/)
                     └─ Docker: Postgres · InfluxDB · Grafana
MacBook ── ssh dev@qa-lab.local ──► qa-lab
```

## Hardware

| Part | Details |
| --- | --- |
| Lab machine | ASUS ROG Zephyrus G14 (GA401), Ryzen 9 5900HS, 16 GB RAM, RTX 3050 Ti 4 GB |
| OS | Ubuntu 26.04, hostname `qa-lab`, user `dev` |
| Board | ESP32 dev board (ESP32-D0WD-V3) with a CP2102 USB-serial bridge (`10c4:ea60`) |
| Display | SSD1306 OLED on I2C address `0x3C` |

## Machine setup

All of this is already configured on `qa-lab`. Use it to rebuild the machine
or to understand how it works.

### Laptop as a server
- **Lid closed keeps running:** `/etc/systemd/logind.conf.d/lid.conf` sets
  `HandleLidSwitch=ignore` (and the docked / external-power variants), then
  reboot.
- **No sleep:** sleep, suspend and hibernate targets are masked with
  `systemctl mask`.
- **Battery kept at 80%:** systemd unit
  `/etc/systemd/system/battery-charge-limit.service` writes `80` to
  `/sys/class/power_supply/BAT0/charge_control_end_threshold` at boot.
- **Wi-Fi without login:** the connection's `psk-flags` is `0`, so the
  password is stored system-wide and Wi-Fi comes up before anyone logs in.
- **Hostname:** `hostnamectl set-hostname qa-lab`, then restart `avahi-daemon`
  so `qa-lab.local` resolves.

### Self-hosted runner
- Installed in `~/actions-runner` as a systemd service:
  `actions.runner.robertoteixeira-qa-automation-lab.qa-lab`.
- Labels: `self-hosted`, `Linux`, `X64`, `hil`.
- Logs: `journalctl -u 'actions.runner.*' -f`.
- Manage it in GitHub: repo Settings → Actions → Runners.

### USB serial for the ESP32
- `dev` is in the `dialout` group.
- udev rule `/etc/udev/rules.d/99-esp32.rules` gives the board a fixed name:
  ```text
  SUBSYSTEM=="tty", ATTRS{idVendor}=="10c4", ATTRS{idProduct}=="ea60", SYMLINK+="esp32", GROUP="dialout", MODE="0660"
  ```
  Reload with `sudo udevadm control --reload && sudo udevadm trigger`, then
  `udevadm settle`.
- ModemManager is disabled and `brltty` removed; both can grab serial ports.
- PlatformIO for CI: `~/.platformio/penv/bin/pio`.

### Docker services
`docker` and `docker compose` are installed; `dev` is in the `docker` group.

## Running the Docker stack

On `qa-lab`, in the working copy `~/Dev/Projects/Personal/qa-automation-lab`:

```bash
git pull
cp .env.example .env        # first time only, then set real passwords
docker compose up -d
docker compose ps           # postgres and influxdb should be healthy
```

| Service | Address | Notes |
| --- | --- | --- |
| Postgres 17 | `192.168.100.15:5432` | user `qa`, database `fleet`, password in `.env` |
| InfluxDB 1.8 | `192.168.100.15:8086` | database `k6`, no auth (LAN only) |
| Grafana 12 | `http://192.168.100.15:3000` | admin login in `.env`; data source `InfluxDB-k6` provisioned from `grafana/provisioning/` |

- `db/init/*.sql` runs **only on the first start** of an empty database.
  To reset to the seed data: `docker compose down -v && docker compose up -d`
  (deletes all data).
- Containers use `restart: unless-stopped`, so they come back after a reboot.
- Never expose ports 5432, 8086 or 3000 to the internet.

Quick checks:
```bash
docker exec -it qa-postgres psql -U qa -d fleet -c "SELECT count(*) FROM telemetry;"
curl -i -XPOST 'http://localhost:8086/write?db=k6' --data-binary 'lab_check value=1'   # expect 204
```

## Hardware-in-the-loop job (`hil-boot`)

Runs on every push to `main` and from the **Run workflow** button
(Actions → CI). Never on pull requests.

1. Checks out this repo and `robertoteixeira/connected-vehicle-lab`
   (branch, tag or commit from the `firmware_ref` input; `main` by default).
2. Writes `firmware/include/AzureIoTSecrets.h.local` from the GitHub secret
   `AZURE_IOT_DEVICE_KEY`.
3. Builds and flashes with `pio run -d firmware-src/firmware -t upload --upload-port /dev/esp32`
   (`upload_speed = 115200` in the firmware's `platformio.ini`; faster speeds
   fail on this bridge).
4. Creates a venv in `hil/` and runs `pytest -v -s --junitxml=results.xml`.
5. Uploads `results.xml` as an artifact and deletes the secrets file.

What the tests check (`hil/test_boot.py`):
- the firmware prints its banner and boot confirmation;
- the OLED is found on I2C at `0x3C`;
- the vehicle starts in a safe state (ignition off, speed 0).

How the capture works (`hil/conftest.py`): opens the port with DTR/RTS low,
clears the input buffer, pulses RTS to reset the chip, reads raw bytes until
the `Vehicle state:` line (15 s timeout) and keeps only lines after the last
`rst:` line. It does not use `readline()` (see AGENTS.md).

Run the tests by hand on `qa-lab`:
```bash
cd ~/actions-runner/_work/qa-automation-lab/qa-automation-lab/hil
.venv/bin/pytest -v -s
```
Set `ESP32_PORT` to use another port. Close any serial monitor first, and
disconnect BLE clients.

Watch the raw serial output without Python:
```bash
stty -F /dev/esp32 115200 raw -echo
timeout 10 cat /dev/esp32      # press EN/RST on the board while it runs
```

## Troubleshooting

| Symptom | Cause / fix |
| --- | --- |
| Job stays queued | Runner offline: `systemctl status 'actions.runner.*'` on qa-lab |
| `/dev/esp32` missing | Board unplugged or udev not applied: `ls -l /dev/esp32`, `udevadm settle` |
| Upload fails at high baud | Keep `upload_speed = 115200` |
| Build fails: `AzureIoTSecrets.h.local` not found | Secret not set or the write step failed |
| Boot log full of repeated fragments | Something reverted to `readline()`; use the raw reader |
| `BLE client connected` in the log | A phone is connected to the board; close the app |
| SSH stops when the lid closes | `lid.conf` missing; recreate and reboot |
