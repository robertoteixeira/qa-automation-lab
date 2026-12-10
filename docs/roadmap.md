# Roadmap

What each folder in this repo will contain, which tools it uses and why. Progress
tracking is private; this file is the stable plan an agent can work from.

Everything tests one product, [Connected Vehicle Lab](https://github.com/robertoteixeira/connected-vehicle-lab):
ESP32 firmware, the Vehicle Lab iOS app, `VehicleLab.Api`, and a planned
**Vehicle Lab Web** dashboard that gives the web suites a real target.

## Tool choices

Demand is a relative score from a review of current QA/SDET job posts:
2 points for each post that requires a skill, 1 for each that lists it as a
bonus. Higher means more often asked for.

| Area | Tools in this lab | Demand | Why |
| --- | --- | --- | --- |
| Web UI | **Playwright** (main, with `playwright-bdd`), **Cypress**, **Selenium (Java + Cucumber)** | web UI 38 · Playwright 23 · Selenium 16 · Cypress 7 | The three most requested web tools. Same journeys in each, so they can be compared |
| API | **Postman/Newman** (+ a **Bruno** variant), **Playwright API**, **Karate** | REST API 58 · Postman 19 | Postman for design and CI runs, Bruno as the growing open-source client, Playwright in code, Karate as the BDD-style API tool |
| Mobile, cross-platform | **Appium + WebdriverIO + Cucumber** (TypeScript), **Maestro** | Appium 8 · WebdriverIO 5 · BDD 20 · Maestro 0 | A widely used industry stack; Maestro is the fast-growing alternative |
| Mobile, native | **XCUITest** | 4 | Native iOS baseline next to the cross-platform suites |
| Agent-driven mobile | **agent-device** (Callstack, open source) | agent-device 0 · AI-assisted QA 28% of posts | CLI that lets a coding agent (Claude Code) drive iOS/Android simulators and real phones, collect evidence and record replayable steps. No AI inside |
| Keyword-driven | **Robot Framework** | 7 | Common in enterprise and embedded QA; one tool across HIL, API and web |
| Performance | **k6** + InfluxDB + Grafana, **JMeter** | 37 | k6 is scriptable and wired to the lab; JMeter is still named very often in job posts |
| Mocks, data, contracts | **WireMock** or **Mockoon**, **Faker**, **Testcontainers**, later **Pact** | mocking 9 · test data 8 · Pact 10 | Control dependencies and data so tests are repeatable and can force error states |
| Accessibility · security | **axe** · **OWASP ZAP** baseline | 8 · 17 | Quick, visible quality gates |
| AI agents | **Claude Agent SDK** or **LangGraph** (Python), **MCP**, **OpenTelemetry** + Grafana Tempo, **promptfoo** | LLM testing 13 · AI mentioned in 34% of posts | A small agent in code, traced end to end and evaluated in CI: how to test non-deterministic, multi-step systems |
| AI-native E2E | **Momentic** (free tier) | Momentic 0 · AI-assisted QA 28% of posts | Tests as plain-English YAML in the repo, self-healing, CLI + MCP server for coding agents. Compared against the hand-written Playwright suite on the same journeys |
| Hardware | **pytest + pyserial**, later **bleak** (BLE) | HIL 10 | |
| Languages | **TypeScript** (web, API, perf), **Python** (HIL, AI, Robot), **Java** (Selenium suite), **Swift** (iOS) | TS 20 · Python 30 · Java 13 | Java + Selenium + Cucumber is common in consultancy and banking roles |

Not planned, and why:
- **Espresso:** no Android app yet. Add if a native Android client is built.
- **Detox:** React Native only. Add if a React Native client is built.
- **REST Assured:** Java is covered by the Selenium suite; add REST Assured later if Java API posts keep appearing.
- **Message queues:** niche in the posts.
- **Gatling, Locust, TestNG, NUnit, Puppeteer and similar:** alternatives to tools already in the lab; one well-understood tool per category is the goal.

## Layers

### Vehicle Lab Web (system under test, built in week 3)
A small web dashboard in connected-vehicle-lab, on top of `VehicleLab.Api`.
Suggested stack: React + TypeScript (Vite), served next to the API in the lab's
Docker Compose. Built to be tested:
- **Login** (simple credentials, so auth flows can be tested)
- **Fleet list** with search, filter and pagination
- **Vehicle detail** with the latest telemetry and a history chart
- **Add / edit vehicle form** with validation errors (bad VIN, missing model)
- Stable `data-testid` attributes, loading and error states, and an empty state

### `api/` (weeks 2 and 4)
- **Week 2:** extend `VehicleLab.Api` with vehicles and telemetry endpoints on
  the lab Postgres (`fleet` database, schema in `db/init/`). Write
  `docs/api-test-cases.md` (status codes, schemas, auth, negative and boundary
  cases such as negative speed or throttle over 100), then a Postman
  collection run by Newman in CI with an HTML report, and the same
  collection in Bruno. Generate test data (VINs, vehicles, telemetry) with
  Faker instead of hardcoding it.
- **Week 4:** the same cases as Playwright API tests (TypeScript, JSON schema
  validation) and as a Karate suite. One report published to GitHub Pages.
  The Playwright API tests start their own throwaway Postgres with
  **Testcontainers**, so every run starts clean instead of sharing the lab
  database.
- **Later, Pact:** consumer-driven contract tests between Vehicle Lab Web
  (consumer) and `VehicleLab.Api` (provider).
- Never assume database IDs: Postgres sequences skip values after failed
  inserts. Read IDs from responses.

### `web/` (weeks 3 and 7)
- **Week 3, Playwright:** login, fleet search, vehicle detail, add vehicle
  (happy path and validation), written as Gherkin features with
  `playwright-bdd`. Page Object Model, fixtures, 3 browsers in parallel,
  traces and screenshots on failure, CI on GitHub-hosted runners.
  Error and edge states (500s, slow responses, bad JSON, empty fleet) are
  tested against a **WireMock** or **Mockoon** fake of the API, so they do
  not depend on breaking the real backend.
- **Week 7, Cypress and Selenium:** the same journeys in both
  (`web/cypress/`, `web/selenium/`), plus a short comparison in `docs/`
  (speed, waits, debugging, flakiness). Selenium in **Java + Cucumber +
  JUnit** (Maven), the stack many consultancies and banks use.

### `perf/` (week 5)
- k6 scripts simulating a fleet posting telemetry: load, stress and spike.
- The main load test also as a JMeter plan (`perf/jmeter/`), run headless in
  CI, with a short k6 vs JMeter comparison.
- Results to InfluxDB (`k6 run --out influxdb=http://<lab>:8086/k6`), shown in
  Grafana; thresholds (for example p95 < 300 ms) fail the pipeline.
- Portfolio output: Grafana screenshot and a results write-up in `docs/`.

### `mobile/` (week 6)
Vehicle Lab iOS app on the simulator, with the BLE layer mocked (the simulator
has no Bluetooth). Runs on a Mac or GitHub's macOS runners.
- **Appium + WebdriverIO + Cucumber (TypeScript):** Gherkin features, step
  definitions and page objects for scanning, connecting to a mocked vehicle,
  live telemetry and Wi-Fi provisioning validation.
- **XCUITest:** the same journeys natively, for comparison.
- **Maestro:** the same journeys as YAML flows.
- **agent-device:** Claude Code explores the iOS app from a short brief
  (scan, connect, telemetry, Wi-Fi provisioning) and files what it finds
  with screenshots and logs. Then record the useful runs as replay scripts
  and run them in CI. Also try it on a real iPhone with the real board
  (BLE not mocked), which the simulator suites cannot do. Compare with the
  scripted suites: setup time, stability, what the agent finds that the
  scripts miss, and false alarms.
- Accessibility (VoiceOver) checks, and a Proxyman write-up on breaking API
  responses.
- Later: real iPhone + ESP32 end-to-end.

### Quality gates (week 7)
- axe accessibility scan and OWASP ZAP baseline scan of Vehicle Lab Web in CI.

### `ai-eval/` (week 9): a fleet agent, traced and evaluated
Goal: test an agent, not just a single LLM answer. An agent picks tools,
calls APIs and takes several steps, so it can fail in more ways.
- **Agent:** a small Python agent (Claude Agent SDK or LangGraph) that
  answers fleet questions such as "which vehicles reported low battery
  today?". Model: Claude Haiku through the API, or a local Ollama model if
  it handles tool calls well enough (the G14 GPU has 4 GB VRAM).
- **MCP server:** exposes the fleet Postgres database (read-only) and the
  VehicleLab API as tools. Only the tools the agent needs, nothing that
  writes data.
- **Tracing:** OpenTelemetry spans for every step (agent run, model call,
  tool call) sent to Grafana Tempo, added to the Docker Compose stack next
  to Grafana. A wrong answer must be traceable to the prompt, model call
  or tool result that caused it.
- **Evals in CI:** a benchmark of questions with known answers from the
  seed data. promptfoo checks the final answer (exact facts plus
  LLM-as-a-judge) and the tool calls (right tools, no unneeded ones). The
  job fails when a prompt or model change breaks behaviour.
- **`ai-eval/README.md`:** answers four questions for this agent: which
  tools and data can it reach, how do you trace a wrong answer, how do you
  know it still works after a change, and what is logged for accountability.
- **Momentic** (`ai-e2e/`): the week 3 web journeys (and the week 6 iOS
  simulator flows, if the free tier allows) as Momentic YAML tests, run
  from the CLI locally and in GitHub Actions. Compare with Playwright:
  authoring time, flakiness, what self-healing fixes after a UI change,
  and where it gets things wrong. Write the findings in `ai-e2e/README.md`.
  Watch the free tier ($50 of usage a month).

### `hil/` and Robot Framework (done, more in week 10)
- Done: boot tests (see `docs/test-lab.md`).
- Week 10: BLE tests with `bleak` against `connected-vehicle-lab/docs/BLE_PROTOCOL.md`,
  Wi-Fi provisioning end to end, firmware unit tests.
- **Robot Framework** suite in `robot/`: keyword-driven tests for the board
  (serial), the API (RequestsLibrary) and the web dashboard (Browser library),
  showing one tool across three layers.

### Other
- `docs/test-strategy.md` (week 1): risks, test levels, what to automate and
  why.
- ISTQB Foundation (week 8).
