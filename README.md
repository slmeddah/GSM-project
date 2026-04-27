# GSM IMSI Catcher Detection System and Rogue Base Station Simulator

**Safe educational lab simulation for cybersecurity presentations.** This project simulates GSM cell tower and device behavior entirely in software. No real radio, hardware, or real IMSI/IMEI data is used.

## Features

- Full-stack Flask web application
- SQLite-backed simulation dataset
- Rogue base station simulator with interactive controls
- Detection dashboard with risk scoring and alerts
- Live event log and Chart.js visualizations
- Scenario mode for step-by-step presentation demo
- Educational vulnerability explanations and recommendations

## Installation

```bash
cd /home/night_112/Documents/GSM
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Running the app

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Database initialization

The app will automatically create `data/gsm_simulation.db` and seed sample tower and device data on first launch.

## Project structure

- `app.py` - Flask server and API routes
- `database.py` - SQLite database management and seeding
- `detection_engine.py` - detection rules and alert generation
- `simulator.py` - simulated tower/device behavior and scenario control
- `templates/` - HTML views
- `static/css/style.css` - dark dashboard styling
- `static/js/dashboard.js` - dashboard charts and polling
- `static/js/simulator.js` - simulator controls and API actions
- `data/gsm_simulation.db` - simulation database file

## Demo scenario

1. Visit the home page to explain GSM, IMSI, and safe simulation rules.
2. Open the Simulator page and start the simulation.
3. Toggle Rogue Tower and adjust signal properties.
4. View the Dashboard page for alerts, risk scores, and live events.
5. Run the Presentation Scenario to demonstrate step-by-step attack behavior.

## Screenshots

- `screenshot-1.png` - Home page introduction
- `screenshot-2.png` - Simulator controls
- `screenshot-3.png` - Alert dashboard

## Future improvements

- Add user accounts and history playback
- Add graph-based device mobility visualization
- Support custom scenario presets
- Expand detection rules with additional anomaly patterns
