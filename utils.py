import os
import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

# ----- THEME COLORS (RGB for drawing) -----
COLOR_RIPE         = (255, 51,  102)   # Strawberry Red
COLOR_TRANSITIONING = (255, 170,  0)   # Amber Orange
COLOR_UNDERRIPE    = (46,  229, 157)   # Emerald Green
COLOR_BG           = (11,  15,  25)    # Near-black slate
COLOR_CONVEYOR     = (35,  43,  59)    # Conveyor dark slate
COLOR_RAILING      = (80,  95,  115)   # Metal railing

# ----- HEX CODES FOR CSS -----
HEX_RIPE          = "#FF3366"
HEX_TRANSITIONING = "#FFAA00"
HEX_UNDERRIPE     = "#2EE59D"
HEX_BG            = "#0B0F19"
HEX_CARD          = "rgba(20, 27, 45, 0.85)"
HEX_CARD_BORDER   = "rgba(255, 255, 255, 0.07)"


# ============================================================
#  CSS INJECTION
# ============================================================
def inject_custom_css():
    """Inject premium dark glassmorphism styles."""
    import streamlit as st

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

        /* ── GLOBAL ── */
        html, body, [class*="css"], .stApp {{
            font-family: 'Outfit', sans-serif;
            background-color: {HEX_BG};
            color: #E2E8F0;
        }}
        .main .block-container {{
            padding-top: 1.2rem;
            padding-bottom: 2rem;
            max-width: 1350px;
        }}

        /* ── HIDE STREAMLIT CHROME ── */
        #MainMenu, footer, header {{ visibility: hidden; }}
        /* Hide the deploy button bar */
        .stDeployButton {{ display: none !important; }}

        /* ── GLASS CARD ── */
        .glass-card {{
            background: {HEX_CARD};
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid {HEX_CARD_BORDER};
            border-radius: 18px;
            padding: 20px 22px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.35);
            margin-bottom: 16px;
            transition: border-color 0.25s ease, box-shadow 0.25s ease;
        }}
        .glass-card:hover {{
            border-color: rgba(255,255,255,0.13);
            box-shadow: 0 12px 40px rgba(0,0,0,0.5);
        }}

        /* ── APP HEADER BAR ── */
        .app-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 12px 20px;
            background: rgba(15, 23, 42, 0.85);
            border-bottom: 1px solid rgba(255,255,255,0.07);
            border-radius: 16px;
            margin-bottom: 18px;
            backdrop-filter: blur(12px);
        }}
        .app-header-title {{
            font-size: 1.45rem;
            font-weight: 700;
            background: linear-gradient(90deg, #FF3366 0%, #FFAA00 50%, #2EE59D 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            letter-spacing: -0.02em;
        }}
        .app-header-badge {{
            font-size: 0.72rem;
            font-weight: 600;
            background: rgba(99,102,241,0.18);
            border: 1px solid rgba(99,102,241,0.4);
            color: #A5B4FC;
            padding: 3px 10px;
            border-radius: 20px;
            margin-left: 10px;
            vertical-align: middle;
        }}
        .app-header-sub {{
            font-size: 0.82rem;
            color: #64748B;
            margin-top: 2px;
        }}

        /* ── VIDEO CONTAINER (16:9) ── */
        .video-wrapper {{
            width: 100%;
            aspect-ratio: 16 / 9;
            background: #060A14;
            border: 1.5px solid rgba(255,255,255,0.08);
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 4px 24px rgba(0,0,0,0.7), inset 0 1px 0 rgba(255,255,255,0.04);
            margin-bottom: 12px;
        }}
        .video-wrapper img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }}

        /* ── PLAYBACK BAR ── */
        .playback-bar {{
            display: flex;
            align-items: center;
            gap: 8px;
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid rgba(255,255,255,0.06);
            border-radius: 12px;
            padding: 8px 14px;
            margin-bottom: 14px;
        }}
        .playback-info {{
            display: flex;
            justify-content: space-between;
            font-size: 0.78rem;
            color: #64748B;
            margin-bottom: 14px;
            padding: 0 4px;
        }}
        .playback-info strong {{ color: #94A3B8; }}
        .playback-info .highlight {{ color: #60A5FA; font-weight: 600; }}

        /* ── METRIC CARDS ── */
        .metric-row {{
            display: flex;
            gap: 12px;
            margin-bottom: 16px;
        }}
        .metric-card {{
            flex: 1;
            background: rgba(11, 15, 25, 0.7);
            border: 1px solid rgba(255,255,255,0.06);
            border-radius: 14px;
            padding: 14px 12px;
            text-align: center;
            transition: border-color 0.2s, transform 0.2s;
        }}
        .metric-card:hover {{
            border-color: rgba(255,255,255,0.13);
            transform: translateY(-1px);
        }}
        .mc-label {{
            font-size: 0.7rem;
            font-weight: 700;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 6px;
        }}
        .mc-value {{
            font-size: 2.1rem;
            font-weight: 700;
            line-height: 1;
            margin-bottom: 4px;
        }}
        .mc-sub {{
            font-size: 0.7rem;
            color: #475569;
        }}
        .mc-ripe   {{ border-bottom: 3px solid {HEX_RIPE};          }}
        .mc-trans  {{ border-bottom: 3px solid {HEX_TRANSITIONING};  }}
        .mc-under  {{ border-bottom: 3px solid {HEX_UNDERRIPE};      }}
        .v-ripe    {{ color: {HEX_RIPE};   text-shadow: 0 0 12px rgba(255,51,102,0.35);  }}
        .v-trans   {{ color: {HEX_TRANSITIONING}; text-shadow: 0 0 12px rgba(255,170,0,0.35); }}
        .v-under   {{ color: {HEX_UNDERRIPE}; text-shadow: 0 0 12px rgba(46,229,157,0.35); }}

        /* ── STATUS ALERT ── */
        .status-alert {{
            background: rgba(16,185,129,0.09);
            border: 1px solid rgba(16,185,129,0.2);
            padding: 11px 14px;
            border-radius: 11px;
            color: #34D399;
            font-size: 0.85rem;
            margin-bottom: 14px;
            display: flex;
            align-items: flex-start;
            gap: 10px;
            line-height: 1.5;
        }}

        /* ── READINESS BAR ── */
        .readiness-wrap {{
            background: rgba(11,15,25,0.6);
            border: 1px solid rgba(255,255,255,0.06);
            border-radius: 12px;
            padding: 14px 16px;
            margin-bottom: 14px;
            text-align: center;
        }}
        .readiness-label {{
            font-size: 0.7rem;
            font-weight: 700;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 4px;
        }}
        .readiness-val {{
            font-size: 2rem;
            font-weight: 700;
            color: #34D399;
            line-height: 1.1;
        }}
        .readiness-bar-bg {{
            width: 100%;
            height: 5px;
            background: rgba(255,255,255,0.08);
            border-radius: 3px;
            margin-top: 10px;
            overflow: hidden;
        }}
        .readiness-bar-fill {{
            height: 100%;
            background: linear-gradient(90deg, #10B981, #34D399);
            border-radius: 3px;
            transition: width 0.4s ease;
        }}

        /* ── LANDING PAGE ── */
        .hero-banner {{
            background: linear-gradient(135deg, #1A1040 0%, #0B0F19 60%, #0D1B2A 100%);
            border: 1px solid rgba(255,255,255,0.06);
            border-radius: 22px;
            padding: 48px 40px;
            text-align: center;
            margin-bottom: 32px;
            position: relative;
            overflow: hidden;
            box-shadow: 0 24px 48px rgba(0,0,0,0.5);
        }}
        .hero-title {{
            font-size: 3.5rem;
            font-weight: 700;
            background: linear-gradient(90deg, #FF3366, #FFAA00, #2EE59D);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            letter-spacing: -0.03em;
            margin-bottom: 12px;
        }}
        .hero-sub {{
            font-size: 1.1rem;
            color: #64748B;
            max-width: 620px;
            margin: 0 auto;
            line-height: 1.6;
        }}

        /* ── BUTTONS ── */
        .stButton > button {{
            background: linear-gradient(135deg, #4338CA 0%, #2563EB 100%);
            color: #fff;
            border: none;
            border-radius: 10px;
            font-weight: 600;
            font-size: 0.88rem;
            padding: 9px 18px;
            transition: all 0.25s cubic-bezier(0.4,0,0.2,1);
            box-shadow: 0 3px 12px rgba(59,130,246,0.25);
            width: 100%;
        }}
        .stButton > button:hover {{
            background: linear-gradient(135deg, #5046E5 0%, #3B82F6 100%);
            box-shadow: 0 5px 18px rgba(59,130,246,0.4);
            transform: translateY(-1px);
        }}
        .stButton > button:active {{ transform: translateY(0); }}

        /* Back button subtle */
        [data-testid="stButton-back_btn"] > button {{
            background: rgba(255,255,255,0.05) !important;
            border: 1px solid rgba(255,255,255,0.1) !important;
            color: #94A3B8 !important;
            box-shadow: none !important;
        }}

        /* ── SLIDERS ── */
        .stSlider {{ padding-bottom: 10px; }}

        /* ── FILE UPLOADER ── */
        section[data-testid="stFileUploader"] {{
            border: 2px dashed rgba(255,255,255,0.1);
            border-radius: 14px;
            padding: 16px;
            background: rgba(20,27,45,0.5);
            transition: border-color 0.25s;
        }}
        section[data-testid="stFileUploader"]:hover {{
            border-color: #3B82F6;
        }}

        /* ── TABS ── */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 4px;
            background: rgba(11,15,25,0.6);
            padding: 5px 6px;
            border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.06);
        }}
        .stTabs [data-baseweb="tab"] {{
            background: transparent;
            border-radius: 8px;
            color: #64748B;
            font-weight: 600;
            font-size: 0.85rem;
            padding: 7px 16px;
            border: none;
            transition: all 0.2s;
        }}
        .stTabs [aria-selected="true"] {{
            background: rgba(79,70,229,0.25) !important;
            color: #A5B4FC !important;
            border: 1px solid rgba(99,102,241,0.35) !important;
        }}
        .stTabs [data-baseweb="tab-panel"] {{
            padding-top: 16px;
        }}

        /* ── SECTION HEADING ── */
        .section-heading {{
            font-size: 0.75rem;
            font-weight: 700;
            color: #475569;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            margin-bottom: 10px;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
#  SIMULATION DATA — 16:9 canvas is 960 × 540
# ============================================================
CANVAS_W, CANVAS_H = 960, 540

# Belt occupies the middle vertical band: y 120 → 420
BELT_TOP, BELT_BOT = 120, 420

SIMULATED_BERRIES = [
    {"id": 1,  "class": "ripe",          "x_start": -70, "y": 200, "speed": 8.2,  "start_frame": 0,   "radius": 40, "confidence": 0.94},
    {"id": 2,  "class": "underripe",     "x_start": -70, "y": 320, "speed": 6.8,  "start_frame": 14,  "radius": 34, "confidence": 0.89},
    {"id": 3,  "class": "transitioning", "x_start": -70, "y": 260, "speed": 7.6,  "start_frame": 30,  "radius": 38, "confidence": 0.83},
    {"id": 4,  "class": "ripe",          "x_start": -70, "y": 370, "speed": 8.8,  "start_frame": 48,  "radius": 42, "confidence": 0.96},
    {"id": 5,  "class": "underripe",     "x_start": -70, "y": 165, "speed": 7.2,  "start_frame": 62,  "radius": 33, "confidence": 0.64},
    {"id": 6,  "class": "transitioning", "x_start": -70, "y": 290, "speed": 7.9,  "start_frame": 78,  "radius": 37, "confidence": 0.87},
    {"id": 7,  "class": "ripe",          "x_start": -70, "y": 225, "speed": 7.5,  "start_frame": 92,  "radius": 39, "confidence": 0.91},
    {"id": 8,  "class": "underripe",     "x_start": -70, "y": 390, "speed": 8.4,  "start_frame": 108, "radius": 35, "confidence": 0.72},
    {"id": 9,  "class": "ripe",          "x_start": -70, "y": 180, "speed": 7.8,  "start_frame": 122, "radius": 38, "confidence": 0.95},
    {"id": 10, "class": "transitioning", "x_start": -70, "y": 345, "speed": 7.1,  "start_frame": 136, "radius": 36, "confidence": 0.81},
    {"id": 11, "class": "underripe",     "x_start": -70, "y": 245, "speed": 8.0,  "start_frame": 150, "radius": 33, "confidence": 0.69},
    {"id": 12, "class": "ripe",          "x_start": -70, "y": 310, "speed": 8.5,  "start_frame": 162, "radius": 41, "confidence": 0.92},
]


def generate_simulation_data(num_frames: int = 180) -> "pd.DataFrame":
    """Return a DataFrame of per-frame detections matching SIMULATED_BERRIES."""
    detections = []
    for f in range(num_frames):
        for berry in SIMULATED_BERRIES:
            if f >= berry["start_frame"]:
                age = f - berry["start_frame"]
                x = berry["x_start"] + berry["speed"] * age
                r = berry["radius"]
                if -r <= x <= CANVAS_W + r:
                    detections.append({
                        "frame":    f,
                        "track_id": berry["id"],
                        "class":    berry["class"],
                        "confidence": berry["confidence"],
                        "xmin": int(x - r),
                        "ymin": int(berry["y"] - r),
                        "xmax": int(x + r),
                        "ymax": int(berry["y"] + r),
                    })
    return pd.DataFrame(detections)


def get_simulated_frame(
    frame_idx: int,
    detections_df: "pd.DataFrame",
    confidence_threshold: float = 0.5,
    active_classes=None,
):
    """
    Render a 16:9 (960×540) PIL frame of the conveyor simulation.
    Returns (PIL.Image, int active_bbox_count).
    """
    if active_classes is None:
        active_classes = ["ripe", "transitioning", "underripe"]

    W, H = CANVAS_W, CANVAS_H

    img  = Image.new("RGB", (W, H), COLOR_BG)
    draw = ImageDraw.Draw(img)

    # ── Background gradient bands ──
    # Top dark zone
    draw.rectangle([0, 0, W, BELT_TOP - 4], fill=(14, 18, 30))
    # Belt surface
    draw.rectangle([0, BELT_TOP, W, BELT_BOT], fill=COLOR_CONVEYOR)
    # Bottom dark zone
    draw.rectangle([0, BELT_BOT + 4, W, H], fill=(14, 18, 30))

    # ── Moving track slats (shift rightward) ──
    slat_spacing = 60
    shift = int(frame_idx * 5) % slat_spacing
    for sx in range(-slat_spacing + shift, W + slat_spacing, slat_spacing):
        draw.line([sx, BELT_TOP, sx, BELT_BOT], fill=(50, 62, 84), width=4)

    # ── Metal railings ──
    draw.rectangle([0, BELT_TOP - 6, W, BELT_TOP], fill=COLOR_RAILING)
    draw.rectangle([0, BELT_BOT, W, BELT_BOT + 6], fill=COLOR_RAILING)

    # ── Neon scanner / COUNT ZONE line ──
    sx = W // 2
    for sy in range(BELT_TOP, BELT_BOT, 10):
        draw.line([sx, sy, sx, sy + 5], fill=(56, 130, 246), width=2)

    # Shaded overlay behind label
    draw.rectangle([sx - 60, BELT_TOP - 30, sx + 60, BELT_TOP - 6], fill=(14, 18, 30))
    draw.text((sx - 44, BELT_TOP - 26), "COUNT ZONE", fill=(56, 130, 246))

    # ── Fruit spheres ──
    for berry in SIMULATED_BERRIES:
        if frame_idx >= berry["start_frame"]:
            age = frame_idx - berry["start_frame"]
            x   = berry["x_start"] + berry["speed"] * age
            r   = berry["radius"]
            y   = berry["y"]
            if -r <= x <= W + r:
                if berry["class"] == "ripe":
                    base, spec = COLOR_RIPE, (255, 130, 160)
                elif berry["class"] == "transitioning":
                    base, spec = COLOR_TRANSITIONING, (255, 215, 110)
                else:
                    base, spec = COLOR_UNDERRIPE, (155, 255, 210)

                # Shadow
                draw.ellipse([x - r + 4, y - r + 6, x + r + 4, y + r + 6],
                             fill=(10, 12, 20))
                # Body
                draw.ellipse([x - r, y - r, x + r, y + r], fill=base)
                # Highlight
                draw.ellipse([x - r * 0.45, y - r * 0.45,
                               x - r * 0.1,  y - r * 0.1], fill=spec)
                # Specular
                draw.ellipse([x - r * 0.28, y - r * 0.28,
                               x - r * 0.15, y - r * 0.15], fill=(255, 255, 255))

    # ── Bounding boxes ──
    frame_dets   = detections_df[detections_df["frame"] == frame_idx]
    active_count = 0

    for _, row in frame_dets.iterrows():
        label = row["class"]
        conf  = row["confidence"]
        if conf >= confidence_threshold and label in active_classes:
            active_count += 1
            x0, y0, x1, y1 = int(row["xmin"]), int(row["ymin"]), int(row["xmax"]), int(row["ymax"])

            if label == "ripe":
                bc = COLOR_RIPE
            elif label == "transitioning":
                bc = COLOR_TRANSITIONING
            else:
                bc = COLOR_UNDERRIPE

            # Main box
            draw.rectangle([x0, y0, x1, y1], outline=bc, width=3)

            # Corner brackets
            bl = 14
            for pts in [
                ([x0, y0, x0 + bl, y0], [x0, y0, x0, y0 + bl]),
                ([x1, y0, x1 - bl, y0], [x1, y0, x1, y0 + bl]),
                ([x0, y1, x0 + bl, y1], [x0, y1, x0, y1 - bl]),
                ([x1, y1, x1 - bl, y1], [x1, y1, x1, y1 - bl]),
            ]:
                draw.line(pts[0], fill=(255, 255, 255), width=2)
                draw.line(pts[1], fill=(255, 255, 255), width=2)

            # Label pill
            txt = f"{label.upper()}  {conf:.2f}"
            tw  = len(txt) * 7
            th  = 14
            bx1 = x0
            by1 = max(0, y0 - th - 5)
            bx2 = x0 + tw + 8
            by2 = y0
            draw.rectangle([bx1, by1, bx2, by2], fill=bc)
            draw.text((bx1 + 4, by1 + 2), txt, fill=(255, 255, 255))

    return img, active_count


# ============================================================
#  ROBUST CSV PARSER
# ============================================================
def parse_uploaded_csv(file_content_or_path):
    try:
        df = pd.read_csv(file_content_or_path)
    except Exception as e:
        raise ValueError(f"Could not read CSV: {e}")

    cols = df.columns.tolist()
    mapped = {}

    synonyms = {
        "frame":      ["frame", "frame_id", "image_id", "index", "id", "time", "timestamp"],
        "class":      ["class", "label", "category", "type", "name", "fruit_type", "ripeness"],
        "confidence": ["confidence", "score", "conf", "probability", "prob"],
        "xmin":       ["xmin", "x_min", "left", "x1", "box_x1"],
        "ymin":       ["ymin", "y_min", "top",  "y1", "box_y1"],
        "xmax":       ["xmax", "x_max", "right","x2", "box_x2"],
        "ymax":       ["ymax", "y_max", "bottom","y2","box_y2"],
    }

    for target, syns in synonyms.items():
        for syn in syns:
            for col in cols:
                if syn in col.lower().strip():
                    mapped[target] = col
                    break
            if target in mapped:
                break

    required = ["frame", "class", "confidence"]
    if not all(r in mapped for r in required):
        if len(cols) >= 3:
            mapped["frame"], mapped["class"], mapped["confidence"] = cols[0], cols[1], cols[2]
            for i, t in enumerate(["xmin", "ymin", "xmax", "ymax"]):
                if len(cols) > 3 + i:
                    mapped[t] = cols[3 + i]
        else:
            raise ValueError("Cannot find frame, class, confidence columns in CSV.")

    clean = pd.DataFrame()
    clean["frame"]      = pd.to_numeric(df[mapped["frame"]], errors="coerce").fillna(0).astype(int)
    clean["class"]      = df[mapped["class"]].astype(str).str.lower().str.strip()
    clean["confidence"] = pd.to_numeric(df[mapped["confidence"]], errors="coerce").fillna(0.0)

    has_boxes = all(t in mapped for t in ["xmin", "ymin", "xmax", "ymax"])
    if has_boxes:
        for t in ["xmin", "ymin", "xmax", "ymax"]:
            clean[t] = pd.to_numeric(df[mapped[t]], errors="coerce").fillna(0.0)
    else:
        clean["xmin"] = 260.0
        clean["ymin"] = 180.0
        clean["xmax"] = 700.0
        clean["ymax"] = 360.0

    return clean, has_boxes


# ============================================================
#  VIDEO LOADER (for custom uploads)
# ============================================================
def load_video_frames(path: str, max_frames: int = 300):
    frames = []
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return None
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    limit = min(total, max_frames)
    for _ in range(limit):
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    cap.release()
    return frames if frames else None
