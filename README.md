# 🏎️ F1 NEXUS – Formula 1 Analytics Dashboard

F1 NEXUS is a Python-based Formula 1 analytics application built with Streamlit. It allows users to explore historical race data, analyze driver and constructor standings, compare drivers, investigate pit stops, and simulate race strategies.

## 🚀 Features

- **Race Explorer:** Explore Formula 1 race information.
- **Championship Dashboard:** View driver and constructor standings.
- **Pit Stop Analyzer:** Analyze pit stop data.
- **Driver Comparison:** Compare Formula 1 drivers.
- **Strategy Simulator:** Simulate tyre strategies and estimate race times.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- Plotly
- REST APIs
- Jolpica F1 API

## 📁 Project Structure

```text
F1-NEXUS/
├── app.py
├── data/
├── pages/
│   ├── 1_Race_Explorer.py
│   ├── 2_Championship.py
│   ├── 3_Pit_Stop_Analyzer.py
│   ├── 4_Driver_Comparison.py
│   └── 5_Strategy_Simulator.py
├── utils/
├── requirements.txt
└── .gitignore
```

## 💻 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Prithviraj24s/F1-NEXUS.git
```

### 2. Open the project folder

```bash
cd F1-NEXUS
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment (Windows PowerShell)

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

Open your browser at:

http://localhost:8501

## 📸 Screenshots
## 📸 Screenshots

### Home Dashboard

![F1 NEXUS Home Dashboard](screenshots/home_dashboard.png)

## 📊 Data Source

Historical Formula 1 data is retrieved using the Jolpica F1 API.

## 🎯 Project Objective

To develop a motorsport analytics application that combines Python programming, data processing, API integration, and interactive visualization.

## 👨‍💻 Developer

Prithviraj Sitalgeri

GitHub: https://github.com/Prithviraj24s

---

*F1 NEXUS – Motorsport Data Meets Technology.*
