"""
Fruitist – AI Ripeness Analytics Dashboard
Main Streamlit application entry-point.
"""
import os
import time
import tempfile

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from PIL import Image, ImageDraw

import utils

# Hex colour to rgba() helper for Plotly fill areas
_FILL_COLORS = {
    utils.HEX_RIPE:          "rgba(255,51,102,0.06)",
    utils.HEX_TRANSITIONING: "rgba(255,170,0,0.06)",
    utils.HEX_UNDERRIPE:     "rgba(46,229,157,0.06)",
}

# ── Page config (no sidebar – controls live in inline columns) ──────────────
st.set_page_config(
    page_title="Fruitist · Ripeness Analytics",
    page_icon="🍓",
    layout="wide",
    initial_sidebar_state="collapsed",   # FIX: was 'expanded', wastes space
)

utils.inject_custom_css()

# ── Session-state defaults ────────────────────────────────────────────────────
_defaults = {
    "page":          "landing",
    "use_demo":      True,
    "csv_data":      None,
    "video_frames":  None,
    "has_boxes":     False,
    "is_playing":    False,
    "frame_idx":     0,
    "total_frames":  180,
    "play_speed":    0.05,   # seconds between frames  →  20 FPS
}
for k, v in _defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE 1 – LANDING / UPLOAD
# ═══════════════════════════════════════════════════════════════════════════════
if st.session_state.page == "landing":

    # ── Hero banner ──────────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="hero-banner">
            <div class="hero-title">FRUITIST</div>
            <div class="hero-sub">
                State-of-the-art computer vision ripeness tracking dashboard
                for berry harvesting &amp; conveyor quality sorting.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left_col, right_col = st.columns(2, gap="large")

    # ── Left: Demo card ───────────────────────────────────────────────────────
    with left_col:
        st.markdown(
            """
            <div class="glass-card">
                <h3 style="color:#818CF8;margin-top:0;font-size:1rem;">⚡ QUICK-START DEMO</h3>
                <p style="color:#64748B;font-size:0.9rem;line-height:1.65;margin-bottom:14px;">
                    No files needed. Toggle <strong style="color:#E2E8F0;">Demo Mode</strong> to launch
                    a fully-simulated 16 : 9 conveyor belt with 12 uniquely classified berries,
                    real bounding boxes, and variable model confidence scores.
                </p>
                <div style="background:rgba(11,15,25,0.5);padding:12px 14px;border-radius:10px;
                            border:1px solid rgba(255,255,255,0.05);font-size:0.82rem;color:#64748B;">
                    <strong style="color:#94A3B8;">Simulation:</strong>
                    180 frames · 12 berries · 3 ripeness classes · variable confidence
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        demo_toggle = st.checkbox("💡  Use Demo Video & Detections", value=True)

    # ── Right: Upload card ────────────────────────────────────────────────────
    with right_col:
        st.markdown(
            """
            <div class="glass-card">
                <h3 style="color:#3B82F6;margin-top:0;font-size:1rem;">📤 UPLOAD SESSION FILES</h3>
                <p style="color:#64748B;font-size:0.9rem;line-height:1.65;">
                    Bring your own video and ML detection log (CSV) to visualise
                    and filter your model's predictions frame-by-frame.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        upload_disabled = demo_toggle
        uploaded_video = st.file_uploader(
            "1.  Video file (.mp4 / .avi / .mov)",
            type=["mp4", "avi", "mov"],
            disabled=upload_disabled,
            help="H.264 recommended.",
        )
        uploaded_csv = st.file_uploader(
            "2.  Detections CSV",
            type=["csv"],
            disabled=upload_disabled,
            help="Needs frame, class, confidence columns (box coords optional).",
        )

    # ── CTA button ────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        if st.button("🚀  BEGIN HARVEST ANALYSIS", width='stretch'):
            if demo_toggle:
                st.session_state.csv_data     = utils.generate_simulation_data(180)
                st.session_state.video_frames = None
                st.session_state.use_demo     = True
                st.session_state.has_boxes    = True
                st.session_state.total_frames = 180
                st.session_state.frame_idx    = 0
                st.session_state.is_playing   = False
                st.session_state.page         = "dashboard"
                st.rerun()
            else:
                if not uploaded_video or not uploaded_csv:
                    st.error("❌  Upload both a video and a CSV file, or enable Demo Mode.")
                else:
                    try:
                        df, has_boxes = utils.parse_uploaded_csv(uploaded_csv)
                        with st.spinner("Decoding video frames…"):
                            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tf:
                                tf.write(uploaded_video.read())
                                tmp_path = tf.name
                            frames = utils.load_video_frames(tmp_path)
                            try:
                                os.unlink(tmp_path)
                            except Exception:
                                pass
                        if not frames:
                            st.error("❌  Could not decode video. Try H.264 MP4.")
                        else:
                            st.session_state.csv_data     = df
                            st.session_state.video_frames = frames
                            st.session_state.use_demo     = False
                            st.session_state.has_boxes    = has_boxes
                            st.session_state.total_frames = len(frames)
                            st.session_state.frame_idx    = 0
                            st.session_state.is_playing   = False
                            st.session_state.page         = "dashboard"
                            st.rerun()
                    except Exception as exc:
                        st.error(f"❌  Error: {exc}")


# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE 2 – DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
elif st.session_state.page == "dashboard":

    df_full = st.session_state.csv_data   # FIX: define once at top of page

    # ── Compact header bar ───────────────────────────────────────────────────
    badge = "DEMO" if st.session_state.use_demo else "LIVE"
    back_col, title_col = st.columns([1, 9])
    with back_col:
        if st.button("← Back", key="back_btn"):
            st.session_state.is_playing = False
            st.session_state.page       = "landing"
            st.rerun()
    with title_col:
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:10px;padding-top:4px;">
                <span class="app-header-title">FRUITIST</span>
                <span class="app-header-badge">{badge}</span>
                <span class="app-header-sub">
                    &nbsp;·&nbsp; Frame-by-frame ripeness analytics with live threshold filtering
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        "<hr style='border-color:rgba(255,255,255,0.07);margin:10px 0 16px;'>",
        unsafe_allow_html=True,
    )

    # ════════════════════════════════════════════════════════════════════════
    #  CONTROL PANEL VALUES  (read first so both columns can use them)
    # ════════════════════════════════════════════════════════════════════════
    # We render controls inside col_controls below, but collect their values
    # into local vars so col_workspace (rendered in same rerun) can also use them.
    # Streamlit evaluates columns top-to-bottom in code order, so we can
    # define the widgets in col_controls first, then render the frame in
    # col_workspace using those values.

    col_workspace, col_controls = st.columns([7, 3], gap="medium")

    # ── RIGHT COLUMN – Controls ───────────────────────────────────────────────
    with col_controls:

        # ── Model configuration card ──────────────────────────────────────
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown(
            "<p class='section-heading'>🎛️ &nbsp;MODEL CONFIGURATION</p>",
            unsafe_allow_html=True,
        )

        conf_threshold = st.slider(
            "Confidence Threshold", 0.0, 1.0, 0.50, 0.05,
            help="Hide detections below this confidence score.",
        )
        nms_threshold = st.slider(
            "NMS (IoU) Threshold", 0.0, 1.0, 0.45, 0.05,
            help="Overlap threshold for non-maximum suppression.",
        )

        st.markdown(
            "<hr style='border-color:rgba(255,255,255,0.05);margin:12px 0;'>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p class='section-heading'>🏷️ &nbsp;BERRY FILTER</p>",
            unsafe_allow_html=True,
        )

        c_ripe  = st.checkbox("🍓  Ripe",          value=True)
        c_trans = st.checkbox("🍊  Transitioning",  value=True)
        c_under = st.checkbox("🍏  Underripe",      value=True)

        active_classes = (
            (["ripe"]          if c_ripe  else []) +
            (["transitioning"] if c_trans else []) +
            (["underripe"]     if c_under else [])
        )

        st.markdown(
            "<hr style='border-color:rgba(255,255,255,0.05);margin:12px 0;'>",
            unsafe_allow_html=True,
        )
        st.markdown(
            "<p class='section-heading'>⏱️ &nbsp;PLAYBACK RATE</p>",
            unsafe_allow_html=True,
        )

        play_speed = st.select_slider(
            "Frames per second",
            options=[0.20, 0.10, 0.05, 0.02, 0.01],
            value=st.session_state.play_speed,
            format_func=lambda s: f"{int(round(1 / s))} FPS",
            label_visibility="collapsed",
        )
        st.session_state.play_speed = play_speed
        st.markdown("</div>", unsafe_allow_html=True)

        # ── Harvest insight card ──────────────────────────────────────────
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown(
            "<p class='section-heading'>📊 &nbsp;HARVEST QUALITY INSIGHTS</p>",
            unsafe_allow_html=True,
        )

        # Calculate cumulative unique counts up to current frame
        past = df_full[df_full["frame"] <= st.session_state.frame_idx]
        past = past[past["confidence"] >= conf_threshold]
        past = past[past["class"].isin(active_classes)]

        if "track_id" in past.columns:
            uniq = past.drop_duplicates(subset=["track_id"])
        else:
            uniq = past.drop_duplicates(subset=["frame", "class"])

        ripe_count  = int((uniq["class"] == "ripe").sum())
        trans_count = int((uniq["class"] == "transitioning").sum())
        under_count = int((uniq["class"] == "underripe").sum())
        total_count = ripe_count + trans_count + under_count

        readiness = int(ripe_count / total_count * 100) if total_count > 0 else 0

        # Readiness bar
        st.markdown(
            f"""
            <div class="readiness-wrap">
                <div class="readiness-label">Harvest Readiness Index</div>
                <div class="readiness-val">{readiness}%</div>
                <div class="readiness-bar-bg">
                    <div class="readiness-bar-fill" style="width:{readiness}%;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Alert
        if total_count == 0:
            alert_style = "background:rgba(255,255,255,0.03);border-color:rgba(255,255,255,0.06);color:#64748B;"
            alert_icon  = "⏳"
            alert_title = "Awaiting data…"
            alert_body  = "Press ▶ Play to start the simulation."
        elif readiness >= 75:
            alert_style = ""   # default green
            alert_icon  = "🟢"
            alert_title = "Ready for Harvest"
            alert_body  = "Ripe berries exceed 75 %. Batch is at optimal sugar–acid levels."
        elif under_count / total_count > 0.40:
            alert_style = "background:rgba(239,68,68,0.08);border-color:rgba(239,68,68,0.2);color:#FCA5A5;"
            alert_icon  = "🔴"
            alert_title = "Delay Harvest"
            alert_body  = "Underripe proportion > 40 %. Recommend waiting 4–5 days."
        else:
            alert_style = "background:rgba(245,158,11,0.08);border-color:rgba(245,158,11,0.2);color:#FCD34D;"
            alert_icon  = "🟡"
            alert_title = "Monitor Closely"
            alert_body  = "Transitioning phase active. Harvesting can begin soon."

        st.markdown(
            f"""
            <div class="status-alert" style="{alert_style}">
                <span style="font-size:1.1rem;">{alert_icon}</span>
                <div>
                    <strong>{alert_title}</strong><br>
                    <span style="font-size:0.78rem;opacity:0.85;">{alert_body}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Export button
        if total_count > 0:
            st.download_button(
                "📥  Export Filtered Report (CSV)",
                data=uniq.to_csv(index=False).encode(),
                file_name=f"fruitist_report_frame{st.session_state.frame_idx}.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.markdown("</div>", unsafe_allow_html=True)

    # ── LEFT COLUMN – Video + controls + metrics ──────────────────────────────
    with col_workspace:

        # ── 16 : 9 video frame ───────────────────────────────────────────
        st.markdown("<div class='video-wrapper'>", unsafe_allow_html=True)

        if st.session_state.use_demo:
            frame_img, active_bbox_count = utils.get_simulated_frame(
                st.session_state.frame_idx,
                df_full,
                confidence_threshold=conf_threshold,
                active_classes=active_classes,
            )
        else:
            # Overlay boxes on actual uploaded frame
            raw  = st.session_state.video_frames[st.session_state.frame_idx]
            pil  = Image.fromarray(raw)
            drw  = ImageDraw.Draw(pil)
            fdet = df_full[df_full["frame"] == st.session_state.frame_idx]
            active_bbox_count = 0
            for _, row in fdet.iterrows():
                label = row["class"]
                conf  = float(row["confidence"])
                if conf >= conf_threshold and label in active_classes:
                    active_bbox_count += 1
                    x0, y0 = int(row["xmin"]), int(row["ymin"])
                    x1, y1 = int(row["xmax"]), int(row["ymax"])
                    bc = (
                        utils.COLOR_RIPE if label == "ripe"
                        else utils.COLOR_TRANSITIONING if label == "transitioning"
                        else utils.COLOR_UNDERRIPE
                    )
                    drw.rectangle([x0, y0, x1, y1], outline=bc, width=3)
                    bl = 12
                    for (a, b, c, d), (e, f, g, h) in [
                        ((x0,y0,x0+bl,y0),(x0,y0,x0,y0+bl)),
                        ((x1,y0,x1-bl,y0),(x1,y0,x1,y0+bl)),
                        ((x0,y1,x0+bl,y1),(x0,y1,x0,y1-bl)),
                        ((x1,y1,x1-bl,y1),(x1,y1,x1,y1-bl)),
                    ]:
                        drw.line([a,b,c,d], fill=(255,255,255), width=2)
                        drw.line([e,f,g,h], fill=(255,255,255), width=2)
                    txt = f"{label.upper()} {conf:.2f}"
                    tw, th = len(txt) * 7, 14
                    drw.rectangle([x0, max(0, y0-th-4), x0+tw+8, y0], fill=bc)
                    drw.text((x0+4, max(0, y0-th-2)), txt, fill=(255,255,255))
            frame_img = pil

        st.image(frame_img, width='stretch')
        st.markdown("</div>", unsafe_allow_html=True)

        # ── Playback controls (all in one row) ───────────────────────────
        pb_play, pb_next, pb_reset, pb_slider = st.columns([1.2, 1.2, 1.2, 7])

        with pb_play:
            if st.session_state.is_playing:
                if st.button("⏸ Pause", width='stretch'):
                    st.session_state.is_playing = False
                    st.rerun()
            else:
                if st.button("▶ Play", width='stretch'):
                    st.session_state.is_playing = True
                    st.rerun()

        with pb_next:
            if st.button("⏩ +1", width='stretch'):
                st.session_state.is_playing = False
                st.session_state.frame_idx  = (
                    (st.session_state.frame_idx + 1) % st.session_state.total_frames
                )
                st.rerun()

        with pb_reset:
            if st.button("⏮ Reset", width='stretch'):
                st.session_state.is_playing = False
                st.session_state.frame_idx  = 0
                st.rerun()

        with pb_slider:
            sel = st.slider(
                "scrub",
                0, st.session_state.total_frames - 1,
                st.session_state.frame_idx,
                label_visibility="collapsed",
            )
            if sel != st.session_state.frame_idx:
                st.session_state.frame_idx  = sel
                st.session_state.is_playing = False
                st.rerun()

        # Info row below controls
        st.markdown(
            f"""
            <div class="playback-info">
                <span>Frame <strong>{st.session_state.frame_idx + 1}</strong>
                      / {st.session_state.total_frames}</span>
                <span>Bounding boxes: <span class="highlight">{active_bbox_count}</span></span>
                <span>Rate: <strong>{int(round(1 / st.session_state.play_speed))} FPS</strong></span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # ── Metric cards ─────────────────────────────────────────────────
        st.markdown(
            f"""
            <div class="metric-row">
                <div class="metric-card mc-ripe">
                    <div class="mc-label">🍓 Ripe</div>
                    <div class="mc-value v-ripe">{ripe_count}</div>
                    <div class="mc-sub">Cumulative unique</div>
                </div>
                <div class="metric-card mc-trans">
                    <div class="mc-label">🍊 Transitioning</div>
                    <div class="mc-value v-trans">{trans_count}</div>
                    <div class="mc-sub">Cumulative unique</div>
                </div>
                <div class="metric-card mc-under">
                    <div class="mc-label">🍏 Underripe</div>
                    <div class="mc-value v-under">{under_count}</div>
                    <div class="mc-sub">Cumulative unique</div>
                </div>
                <div class="metric-card" style="border-bottom:3px solid #818CF8;">
                    <div class="mc-label">📦 Total</div>
                    <div class="mc-value" style="color:#818CF8;">{total_count}</div>
                    <div class="mc-sub">All classes</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ════════════════════════════════════════════════════════════════════════
    #  TABBED ANALYTICS SECTION
    # ════════════════════════════════════════════════════════════════════════
    st.markdown(
        "<hr style='border-color:rgba(255,255,255,0.07);margin:6px 0 18px;'>",
        unsafe_allow_html=True,
    )

    tab_trend, tab_dist, tab_raw = st.tabs(
        ["📈  Cumulative Trend", "🍰  Ripeness Breakdown", "📋  Raw Detections"]
    )

    # ── TAB 1: Cumulative line chart ──────────────────────────────────────
    with tab_trend:
        # Build history efficiently using groupby instead of per-frame loop
        # (FIX: the old O(n²) approach produced garbage x-axis values)
        if st.session_state.frame_idx > 0:
            history = (
                df_full[
                    (df_full["frame"] <= st.session_state.frame_idx)
                    & (df_full["confidence"] >= conf_threshold)
                    & (df_full["class"].isin(active_classes))
                ]
                .copy()
            )

            # For cumulative unique count: pivot by class, count unique track_ids per frame
            records = []
            seen = {"ripe": set(), "transitioning": set(), "underripe": set()}

            for f in range(st.session_state.frame_idx + 1):
                fdata = history[history["frame"] == f]
                for _, row in fdata.iterrows():
                    key = row["track_id"] if "track_id" in row.index else (f, row["class"])
                    seen[row["class"]].add(key)
                records.append({
                    "Frame": f + 1,
                    "Ripe":         len(seen["ripe"]),
                    "Transitioning":len(seen["transitioning"]),
                    "Underripe":    len(seen["underripe"]),
                })

            chart_df = pd.DataFrame(records)

            fig = go.Figure()
            color_map = {
                "Ripe":          utils.HEX_RIPE,
                "Transitioning": utils.HEX_TRANSITIONING,
                "Underripe":     utils.HEX_UNDERRIPE,
            }
            cls_map = {
                "Ripe":          "ripe",
                "Transitioning": "transitioning",
                "Underripe":     "underripe",
            }
            for col_name, color in color_map.items():
                if cls_map[col_name] in active_classes:
                    fig.add_trace(go.Scatter(
                        x=chart_df["Frame"], y=chart_df[col_name],
                        mode="lines",
                        name=col_name,
                        line=dict(color=color, width=2.5),
                        fill="tozeroy",
                        fillcolor=_FILL_COLORS.get(color, "rgba(99,102,241,0.06)"),
                        hovertemplate=f"<b>{col_name}</b><br>Frame %{{x}}<br>Count: %{{y}}<extra></extra>",
                    ))

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=10, t=20, b=10),
                height=280,
                legend=dict(
                    orientation="h", y=1.08, x=0,
                    font=dict(color="#94A3B8", size=12),
                    bgcolor="rgba(0,0,0,0)",
                ),
                xaxis=dict(
                    gridcolor="rgba(255,255,255,0.04)",
                    tickfont=dict(color="#64748B"),
                    title=dict(text="Frame", font=dict(color="#64748B", size=11)),
                    zeroline=False,
                ),
                yaxis=dict(
                    gridcolor="rgba(255,255,255,0.04)",
                    tickfont=dict(color="#64748B"),
                    title=dict(text="Unique Count", font=dict(color="#64748B", size=11)),
                    zeroline=False,
                    rangemode="tozero",
                ),
            )
            st.plotly_chart(fig, width='stretch', config={"displayModeBar": False})
        else:
            st.markdown(
                "<p style='color:#475569;text-align:center;padding:40px 0;'>Press ▶ Play to generate trend data.</p>",
                unsafe_allow_html=True,
            )

    # ── TAB 2: Donut breakdown ────────────────────────────────────────────
    with tab_dist:
        if total_count > 0:
            labels, values, colors = [], [], []
            for lbl, cnt, clr in [
                ("Ripe",          ripe_count,  utils.HEX_RIPE),
                ("Transitioning", trans_count, utils.HEX_TRANSITIONING),
                ("Underripe",     under_count, utils.HEX_UNDERRIPE),
            ]:
                if cnt > 0 and lbl.lower() in active_classes:
                    labels.append(lbl)
                    values.append(cnt)
                    colors.append(clr)

            left_d, right_d = st.columns([1, 1], gap="large")

            with left_d:
                fig_d = go.Figure(go.Pie(
                    labels=labels, values=values, hole=0.52,
                    marker=dict(colors=colors, line=dict(color="#0B0F19", width=2)),
                    textinfo="percent+label",
                    hoverinfo="label+value",
                    textfont=dict(color="#E2E8F0", size=13),
                ))
                fig_d.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=280,
                    legend=dict(font=dict(color="#94A3B8"), bgcolor="rgba(0,0,0,0)"),
                    annotations=[dict(
                        text=f"<b>{total_count}</b><br><span style='font-size:10px'>fruits</span>",
                        x=0.5, y=0.5, font_size=18, showarrow=False,
                        font=dict(color="#E2E8F0"),
                    )],
                )
                st.plotly_chart(fig_d, width='stretch', config={"displayModeBar": False})

            with right_d:
                # Horizontal bar
                fig_bar = go.Figure()
                bar_data = [(lbl, cnt, clr) for lbl, cnt, clr in
                            [("Ripe", ripe_count, utils.HEX_RIPE),
                             ("Transitioning", trans_count, utils.HEX_TRANSITIONING),
                             ("Underripe", under_count, utils.HEX_UNDERRIPE)]
                            if cnt > 0 and lbl.lower() in active_classes]
                for lbl, cnt, clr in bar_data:
                    pct = int(cnt / total_count * 100)
                    fig_bar.add_trace(go.Bar(
                        y=[lbl], x=[cnt],
                        orientation="h",
                        marker=dict(color=clr, line=dict(width=0)),
                        name=lbl,
                        text=[f"{cnt}  ({pct}%)"],
                        textposition="inside",
                        insidetextanchor="start",
                        textfont=dict(color="#fff", size=12),
                        hovertemplate=f"<b>{lbl}</b>: {cnt} ({pct}%)<extra></extra>",
                    ))
                fig_bar.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    barmode="group",
                    height=280,
                    margin=dict(l=10, r=10, t=20, b=10),
                    showlegend=False,
                    xaxis=dict(gridcolor="rgba(255,255,255,0.04)", tickfont=dict(color="#64748B"), zeroline=False),
                    yaxis=dict(tickfont=dict(color="#94A3B8", size=13)),
                )
                st.plotly_chart(fig_bar, width='stretch', config={"displayModeBar": False})
        else:
            st.markdown(
                "<p style='color:#475569;text-align:center;padding:40px 0;'>No detections yet – start playback.</p>",
                unsafe_allow_html=True,
            )

    # ── TAB 3: Raw detection table ─────────────────────────────────────────
    with tab_raw:
        frame_dets = df_full[df_full["frame"] == st.session_state.frame_idx].copy()
        if not frame_dets.empty:
            frame_dets_display = frame_dets[
                [c for c in ["frame", "track_id", "class", "confidence", "xmin", "ymin", "xmax", "ymax"]
                 if c in frame_dets.columns]
            ].sort_values("confidence", ascending=False)

            def _color_class(val):
                colors_map = {
                    "ripe":          "color:#FF3366;font-weight:600",
                    "transitioning": "color:#FFAA00;font-weight:600",
                    "underripe":     "color:#2EE59D;font-weight:600",
                }
                return colors_map.get(str(val).lower(), "")

            styled = frame_dets_display.style.map(_color_class, subset=["class"])
            st.dataframe(styled, width='stretch', height=280)
        else:
            st.markdown(
                "<p style='color:#475569;text-align:center;padding:40px 0;'>No detections for this frame.</p>",
                unsafe_allow_html=True,
            )

    # ════════════════════════════════════════════════════════════════════════
    #  PLAYBACK LOOP (runs AFTER full render to avoid blank frames)
    # ════════════════════════════════════════════════════════════════════════
    if st.session_state.is_playing:
        st.session_state.frame_idx = (
            (st.session_state.frame_idx + 1) % st.session_state.total_frames
        )
        time.sleep(st.session_state.play_speed)
        st.rerun()
