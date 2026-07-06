# KPI Analytics Application

A Python Command Line Interface (CLI) for querying telecom KPI data from a national multi-vendor report dataset. Built as an internship assignment demonstrating Python engineering, data analysis, Linux proficiency, and AWS EC2 deployment.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Features](#features)
3. [Dataset Schema](#dataset-schema)
4. [Folder Structure](#folder-structure)
5. [Installation](#installation)
6. [Running Locally](#running-locally)
7. [Using the CLI](#using-the-cli)
8. [Flask REST API](#flask-rest-api)
9. [Docker](#docker)
10. [AWS EC2 Deployment](#aws-ec2-deployment)
11. [Troubleshooting](#troubleshooting)
12. [Screenshots](#screenshots)

---

## Project Overview

This application loads a telecom KPI dataset (CSV) and allows users to:

- Browse all 157 unique KPI names
- Query KPI values by KPI Name, Technology, and Circle
- Use case-insensitive search (APR = apr = Apr)
- Get autocomplete suggestions while typing KPI names
- Query the same data via a REST API (bonus)

The application is designed for both local development and production deployment on AWS EC2.

---

## Features

| Feature | Description |
|---|---|
| List KPI Names | Displays all 157 unique KPI names in a numbered list |
| KPI Query | Filter by KPI Name + Technology + Circle |
| Case-Insensitive Search | All inputs work regardless of capitalisation |
| Autocomplete | Type a partial KPI name and get matching suggestions |
| Error Handling | Friendly error messages, application never crashes |
| Logging | Full audit trail in `logs/app.log` |
| Flask REST API | Queryable HTTP endpoints (bonus) |
| Docker Support | Containerised CLI and API services (bonus) |

---

## Dataset Schema

The dataset is a wide-format CSV with **4,199 rows × 30 columns**.

| Column | Type | Description |
|---|---|---|
| `TECH` | string | Technology: 2G, 4G, 2G/4G, 2G/4G/5G |
| `CATEGORY` | string | KPI category (Critical KPIs, Voice, Quality, etc.) |
| `KPI NAME` | string | 157 unique KPI names |
| `TIME GRANULARITY` | string | 24 Hrs, DBH, NBH, BBH |
| `UNIT OF MEASUREMENT` | string | %, Erlang, Count, Mbps, etc. |
| `Date` | string | Date of the record |
| `APR` … `UPW` | float | 23 circle columns (one column per telecom circle) |

**The 23 Telecom Circles:**
APR, ASM, BIH, CHN, DEL, GUJ, HAR, HPR, JNK, KAR, KER, KOL, MAH, MPCG, MUM, NES, ODI, PNB, RAJ, ROB, TNC, UPE, UPW

---

## Folder Structure

```
kpi_analytics/
│
├── data/
│   └── dataset.csv                  ← Telecom KPI dataset
│
├── src/
│   ├── main.py                      ← CLI entry point & menu loop
│   ├── analytics.py                 ← Data loading & query engine
│   ├── utils.py                     ← Display & input helpers
│   └── config.py                    ← All constants & settings
│
├── logs/
│   └── app.log                      ← Auto-generated runtime log
│
├── screenshots/                     ← Submission screenshots
│
├── app.py                           ← Flask REST API (bonus)
├── Dockerfile                       ← Docker image definition
├── docker-compose.yml               ← Docker Compose services
├── requirements.txt                 ← Python dependencies
└── README.md                        ← This file
```

---

## Installation

### Prerequisites

- Python 3.10 or above
- pip
- git (optional)

### Step 1 — Clone or Download the Project

```bash
git clone <your-repo-url>
cd kpi_analytics
```

Or unzip the downloaded project folder.

### Step 2 — Create a Virtual Environment

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

You should see `(venv)` in your terminal prompt.

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Verify Dataset

Confirm the dataset is in place:

```bash
ls data/dataset.csv
```

---

## Running Locally

### Start the CLI

From the project root directory:

```bash
python src/main.py
```

The application will display:

```
============================================================
  KPI ANALYTICS APPLICATION
  Version 1.0.0
============================================================

============================================================
  MAIN MENU
------------------------------------------------------------
  1. List Available KPI Names
  2. Query KPI Value
  3. Exit
============================================================

  Enter Choice [1/2/3]:
```

---

## Using the CLI

### Option 1 — List Available KPI Names

Enter `1` at the menu. You will be offered autocomplete first:

```
[Autocomplete] Type part of a KPI name to see suggestions
(or press Enter to skip): radio

------------------------------------------------------------
  Suggestions for 'radio' (2 match(es)):
------------------------------------------------------------
   1. No of cells with Radio availability < 99.7%
   2. Radio Network Availability - Customer Perceived
------------------------------------------------------------
```

Press Enter without typing to see the full list of all 157 KPIs.

### Option 2 — Query KPI Value

Enter `2` at the menu. The application will prompt:

```
Enter KPI Name: No of cells with Radio availability < 99.7%
Enter Technology (e.g. 2G, 4G): 2G
Enter Circle (e.g. APR, DEL, MUM): APR
```

Output:

```
============================================================
  QUERY RESULT
------------------------------------------------------------
  KPI Name   : No of cells with Radio availability < 99.7%
  Technology : 2G
  Circle     : APR
  Unit       : %
------------------------------------------------------------
  Date            Granularity       Value
  --------------- ------------ ---------------
  01-06-2026      24 Hrs               1648
  02-06-2026      24 Hrs               1702
  ...
============================================================
```

### Case-Insensitive Search Examples

All of these return the same result:

```
Enter Circle: APR
Enter Circle: apr
Enter Circle: Apr

Enter Technology: 2G
Enter Technology: 2g

Enter KPI Name: voice dcr
Enter KPI Name: Voice DCR
Enter KPI Name: VOICE DCR
```

### Option 3 — Exit

Enter `3` to quit the application cleanly.

---

## Flask REST API

### Start the API

```bash
python app.py
```

API will be available at `http://localhost:5000`

### Endpoints

#### Health Check
```
GET /health
```
```json
{"status": "ok", "dataset_loaded": true, "rows": 4199}
```

#### List All KPI Names
```
GET /kpis
```
```json
{"count": 157, "kpi_names": ["% Cells having DCR > 5%", ...]}
```

#### Search KPI Names (autocomplete)
```
GET /kpis?search=radio
```
```json
{"count": 2, "kpi_names": ["No of cells with Radio availability < 99.7%", ...]}
```

#### Query KPI Value
```
GET /kpi?name=Voice DCR&tech=2G&circle=APR
```
```json
{
  "status": "ok",
  "kpi_name": "Voice DCR",
  "technology": "2G",
  "circle": "APR",
  "unit": "%",
  "result_count": 20,
  "results": [
    {"date": "01-06-2026", "granularity": "24 Hrs", "value": "0.15"},
    ...
  ]
}
```

#### List Technologies
```
GET /technologies
```

#### List Circles
```
GET /circles
```

---

## Docker

### Build the Image

```bash
docker build -t kpi-analytics .
```

### Run the CLI (interactive)

```bash
docker run -it kpi-analytics
```

### Run the Flask API

```bash
docker run -p 5000:5000 kpi-analytics python app.py
```

### Using Docker Compose

```bash
# Start the Flask API
docker-compose up api

# Run the CLI interactively
docker-compose run --rm cli

# Stop all services
docker-compose down
```

---

## AWS EC2 Deployment

### Step 1 — Launch EC2 Instance

1. Log in to AWS Console → EC2 → Launch Instance
2. Choose **Amazon Linux 2023** or **Ubuntu 22.04 LTS**
3. Instance type: `t2.micro` (free tier eligible)
4. Key pair: Create new → Download `.pem` file → save securely
5. Security Group: Allow inbound rules:
   - SSH (port 22) — Your IP
   - Custom TCP (port 5000) — Your IP (for Flask API)
6. Launch the instance
7. Note the **Public IPv4 address**

---

### Step 2 — Configure SSH Key Permissions

**Linux / macOS:**
```bash
chmod 400 ~/Downloads/mykey.pem
```

**Windows (PowerShell):**
```powershell
icacls mykey.pem /inheritance:r /grant:r "$($env:USERNAME):(R)"
```

---

### Step 3 — SSH into EC2

**Using PEM key (Linux/macOS/Git Bash):**
```bash
ssh -i ~/Downloads/mykey.pem ec2-user@<YOUR-EC2-PUBLIC-IP>
```

**Ubuntu AMI (username is ubuntu):**
```bash
ssh -i ~/Downloads/mykey.pem ubuntu@<YOUR-EC2-PUBLIC-IP>
```

**Using PuTTY (Windows):**
1. Convert `.pem` to `.ppk` using PuTTYgen
2. Open PuTTY → Hostname: `ec2-user@<PUBLIC-IP>`
3. Connection → SSH → Auth → Browse to `.ppk` file
4. Click Open

---

### Step 4 — Transfer Project Files to EC2

**Using SCP (Linux/macOS):**

Transfer the entire project folder:
```bash
scp -i ~/Downloads/mykey.pem -r ./kpi_analytics ec2-user@<PUBLIC-IP>:~/
```

Transfer only the dataset (if source code was cloned on EC2):
```bash
scp -i ~/Downloads/mykey.pem ./data/dataset.csv ec2-user@<PUBLIC-IP>:~/kpi_analytics/data/
```

**Using WinSCP (Windows):**
1. Open WinSCP → New Site
2. File protocol: SCP
3. Host: `<PUBLIC-IP>` | Username: `ec2-user`
4. Advanced → SSH → Authentication → Private key file → select `.ppk`
5. Connect → drag and drop `kpi_analytics/` folder

---

### Step 5 — Set Up Python Environment on EC2

```bash
# Update package manager
sudo yum update -y               # Amazon Linux
# sudo apt-get update -y         # Ubuntu

# Install Python 3 (if not already present)
sudo yum install python3 python3-pip -y    # Amazon Linux
# sudo apt-get install python3 python3-pip python3-venv -y  # Ubuntu

# Navigate to project directory
cd ~/kpi_analytics

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

### Step 6 — Run the Application on EC2

**Run CLI:**
```bash
cd ~/kpi_analytics
source venv/bin/activate
python src/main.py
```

**Run Flask API (accessible from browser):**
```bash
python app.py
```

Then visit: `http://<YOUR-EC2-PUBLIC-IP>:5000/health`

---

### Common Linux Commands on EC2

```bash
# Check Python version
python3 --version

# List project files
ls -la ~/kpi_analytics/

# View application log
cat logs/app.log
tail -f logs/app.log          # Live log streaming

# Check if Flask API is running
ps aux | grep python

# Kill a running process
kill <PID>

# Check disk space
df -h

# Check available memory
free -m

# Run in background (keeps running after SSH disconnects)
nohup python app.py > logs/api.log 2>&1 &
```

---

## Troubleshooting

### "Dataset not found" error

Make sure `dataset.csv` exists in the `data/` directory:
```bash
ls -la data/
```

If missing, copy it:
```bash
cp /path/to/your/dataset.csv data/dataset.csv
```

### "ModuleNotFoundError: No module named 'pandas'"

Virtual environment is not activated:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "Permission denied" on SSH key

```bash
chmod 400 mykey.pem
```

### Flask API not accessible from browser

Ensure port 5000 is open in EC2 Security Group:
- AWS Console → EC2 → Security Groups → Inbound Rules
- Add rule: Custom TCP | Port 5000 | Source: 0.0.0.0/0 (or your IP)

### Application crashes on specific input

This should not happen — all inputs are wrapped in try/except blocks. If it does, check `logs/app.log` for the full error trace:
```bash
tail -50 logs/app.log
```

---

## Screenshots

Place screenshots in the `screenshots/` directory for submission.

Suggested screenshots:
1. Application startup and menu
2. Listing all KPI names
3. Autocomplete suggestions in action
4. Successful KPI query result
5. Error message for invalid KPI
6. EC2 terminal running the application
7. Flask API response in browser

---

## Author

Internship Assignment — KPI Analytics Application
Technology: Python 3.12 | pandas | Flask | AWS EC2
