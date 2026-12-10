# Agent guide: qa-automation-lab

Read this first. It is the handoff for any agent continuing this project
without the original conversation.

## What this repo is

A public portfolio lab by Roberto Teixeira. It shows test automation across
layers (web, API, mobile, performance, AI agents and evaluation, hardware-in-the-loop),
all running in GitHub Actions. The system under test for mobile, API and
hardware work is his other repo,
[connected-vehicle-lab](https://github.com/robertoteixeira/connected-vehicle-lab)
(ESP32 firmware, SwiftUI iOS app "Vehicle Lab", ASP.NET `VehicleLab.Api`).

Setup details for the lab machine are in [docs/test-lab.md](docs/test-lab.md).
The plan for every layer (tools, why they were chosen, what each folder will
contain) is in [docs/roadmap.md](docs/roadmap.md).

## Working with Roberto

- **He runs commands himself.** Give step-by-step instructions; do not assume
  you can run anything on his machines unless you have a tool for it.
- **He edits files in VS Code.** Never give `cat > file <<EOF` heredocs for
  him to paste. Say which file to create or change and show its content.
- **Explain Python.** He knows Swift/XCTest well but is new to Python. Compare
  to Swift where it helps.
- **Be direct and short.** He dislikes long explanations and being asked
  things the agent could check itself. Check the repo before asking.
- **Verify before claiming.** When something is "done", check the CI log or
  the files.

## Machines and where things run

| Machine | Role |
| --- | --- |
| MacBook (personal) | Editing, git commits and pushes. Repo at `~/Dev/Projects/Personal/qa-automation-lab`. |
| G14 lab machine (`qa-lab`, Ubuntu) | Self-hosted GitHub Actions runner, ESP32 on USB, Docker stack. Headless; reached with `ssh dev@qa-lab.local` (LAN IP `192.168.100.15`). |

The G14 has two copies of this repo:
- `~/Dev/Projects/Personal/qa-automation-lab`: working copy with `.env`,
  used for `docker compose`. Update with `git pull`.
- `~/actions-runner/_work/qa-automation-lab/qa-automation-lab`: owned by
  the runner, wiped on every job. Do not edit it.

## Repo layout

| Path | Status |
| --- | --- |
| `.github/workflows/ci.yml` | Jobs: `repo-sanity` (GitHub-hosted), `lab-check` and `hil-boot` (self-hosted, label `hil`) |
| `hil/` | Done: pytest + pyserial boot tests for the ESP32 |
| `docker-compose.yml`, `db/init/`, `grafana/` | Done: Postgres 17 (fleet schema + seed), InfluxDB 1.8 (db `k6`), Grafana 12 (data source provisioned as code) |
| `web/`, `api/`, `mobile/`, `perf/`, `ai-eval/`, `ai-e2e/` | Empty, planned (see study plan below) |
| `robot/` | Not created yet; Robot Framework suite planned for week 10 |
| `docs/` | `test-lab.md`, `roadmap.md`; `test-strategy.md` still to write |

## Rules

- **Hardware jobs never run on pull requests.** `lab-check` and `hil-boot`
  use `if: github.event_name != 'pull_request'`. Anyone can open a PR on a
  public repo; keep the self-hosted runner away from PR code.
- **Secrets stay out of git.** The firmware needs
  `firmware/include/AzureIoTSecrets.h.local`; CI writes it from the GitHub
  secret `AZURE_IOT_DEVICE_KEY` and deletes it at the end. `.env` is
  git-ignored; `.env.example` holds placeholders only.
- **The firmware's boot log is a test contract.** `hil/test_boot.py` asserts
  exact serial lines. The contract is documented in
  `connected-vehicle-lab/docs/testing.md`; change both together.
- **Do not use `serial.readline()` for the boot capture.** On the G14
  (Python 3.14, pyserial 3.5) it replayed stale fragments thousands of times.
  `hil/conftest.py` reads raw bytes, splits lines itself and keeps only lines
  after the chip's last `rst:` line. Raw `cat`, and pyserial `read()`, were
  verified clean.
- **Bench rule:** no BLE client (for example the iOS app) connected during
  boot tests.

## Study plan and tracking

Detailed planning and progress tracking are private. If `AGENTS.local.md`
exists next to this file (it is git-ignored), read it: it holds the personal
context, tracking links and rules that do not belong in a public repo.

Plan in short (details per layer in `docs/roadmap.md`):

| Week | Work |
| --- | --- |
| 0 | Lab setup. Done except **Ollama** (3-4B model; GPU has 4 GB VRAM). Android emulator dropped (no Android app). |
| 1 | `docs/test-strategy.md` for the Vehicle Lab app |
| 2 | Extend `VehicleLab.Api` with vehicles/telemetry endpoints on the lab Postgres; Postman + Newman in CI, plus Bruno; Faker for test data |
| 3 | Build **Vehicle Lab Web** (React + TypeScript dashboard in connected-vehicle-lab) and a Playwright suite for it, in Gherkin with `playwright-bdd`; error states against a WireMock/Mockoon fake API |
| 4 | API tests in code: Playwright API (TypeScript, Testcontainers Postgres) and Karate; Pact contracts later |
| 5 | k6 load tests against the API, results to InfluxDB/Grafana, thresholds in CI; the main test also in JMeter |
| 6 | Mobile on the iOS simulator with BLE mocked: Appium + WebdriverIO + Cucumber suite, XCUITest, Maestro; agent-device (Claude Code driving the app, then replay in CI, plus a real-iPhone run with the board) |
| 7 | Same web journeys in Cypress and in Selenium (Java + Cucumber); axe and OWASP ZAP scans |
| 8 | ISTQB Foundation study |
| 9 | Fleet agent in Python (Claude Agent SDK or LangGraph) with an MCP server over the fleet DB and API, OpenTelemetry traces to Grafana Tempo, promptfoo evals in CI; AI-native E2E with Momentic, compared against the Playwright suite |
| 10 | More HIL (BLE with `bleak`, Wi-Fi provisioning, firmware unit tests) and a Robot Framework suite across HIL, API and web |

## Current status (2026-12-05)

- Done: lab machine, HIL boot pipeline (with a manual **Run workflow** button
  and `firmware_ref` input), Docker stack, docs, roadmap.
- **Next:** Week 0 Ollama (optional, can wait until week 9), then Week 1
  `docs/test-strategy.md`, then Week 2 (API endpoints + Postman/Newman).

## When a layer is finished

1. Suite green in CI.
2. Update the README layer table and `docs/roadmap.md`.
3. Update the private tracking described in `AGENTS.local.md`, if present.

## Open items

- `actions/upload-artifact@v4` warns about Node 20; bump it next time
  `ci.yml` changes.
- Cross-repo trigger (saved for later): run `hil-boot` when
  `connected-vehicle-lab` pushes, via `repository_dispatch` and a
  fine-grained token; maybe a nightly schedule. A manual **Run workflow**
  button with a `firmware_ref` input already exists.
- G14 has a duplicate PlatformIO: `~/.local/bin/pio` (6.1.19) next to the one
  CI uses, `~/.platformio/penv/bin/pio` (6.2.0). Remove the old one.
- Battery charge limit (80%) on the G14 still to confirm after a discharge
  cycle: `cat /sys/class/power_supply/BAT0/{capacity,status}`.
- README layer table should be updated as each week lands.
