# Grid Congestion Explorer

⚡ A prototype decision-support tool that simulates a small-scale electric grid, detects congestion, and visualizes it on an interactive map.

## ✨ Features
- Simulates a toy power grid (10–20 nodes + transmission lines).
- Detects congestion when flows exceed line capacities.
- Map-based visualization with nodes/lines color-coded by status.
- Scenario selection (normal, demand spike, renewable drop).
- Optional AI layer to generate natural language explanations.

## 📦 Tech Stack
- Python 3.10+
- Streamlit
- Folium / PyDeck
- NetworkX
- Numpy / Pandas

## 🚀 Getting Started
```bash
git clone https://github.com/<your-username>/grid-maps-prototype.git
cd grid-maps-prototype
pip install -r requirements.txt
streamlit run app/app.py
