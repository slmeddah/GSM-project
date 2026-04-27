# GSM IMSI Catcher Detection System - Complete Guide

## Overview

This document provides a comprehensive guide to the GSM IMSI Catcher Detection System and Rogue Base Station Simulator. This is an educational cybersecurity tool that simulates GSM network behavior to demonstrate IMSI catcher (Stingray) detection techniques.

**Important**: This is a safe, software-only simulation. No real GSM hardware, radio signals, or actual IMSI/IMEI data is used.

---

## What Was Done (Setup and Fixes)

### Initial Issues and Fixes

1. **Flask Version Compatibility Issue**
   - **Problem**: The original `requirements.txt` specified `Flask==2.3.4`, but this version was not available in the package repository.
   - **Solution**: Updated `requirements.txt` to use `Flask` (latest version: 3.1.3).

2. **Deprecated Flask Method**
   - **Problem**: The code used `@app.before_first_request`, which was removed in Flask 3.x.
   - **Solution**: Moved initialization code to the `if __name__ == "__main__":` block in `app.py`.

### Code Changes Made

#### requirements.txt

```diff
- Flask==2.3.4
+ Flask
```

#### app.py

- Removed `@app.before_first_request` decorator
- Added initialization code directly in the main block:

```python
if __name__ == "__main__":
    # Create database and seed sample data if needed
    db.initialize()
    db.seed_sample_data()
    engine.start_background_loop()
    app.run(debug=True)
```

---

## Demo Scenario

The system includes a 7-step educational demonstration of an IMSI catcher attack and detection:

### Step-by-Step Scenario

1. **Normal Network Behavior** (6 seconds)
   - Baseline legitimate GSM network activity
   - Legitimate towers broadcasting normally
   - Devices connecting to appropriate towers

2. **Rogue Tower Appears** (6 seconds)
   - A suspicious base station appears with unusually strong signal
   - Rogue tower broadcasts with higher power than legitimate towers
   - Different MCC/MNC codes indicating foreign operator

3. **Devices Switch to Rogue Tower** (6 seconds)
   - Mobile devices automatically connect to the stronger rogue signal
   - Rogue tower begins capturing device connections
   - Location tracking becomes possible

4. **Identity Requests** (6 seconds)
   - Rogue tower repeatedly requests device identities (IMSI/IMEI)
   - Unusual frequency of identity requests detected
   - Privacy violation begins

5. **Encryption Weakens** (6 seconds)
   - Rogue tower forces encryption downgrade to A5/0 (weak encryption)
   - Legitimate A5/1 encryption is bypassed
   - Communications become interceptable

6. **Detection Raises Alerts** (6 seconds)
   - Detection engine identifies suspicious patterns
   - High/critical risk alerts generated
   - Multiple red flags trigger automated detection

7. **Mitigation Recommendations** (6 seconds)
   - System provides security recommendations
   - Suggests countermeasures and monitoring
   - Educational outcomes presented

---

## Code Architecture and Explanation

### Project Structure

```
GSM/
├── app.py                 # Flask web server and API routes
├── database.py           # SQLite database management
├── detection_engine.py   # Risk scoring and alert generation
├── simulator.py          # Simulation engine and scenario control
├── requirements.txt      # Python dependencies
├── README.md            # Project documentation
├── data/
│   └── gsm_simulation.db # SQLite database file
├── static/
│   ├── css/
│   │   └── style.css    # Dark dashboard styling
│   └── js/
│       ├── dashboard.js # Dashboard charts and polling
│       └── simulator.js # Simulator controls and API calls
└── templates/
    ├── base.html        # Base HTML template
    ├── dashboard.html   # Main dashboard view
    ├── index.html       # Home page
    ├── simulator.html   # Simulator controls
    └── vulnerabilities.html # Educational content
```

### Core Components

#### 1. app.py - Web Server

- **Flask Application**: Main web server with routes for all pages
- **API Endpoints**: RESTful APIs for data retrieval and control
- **Initialization**: Sets up database, simulation engine, and detection engine

**Key Routes:**

- `/` - Home page with GSM concepts
- `/dashboard` - Real-time monitoring dashboard
- `/simulator` - Simulation controls
- `/vulnerabilities` - Educational content
- `/api/*` - Data and control APIs

#### 2. database.py - Data Management

- **SQLite Database**: Lightweight, file-based database
- **Schema Management**: Creates tables for towers, devices, alerts, events
- **Data Seeding**: Populates sample legitimate towers and devices
- **CRUD Operations**: Create, read, update, delete operations

**Database Tables:**

- `towers` - Cell tower information
- `devices` - Mobile device data
- `alerts` - Detection alerts
- `events` - System events log

#### 3. simulator.py - Simulation Engine

- **Background Threading**: Continuous simulation loop
- **Tower Management**: Creates and manages legitimate and rogue towers
- **Device Simulation**: Simulates mobile device behavior
- **Scenario Control**: 7-step attack demonstration
- **Event Generation**: Creates realistic network events

**Key Features:**

- Dynamic tower creation based on configuration
- Signal strength simulation with random variation
- Device connection logic (strongest signal preference)
- Rogue tower behavior (identity requests, encryption downgrades)

#### 4. detection_engine.py - Risk Analysis

- **Pattern Recognition**: Identifies suspicious tower behavior
- **Risk Scoring**: Calculates threat levels for towers
- **Alert Generation**: Creates alerts based on detection rules
- **Network Evaluation**: Continuous monitoring of network state

**Detection Rules:**

- Unusual signal strength patterns
- Foreign MCC/MNC codes
- Frequent identity requests
- Encryption downgrade attempts
- Abnormal broadcast intervals

### Frontend Components

#### JavaScript Files

- **dashboard.js**: Updates charts, polls API for live data
- **simulator.js**: Handles simulator controls, sends configuration

#### HTML Templates

- **Responsive Design**: Mobile-friendly interface
- **Real-time Updates**: Live data via JavaScript polling
- **Chart.js Integration**: Visual risk scoring and statistics

---

## Complete Workflow

### Installation and Setup

1. **Navigate to Project Directory**

   ```bash
   cd /home/night_112/Documents/GSM
   ```

2. **Create Virtual Environment**

   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/Mac
   # OR
   venv\Scripts\activate     # Windows
   ```

3. **Install Dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Start Application**

   ```bash
   python app.py
   ```

5. **Access Web Interface**
   - Open browser: `http://127.0.0.1:5000`

### Using the System

#### Step 1: Understand Concepts

- Visit home page (`/`) to learn GSM basics
- Read about IMSI catchers and detection methods

#### Step 2: Monitor Dashboard

- Navigate to `/dashboard`
- View initial network statistics
- Observe risk scoring and alerts

#### Step 3: Configure Simulator

- Go to `/simulator`
- Adjust parameters:
  - Number of legitimate towers (1-8)
  - Number of devices (2-12)
  - Rogue tower settings (signal strength, encryption, etc.)

#### Step 4: Start Simulation

- Click "Start Simulation"
- Watch towers and devices populate
- Monitor live event log

#### Step 5: Run Attack Scenario

- Click "Run Attack Scenario"
- Observe 7-step demonstration:
  1. Normal network
  2. Rogue appears
  3. Devices switch
  4. Identity requests
  5. Encryption weakens
  6. Alerts trigger
  7. Mitigation shown

#### Step 6: Analyze Results

- Check dashboard for risk scores
- Review alerts in alerts table
- Examine event log for detailed activity

#### Step 7: Experiment Further

- Modify simulator parameters
- Create custom scenarios
- Test different detection thresholds

### Educational Outcomes

- **Understand GSM Vulnerabilities**: Learn how IMSI catchers work
- **Detection Techniques**: See automated pattern recognition
- **Risk Assessment**: Observe real-time threat scoring
- **Mitigation Strategies**: Review security recommendations

### Troubleshooting

- **Flask Not Found**: Ensure virtual environment is activated
- **Port Already in Use**: Kill process on port 5000 or change port
- **Database Issues**: Delete `data/gsm_simulation.db` and restart
- **No Updates**: Check browser console for JavaScript errors

---

## Technical Specifications

- **Backend**: Python 3.x with Flask web framework
- **Database**: SQLite 3 (file-based)
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Charts**: Chart.js for data visualization
- **Threading**: Background simulation with Python threading
- **Real-time Updates**: AJAX polling every 2 seconds

## Security Notes

- **Educational Only**: No real GSM interception capabilities
- **Safe Simulation**: All data is synthetic and local
- **No Network Access**: Does not communicate with real cellular networks
- **Privacy Compliant**: No actual device identifiers used

---

_Generated on April 26, 2026_
_GSM IMSI Catcher Detection System v1.0_</content>
<parameter name="filePath">/home/night_112/Documents/GSM/COMPLETE_GUIDE.md
