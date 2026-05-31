# 🍓 Fruitist — AI Ripeness Analytics Dashboard

An elegant, high-fidelity real-time computer vision analytics dashboard built with **Streamlit** to track, analyze, and visualize berry ripeness (Ripe, Transitioning, Underripe) on conveyor-belt sorting lines. Designed with premium dark glassmorphism aesthetics, fluid micro-animations, and a highly responsive YouTube-style single-screen layout.

---

## ✨ Key Features

- 🛸 **Glassmorphism UI/UX**: Stunning dark-slate UI custom-styled with the **Outfit** Google Font, glowing card borders, hidden Streamlit brand elements, and beautiful micro-animations.
- 🎯 **16:9 Video Canvas**: Standardized widescreen container displaying real-time bounding box overlays (with translucent colors and class names) drawn frame-by-frame dynamically.
- ⚙️ **Inline Control System**: Sidebar controls positioned in a sleek 30% desktop column featuring real-time sliders for **Confidence Threshold** and **NMS (IoU) Threshold**, class filters, and real-time AI-powered Harvest Insights.
- 📊 **Real-Time Analytics**: Dynamic metric cards for each berry state and interactive bottom-panel **Plotly charts** displaying cumulative counts and distribution breakdowns updating frame-by-frame.
- ⚡ **Interactive Playback Controls**: Real-time Play, Pause, Frame-by-Frame Scrubbing, and Playback Speed sliders to fine-tune conveyor belt sorting tracking.
- 📦 **Seamless Demo Experience**: Built-in high-fidelity demo simulation mode generating virtual rolling berries and randomized detections instantly if custom files are not provided.

---

## 🛠️ Architecture & Tech Stack

- **Frontend / App State**: [Streamlit](https://streamlit.io/) (utilizing advanced Session State variables for robust frame-by-frame loop execution).
- **Computer Vision Utilities**: [OpenCV](https://opencv.org/) and [Pillow (PIL)](https://pillow.readthedocs.io/) for high-performance frame decoding and bounding box overlay canvas rendering.
- **Data Engineering**: [Pandas](https://pandas.pydata.org/) and [NumPy](https://numpy.org/) for highly optimized vectorized data cleaning and frame coordinate mapping.
- **Interactive Visualizations**: [Plotly Go (Graph Objects)](https://plotly.com/) for fluid, low-latency trendlines and donut chart rendering.

---

## 🚀 Setup & Installation

### 1. Clone & Set Up Directory

```bash
git clone <your-repository-url>
cd Fruitist
```

### 2. Create Virtual Environment

```bash
# Create environment
python -m venv .venv

# Activate environment (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Activate environment (Mac/Linux)
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Application

```bash
streamlit run app.py
```

---

## 📂 Project Directory Structure

```
Fruitist/
├── app.py           # Main dashboard UI, session state looping, & layouts
├── utils.py         # Glassmorphism CSS injection, CV rendering, & demo simulation
├── requirements.txt # Python package requirements
├── .gitignore       # Git exclusion rules for python environments/caches
└── README.md        # Professional documentation and setup guide
```

---

## 🎨 Color Coding

To ensure quick industrial readability, Fruitist categorizes and visualizes berries according to the following color palette:

- 🔴 **Ripe**: Strawberry Red / Ruby (`#FF3366`)
- 🟡 **Transitioning**: Warm Apricot / Amber Orange (`#FFAA00`)
- 🟢 **Underripe**: Bright Lime / Emerald Green (`#2EE59D`)
