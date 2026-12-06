# HubSpot CRM Behavior & Load Simulator

A **Playwright**-based browser automation tool designed for QA testing, UI load simulation, and realistic user behavior modeling inside HubSpot CRM portals. Includes a **Tkinter GUI** control panel, a **CLI scheduler** with working-hours awareness, isolated persistent browser profiles, and a **macro recorder/player**.

## Key Features

- **Multi-Session Browser Simulation:** Runs concurrent or scheduled Playwright Chromium sessions with randomized user-agents, viewports, locales, and timezones.
- **Probabilistic Human-Like CRM Actions:** Weighted behavior engine (`behavior_engine.py`) simulating realistic navigation across Deals, Contacts, Companies, Notes, Tasks, and Global Search.
- **Macro Recorder & Player:** Record custom browser flows into JSON (`macro_recorder.py`) and replay them inside automated sessions (`macro_player.py`).
- **Tkinter GUI & CLI Runner:** Manage user profiles, toggle headless/slow-motion/video-recording modes, tune session timings, and monitor live session logs from `gui.py` or run unattended via `runner.py`.
- **Isolated Persistent Profiles:** Stores per-user browser state and locally encrypted profile credentials outside version control.

## Quick Start

```bash
cd hubspot_simulator

python -m venv .venv
# Activate venv (Linux/macOS: source .venv/bin/activate | Windows: .venv\Scripts\Activate.ps1)

pip install -r requirements.txt
playwright install chromium

# Set your target HubSpot Portal ID (or edit hubspot_simulator/config.py)
export HUBSPOT_PORTAL_ID="12345678"

# Launch GUI control panel
python gui.py
```

## Documentation

For detailed setup, macro recording instructions, and CSS selector maintenance, see [`hubspot_simulator/README.md`](hubspot_simulator/README.md) (in Russian).

## License

[MIT](LICENSE)
