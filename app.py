import html
import os
import tempfile

import altair as alt
import pandas as pd
import streamlit as st
from PIL import Image

from src.detector import analyze_image
from src.video_analysis import analyze_video

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="DEEPTRACE | AI Media Forensics",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="auto",
)

# =====================================================
# 2. THEME (black by default)
# =====================================================
THEMES = {
    "dark": {
        "bg": "#000000", "side": "rgba(10,10,10,.88)", "text": "#FFFFFF",
        "muted": "#B3B3B3", "glass": "rgba(255,255,255,.055)",
        "glass-hover": "rgba(255,255,255,.095)", "line": "rgba(255,255,255,.09)",
        "solid": "#181818", "accent": "#1ED760", "glow": "rgba(30,215,96,.24)",
        "shadow": "rgba(0,0,0,.55)",
    },
    "light": {
        "bg": "#F6F7F6", "side": "rgba(255,255,255,.85)", "text": "#121212",
        "muted": "#5E6360", "glass": "rgba(255,255,255,.72)",
        "glass-hover": "rgba(255,255,255,.96)", "line": "rgba(0,0,0,.09)",
        "solid": "#FFFFFF", "accent": "#117A37", "glow": "rgba(30,215,96,.20)",
        "shadow": "rgba(20,40,25,.10)",
    },
}

top_left, top_right = st.columns([4, 1])
with top_right:
    light_mode = st.toggle("Light mode", value=False, key="light_mode")

colors = THEMES["light" if light_mode else "dark"]
with top_left:
    st.markdown("<div class='brand'><span></span>DEEPTRACE</div>", unsafe_allow_html=True)

# =====================================================
# 3. STYLES
# =====================================================
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800;900&display=swap');

.stApp {
    background:
        radial-gradient(900px 520px at 15% -8%, var(--glow), transparent 70%),
        radial-gradient(700px 500px at 100% 8%, rgba(80,90,255,.10), transparent 70%),
        var(--bg);
    background-attachment: fixed;
    color: var(--text);
}
.stApp, .stApp p, .stApp label, .stApp button, .stApp h1, .stApp h2, .stApp h3 {
    font-family: 'Figtree', system-ui, sans-serif;
}
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp li {
    color: var(--text);
}
.stApp h2 { font-weight: 800; letter-spacing: -.6px; font-size: 1.75rem; }
.stApp h3 { font-weight: 700; font-size: 1.15rem; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stHeader"] button, [data-testid="stSidebar"] button { color: var(--text); }
[data-testid="stDecoration"] { display: none; }
.block-container { max-width: 1280px; padding: 3.5rem 2.5rem 2rem; }

section[data-testid="stSidebar"] {
    background: var(--side);
    backdrop-filter: blur(28px);
    -webkit-backdrop-filter: blur(28px);
    border-right: 1px solid var(--line);
}

.brand { display: flex; align-items: center; gap: 10px; font-weight: 900;
         font-size: 20px; letter-spacing: -.3px; min-height: 36px; color: var(--text); }
.brand span { width: 14px; height: 14px; border-radius: 50%; background: #1ED760;
              box-shadow: 0 0 18px #1ED760; }
[data-testid="stColumn"]:has([data-testid="stCheckbox"]) [data-testid="stCheckbox"] {
    margin-left: auto; width: fit-content;
}

.nav-item { padding: 11px 14px; border-radius: 8px; font-weight: 600;
            color: var(--muted); transition: .2s; }
.nav-item:hover { background: var(--glass-hover); color: var(--text); }
.status { color: var(--accent); font-weight: 700; font-size: 13px; }

.hero {
    position: relative; overflow: hidden; border-radius: 24px;
    padding: clamp(28px, 5vw, 64px); margin: 8px 0 18px;
    background: linear-gradient(135deg, rgba(30,215,96,.30), var(--glass) 55%, var(--glass));
    border: 1px solid var(--line);
    box-shadow: 0 24px 60px var(--shadow);
    backdrop-filter: blur(24px); -webkit-backdrop-filter: blur(24px);
}
.hero::after {
    content: ""; position: absolute; width: 420px; height: 420px; right: -110px; top: -110px;
    border-radius: 50%; pointer-events: none;
    background: repeating-radial-gradient(circle, transparent 0 22px, var(--line) 23px 24px);
}
.eyebrow { font-size: 11px; font-weight: 800; letter-spacing: 2.2px;
           color: var(--accent); text-transform: uppercase; }
.hero-title { font-size: clamp(38px, 6.4vw, 82px); font-weight: 900; line-height: 1.02;
              letter-spacing: -.035em; margin: 16px 0; position: relative; z-index: 1; }
.hero-text { color: var(--muted); max-width: 590px; font-size: 16px; line-height: 1.65; }

.notice, .card, .empty {
    background: var(--glass); border: 1px solid var(--line); border-radius: 16px;
    backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
}
.notice { padding: 14px 18px; font-size: 13.5px; color: var(--muted); margin-bottom: 14px; }
.cards { display: grid; gap: 14px; margin: 6px 0 18px;
         grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); }
.card { padding: 22px; transition: transform .25s, background .25s; }
.card:hover { transform: translateY(-4px); background: var(--glass-hover);
              box-shadow: 0 18px 40px var(--shadow); }
.card small { display: block; color: var(--muted); font-size: 11px; font-weight: 800;
              letter-spacing: 1.5px; text-transform: uppercase; }
.card strong { display: block; color: var(--accent); font-size: clamp(26px, 3vw, 38px);
               font-weight: 900; margin-top: 8px; overflow-wrap: anywhere; }
.card p { margin: 10px 0 0; font-size: 14px; color: var(--muted) !important; }
.empty { padding: 38px 20px; text-align: center; color: var(--muted); border-style: dashed; }

.score { margin: 0 0 16px; }
.score div { display: flex; justify-content: space-between; gap: 12px;
             font-weight: 700; font-size: 14px; margin-bottom: 7px; }
.track { height: 6px; border-radius: 9px; background: var(--line); overflow: hidden; }
.fill { height: 100%; border-radius: 9px; background: #1ED760; }

.table-wrap { max-height: 360px; overflow: auto; border: 1px solid var(--line);
              border-radius: 16px; background: var(--glass); margin-bottom: 18px; }
.tracks { width: 100%; border-collapse: collapse; font-size: 14px; }
.tracks th, .tracks td { padding: 12px 18px; text-align: left; border: 0;
                         border-bottom: 1px solid var(--line); }
.tracks th { position: sticky; top: 0; background: var(--solid); color: var(--muted);
             font-size: 11px; letter-spacing: 1.4px; text-transform: uppercase; }
.tracks tr:hover td { background: var(--glass-hover); }

/* Tabs as pills */
.stTabs [role="tablist"] { gap: 8px; border: 0; box-shadow: none; }
.stTabs [role="tab"] { background: var(--glass); border: 1px solid var(--line);
    border-radius: 500px; padding: 0 22px; height: 42px; transition: .2s; }
.stTabs [role="tab"] p { font-weight: 700; font-size: 14px; }
.stTabs [role="tab"]:hover { background: var(--glass-hover); }
.stTabs [role="tab"][aria-selected="true"] { background: var(--text); border-color: var(--text); }
.stTabs [role="tab"][aria-selected="true"] p { color: var(--bg); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"],
.stTabs .react-aria-SelectionIndicator { display: none; }
.stTabs [role="tablist"]::after, .stTabs [role="tablist"]::before { display: none; }

[data-testid="stFileUploaderDropzone"] {
    background: var(--glass); border: 1px dashed var(--accent); border-radius: 16px;
    padding: 26px; transition: .2s;
}
[data-testid="stFileUploaderDropzone"]:hover { background: var(--glass-hover); }
[data-testid="stFileUploader"] :is(span, small, div, svg) { color: var(--text); }
[data-testid="stFileUploader"] button {
    background: var(--solid); color: var(--text); border: 1px solid var(--line);
    border-radius: 500px;
}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--muted); opacity: 1; }
.stApp hr { border-color: var(--line); }
[data-testid="stFileChip"], [data-testid="stFileUploaderFile"] {
    background: var(--solid); border: 1px solid var(--line); border-radius: 12px;
}
[data-testid="stFileChip"] * { color: var(--text); }

[data-testid="stElementContainer"]:has(.stButton), .stButton,
.stButton > div, .stButton button { width: 100% !important; }
.stButton > button, .stDownloadButton > button {
    background: #1ED760; border: 0; border-radius: 500px; min-height: 50px;
    padding: 0 30px; transition: transform .18s, box-shadow .18s, background .18s;
}
.stButton > button p, .stDownloadButton > button p, .stDownloadButton > button span {
    color: #000 !important; font-weight: 800; letter-spacing: .4px;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    background: #3BE477; transform: scale(1.025); box-shadow: 0 8px 30px var(--glow);
}

[data-testid="stImage"], [data-testid="stImage"] > div { width: 100%; }
[data-testid="stImage"] img { width: 100% !important; max-height: 520px; object-fit: contain;
    border-radius: 16px; background: var(--glass); }
.stApp video { border-radius: 16px; max-height: 480px; background: #000; }
[data-testid="stVegaLiteChart"] { width: 100%; }

.footer { text-align: center; color: var(--muted); font-size: 12.5px; line-height: 2;
          border-top: 1px solid var(--line); padding-top: 26px; margin-top: 36px; }
.footer b { color: var(--accent); letter-spacing: 2px; }

@media (max-width: 640px) {
    .block-container { padding: 3.5rem 1rem 1.5rem; }
    .hero { border-radius: 18px; }
    .hero::after { opacity: .45; }
    .stTabs [role="tab"] { flex: 1; justify-content: center; padding: 0 10px; }
    .stDownloadButton, .stDownloadButton > button { width: 100%; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
"""

variables = ";".join(f"--{name}:{value}" for name, value in colors.items())
st.markdown(f"<style>:root{{{variables}}}{CSS}</style>", unsafe_allow_html=True)


# =====================================================
# 4. UI HELPERS
# =====================================================
def render(markup):
    st.markdown(markup, unsafe_allow_html=True)


def cards(items):
    body = "".join(
        f"<div class='card'><small>{html.escape(str(label))}</small>"
        f"<strong>{html.escape(str(value))}</strong></div>"
        for label, value in items
    )
    render(f"<div class='cards'>{body}</div>")


def score_bar(label, score):
    percent = max(0.0, min(float(score), 1.0)) * 100
    render(
        f"<div class='score'><div><span>{html.escape(str(label))}</span>"
        f"<span>{percent:.2f}%</span></div>"
        f"<div class='track'><div class='fill' style='width:{percent:.2f}%'></div></div></div>"
    )


def table(df):
    head = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
    rows = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in row) + "</tr>"
        for row in df.itertuples(index=False)
    )
    render(
        f"<div class='table-wrap'><table class='tracks'><thead><tr>{head}</tr></thead>"
        f"<tbody>{rows}</tbody></table></div>"
    )


def show_chart(chart):
    chart = (
        chart.properties(height=280, width="container", background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=colors["muted"], titleColor=colors["muted"],
            gridColor=colors["line"], domainColor=colors["line"], tickColor=colors["line"],
        )
    )
    st.altair_chart(chart, theme=None)


# =====================================================
# 5. SIDEBAR
# =====================================================
with st.sidebar:
    render("<div class='brand'><span></span>DEEPTRACE</div>")
    st.caption("AI MEDIA FORENSICS PLATFORM")
    st.divider()
    render(
        "<div class='eyebrow'>Investigation modules</div>"
        "<div class='nav-item'>🖼️&nbsp; Image investigation</div>"
        "<div class='nav-item'>🎥&nbsp; Video investigation</div>"
        "<div class='nav-item'>📊&nbsp; Analysis reports</div>"
    )
    st.divider()
    st.markdown("### About")
    st.caption("An AI-powered media screening platform using deep learning image classification.")
    st.caption("Python · PyTorch · ViT · OpenCV · Streamlit")
    render("<div class='status'>● SYSTEM READY</div>")

# =====================================================
# 6. HERO
# =====================================================
render(
    "<div class='hero'><div class='eyebrow'>✦ AI powered investigation platform</div>"
    "<div class='hero-title'>See beyond<br>what looks real.</div>"
    "<div class='hero-text'>Investigate images and videos using deep learning. "
    "Examine classification scores and generate structured forensic screening reports.</div></div>"
)
render(
    "<div class='notice'>ⓘ DEEPTRACE provides AI-based screening, not definitive proof of "
    "authenticity. Model scores are not verified probabilities of authenticity.</div>"
)

image_tab, video_tab = st.tabs(["🖼️ Image Lab", "🎥 Video Lab"])

# =====================================================
# 7. IMAGE INVESTIGATION
# =====================================================
with image_tab:
    st.markdown("## Image Investigation")
    st.caption("Upload visual evidence to perform AI-based screening.")

    uploaded_image = st.file_uploader(
        "Choose an image", type=["jpg", "jpeg", "png", "webp"], key="image"
    )

    if not uploaded_image:
        render("<div class='empty'>Drop an image above to start an investigation.</div>")
    else:
        try:
            image = Image.open(uploaded_image).convert("RGB")
            image_id = (uploaded_image.name, uploaded_image.size,
                        hash(uploaded_image.getvalue()))

            col1, col2 = st.columns([1.15, 0.85], gap="large")
            with col1:
                st.markdown("### Evidence Preview")
                st.image(image)
                st.caption(f"{uploaded_image.name} · {uploaded_image.size / 1024:.1f} KB")

            with col2:
                st.markdown("### Investigation Panel")
                render(
                    "<div class='card' style='margin-bottom:14px'><small>Image screening</small>"
                    "<p>Run the AI classifier to inspect the uploaded image.</p></div>"
                )
                if st.button("▶  ANALYSE IMAGE", key="analyze_image"):
                    with st.spinner("Running AI investigation..."):
                        result = analyze_image(image)
                    st.session_state["image_result"] = (image_id, result)

            saved = st.session_state.get("image_result")
            # Only show a result that belongs to the image currently uploaded
            if saved and saved[0] == image_id:
                result = saved[1]
                st.divider()
                st.markdown("## Investigation Results")
                cards([
                    ("Predicted class", result["prediction"]),
                    ("Model confidence", f"{float(result['confidence']) * 100:.2f}%"),
                ])

                st.markdown("### Class probability distribution")
                for label, score in result["scores"].items():
                    score_bar(label, score)

                report = pd.DataFrame([{
                    "File": uploaded_image.name,
                    "Predicted Class": result["prediction"],
                    "Model Confidence": result["confidence"],
                    "Class Scores": str(result["scores"]),
                }])
                st.download_button(
                    "⬇ DOWNLOAD IMAGE REPORT",
                    data=report.to_csv(index=False),
                    file_name="deeptrace_image_report.csv",
                    mime="text/csv",
                )
                st.caption("Model confidence represents the classifier's output score, "
                           "not verified authenticity.")
        except Exception as error:
            st.error(f"Image analysis failed: {error}")

# =====================================================
# 8. VIDEO INVESTIGATION
# =====================================================
with video_tab:
    st.markdown("## Video Investigation")
    st.caption("Extract selected video frames and screen them individually.")

    uploaded_video = st.file_uploader("Choose a video", type=["mp4", "avi", "mov"], key="video")

    if not uploaded_video:
        render("<div class='empty'>Drop a video above to start an investigation.</div>")
    else:
        video_id = (uploaded_video.name, uploaded_video.size,
                    hash(uploaded_video.getvalue()))
        preview, panel = st.columns([1.15, 0.85], gap="large")
        with preview:
            st.video(uploaded_video)
            st.caption(f"{uploaded_video.name} · {uploaded_video.size / (1024 * 1024):.2f} MB")
        with panel:
            render(
                "<div class='card' style='margin-bottom:14px'><small>Video screening</small>"
                "<p>Up to 8 frames are sampled and classified one by one.</p></div>"
            )
            run = st.button("▶  ANALYSE VIDEO", key="analyze_video")

        if run:
            temp_path = None
            st.session_state.pop("video_result", None)
            try:
                suffix = os.path.splitext(uploaded_video.name)[1] or ".mp4"
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                    temp_file.write(uploaded_video.getvalue())
                    temp_path = temp_file.name
                with st.spinner("Extracting and analysing video frames..."):
                    results = analyze_video(temp_path, max_frames=8)
                if results:
                    st.session_state["video_result"] = (video_id, pd.DataFrame(results))
                else:
                    st.warning("No readable frames were found.")
            except Exception as error:
                st.error(f"Video analysis failed: {error}")
            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

        saved = st.session_state.get("video_result")
        if saved and saved[0] == video_id:
            df = saved[1]
            st.divider()
            st.markdown("## Video Investigation Results")

            labels = df["prediction"].astype(str).str.lower()
            cards([
                ("Frames analysed", len(df)),
                ("Real-labelled frames", int(labels.str.contains("real").sum())),
                ("Fake-labelled frames", int(labels.str.contains("fake").sum())),
            ])

            display_df = df.copy()
            display_df["confidence"] = (display_df["confidence"].astype(float) * 100).round(2)
            display_df = display_df.rename(columns={
                "frame": "Frame Number",
                "prediction": "Predicted Class",
                "confidence": "Confidence (%)",
            })
            st.markdown("### Frame-by-frame results")
            table(display_df)

            chart_df = df.assign(percent=df["confidence"].astype(float) * 100)
            counts = df["prediction"].value_counts().rename_axis("label").reset_index(name="frames")

            left, right = st.columns([1.5, 1], gap="large")
            with left:
                st.markdown("### Confidence across frames")
                show_chart(
                    alt.Chart(chart_df)
                    .mark_line(color="#1ED760", strokeWidth=3,
                               point=alt.OverlayMarkDef(color="#1ED760", size=70))
                    .encode(
                        x=alt.X("frame:O", title="Frame", axis=alt.Axis(labelAngle=0)),
                        y=alt.Y("percent:Q", title="Confidence (%)",
                                scale=alt.Scale(domain=[0, 100])),
                        tooltip=["frame", "prediction", alt.Tooltip("percent:Q", format=".2f")],
                    )
                )
            with right:
                st.markdown("### Prediction distribution")
                show_chart(
                    alt.Chart(counts)
                    .mark_bar(color="#1ED760", cornerRadiusEnd=6, size=46)
                    .encode(
                        x=alt.X("label:N", title=None, axis=alt.Axis(labelAngle=0)),
                        y=alt.Y("frames:Q", title="Frames", axis=alt.Axis(tickMinStep=1)),
                        tooltip=["label", "frames"],
                    )
                )

            st.download_button(
                "⬇ DOWNLOAD VIDEO REPORT",
                data=display_df.to_csv(index=False).encode("utf-8"),
                file_name="deeptrace_video_report.csv",
                mime="text/csv",
            )
            st.caption("Results represent sampled frames. The system does not yet detect "
                       "temporal inconsistencies or establish video authenticity.")

# =====================================================
# 9. FOOTER
# =====================================================
render(
    "<div class='footer'><b>DEEPTRACE</b><br>AI Media Forensics Platform<br>"
    "Built with Python · PyTorch · OpenCV · Streamlit<br>"
    "Research and Educational Project · 2026</div>"
)
st.markdown("""
<div style="
    text-align: center;
    padding: 25px 0 12px 0;
    margin-top: 50px;
    border-top: 1px solid rgba(128,128,128,0.2);
    font-size: 13px;
    letter-spacing: 1px;
    opacity: 0.7;
">
    made by <span style="font-weight: 700;">@lipika1406</span>
</div>
""", unsafe_allow_html=True)