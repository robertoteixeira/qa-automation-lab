# QA Automation Lab

![CI](https://github.com/robertoteixeira/qa-automation-lab/actions/workflows/ci.yml/badge.svg)

A hands-on test automation lab covering web, API, mobile, performance, AI evaluation and real hardware, all running in CI.

| Layer | Folder | Tools | Status |
| --- | --- | --- | --- |
| Hardware-in-the-loop | `hil/` | Python, pytest, pyserial, PlatformIO | Done: boot tests on a real ESP32 in CI |
| Test infrastructure | `docker-compose.yml` | Docker Compose, Postgres, InfluxDB, Grafana | Done |
| API | `api/` | Postman/Newman, Playwright | Planned |
| Web E2E | `web/` | Playwright + TypeScript | Planned |
| Performance | `perf/` | k6, InfluxDB, Grafana | Planned |
| Mobile | `mobile/` | XCUITest, Appium | Planned |
| AI evaluation | `ai-eval/` | Python, promptfoo / DeepEval | Planned |

System under test for mobile, API and hardware: [Connected Vehicle Lab](https://github.com/robertoteixeira/connected-vehicle-lab).

## How it runs

- **CI:** GitHub Actions. Hardware jobs run on a self-hosted Ubuntu runner with the ESP32 connected over USB; they never run on pull requests.
- **Hardware-in-the-loop:** every push to `main` builds the latest firmware, flashes the board, resets it and checks its boot log with pytest. Use **Actions → CI → Run workflow** to flash and test any firmware branch (`firmware_ref` input).
- **Services:** Postgres (fleet test data), InfluxDB and Grafana (performance results) run with Docker Compose on the lab machine.

Details: [docs/test-lab.md](docs/test-lab.md) (lab setup) and [docs/roadmap.md](docs/roadmap.md) (plan and tool choices).
