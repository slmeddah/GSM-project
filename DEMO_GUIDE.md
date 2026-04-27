# DEMO_GUIDE

## Project description

This project is a safe, educational simulation of a GSM IMSI catcher detection system and rogue base station behavior. It demonstrates how a malicious fake cell tower can attract devices, request identity data, weaken encryption, and how a monitoring dashboard can detect suspicious activity.

## How to install

1. Open a terminal in `/home/night_112/Documents/GSM`.
2. Create a Python virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to run

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Demo steps

1. Start on the **Home** page.
   - Explain GSM, IMSI, and the safe simulation scope.
   - Emphasize that no real radio hardware or IMSI data is used.

2. Visit the **Simulator** page.
   - Show the control panel and simulation configuration.
   - Explain legitimate towers vs. rogue base station parameters.
   - Click **Start Simulation**.

3. Adjust interactive parameters.
   - Toggle the **Rogue Tower Enabled** switch.
   - Change the rogue signal strength and encryption mode.
   - Demonstrate how the system reacts when the rogue tower becomes stronger.

4. Open the **Dashboard** page.
   - Point out risk score cards, alert severity badges, and live events.
   - Explain charts: signal strength, identity requests, risk score, device connections.
   - Show the alert table and describe the most recent warning.

5. Run the **Attack Scenario**.
   - Click the **Run Attack Scenario** button.
   - Walk through each scenario step shown in the UI.
   - Explain how the rogue tower appears, devices switch, identity requests increase, encryption weakens, and alerts are raised.

6. Visit **Vulnerabilities Explained**.
   - Review each vulnerability section.
   - Match the vulnerability names to the simulator indicators and detection rules.

## What to click

- **Start Simulation** on the Simulator page
- **Stop Simulation** to pause behavior
- **Reset Simulation** to clear events and alerts
- **Run Attack Scenario** for a guided demo path
- **Dashboard** to observe alerts and detection metrics
- **Vulnerabilities Explained** for teaching points

## Expected results

- Normal behavior should show legitimate towers and device assignments.
- When the rogue tower is enabled and signal strength is strong, multiple devices will switch to it.
- The system will generate identity request and downgrade events from the rogue tower.
- Alerts should appear with MEDIUM/HIGH/CRITICAL severity.
- The live event log should record suspicious events in real time.

## Screenshots placeholders

- `screenshot-1.png` - Home introduction page
- `screenshot-2.png` - Simulator page with controls
- `screenshot-3.png` - Dashboard with alerts and graphs

## Alert explanations

- `Suspicious tower behavior`: The simulation detected a tower with missing encryption, repeated identity requests, or device switching behavior.
- `Weak or missing encryption`: The rogue tower is advertising A5/0 or unknown encryption.
- `Downgrade attempt observed`: The rogue tower is forcing older GSM connectivity.
- `Multiple devices switched to this tower`: Many devices moved to the same new tower, a sign of overpowered signal.

## Limitations and ethical scope

- This is a simulation only. It does not interact with real cellular networks or radios.
- It does not capture real IMSI/IMEI values.
- It is intended for cybersecurity awareness and educational presentation only.
- Use this demo to explain conceptual risks, not to instruct on building actual intercept systems.
