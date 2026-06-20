"""
Instagram Follow Analyzer - Streamlit Dashboard
-------------------------------------------------
Run locally with:  streamlit run streamlit_app.py
"""

import io
import json
import zipfile
from collections import Counter

import pandas as pd
import plotly.express as px
import streamlit as st

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from parser import extract_usernames
from analyzer import calculate_results
from excel_exporter import build_workbook
from status_checker import check_usernames_bulk


st.set_page_config(page_title="Instagram Follow Analyzer", page_icon="📊", layout="wide")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def read_json_from_bytes(file_bytes):
    return json.loads(file_bytes.decode("utf-8"))


def load_from_zip(zip_bytes):
    """Pulls followers_*.json and following.json out of an Instagram export zip."""
    followers = set()
    following = set()

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        for name in z.namelist():
            base = os.path.basename(name).lower()
            if base.startswith("followers") and base.endswith(".json"):
                data = json.loads(z.read(name).decode("utf-8"))
                followers |= extract_usernames(data)
            elif base == "following.json":
                data = json.loads(z.read(name).decode("utf-8"))
                following |= extract_usernames(data)

    return followers, following


def to_dataframe(entries):
    return pd.DataFrame(entries) if entries else pd.DataFrame(columns=["username", "status"])


def style_status(val):
    colors = {
        "active": "background-color: #C6EFCE; color: #14532d; font-weight: 600;",
        "dead": "background-color: #D9D9D9; color: #1f2937; font-weight: 600;",
        "unknown": "background-color: #FFEB9C; color: #713f12; font-weight: 600;",
        "unchecked": "background-color: #FFEB9C; color: #713f12; font-weight: 600;",
    }
    return colors.get(val, "")


# ---------------------------------------------------------------------------
# Sidebar - instructions + privacy
# ---------------------------------------------------------------------------

with st.sidebar:
    st.title(" How to get your data")
    st.markdown(
        """
1. Open the **Instagram app** → tap your profile.
2. Go to **Menu (☰) → Accounts Center**.
3. Tap **Your information and permissions**.
4. Tap **Download your information**.
5. Choose **Download or transfer information**, select your Instagram
   profile, then **"Some of your information"**.
6. **Important — only select:**
   - ✅ **Followers and following**
   - ❌ Uncheck everything else (posts, messages, comments, etc.)

   This keeps the export tiny (well under 1 MB) and avoids waiting on
   data you don't need for this tool.
7. Set **Date range: All time**, **Format: JSON**, then submit the request.
8. Instagram emails you a download link (usually within minutes to a
   few hours). Download the **.zip** file.
9. Come back here and upload that **.zip** directly — no need to
   extract it yourself.
        """
    )

    st.divider()
    st.subheader("Data privacy")
    st.markdown(
        """
- Your file is processed **only in memory** for this session — it is
  not written to a database or shared with anyone.
- If you're using this on a hosted/shared deployment (e.g. Streamlit
  Community Cloud), assume the file passes through that server while
  your session is active. For maximum privacy, **run this app
  locally** (`streamlit run streamlit_app.py`).
- The optional **live status check** sends each username you follow
  to Instagram's own servers (to see if the profile still resolves).
  Results are cached **only for this session** (in memory) — nothing
  is written to disk, and the cache is gone when you close the tab.
- No data is sent to any third party other than Instagram itself
  (only during the optional status check).
- Closing or refreshing the tab clears everything from memory.
        """
    )


# ---------------------------------------------------------------------------
# Main


st.title("Instagram Follow Analyzer")
st.caption("Find out who isn't following you back — and flag dead or inactive accounts.")

uploaded = st.file_uploader(
    "Upload your Instagram data export (.zip from Accounts Center)",
    type=["zip"],
)

if uploaded is None:
    st.info("Follow the steps in the sidebar to get your export, then upload the .zip here.")
    st.stop()

try:
    followers, following = load_from_zip(uploaded.getvalue())
except Exception as e:
    st.error(f"Couldn't read that file: {e}")
    st.stop()

if not followers and not following:
    st.error(
        "Couldn't find followers/following data in that zip. Make sure you selected "
        "**Followers and following** when requesting your download, and that you're "
        "uploading the original .zip Instagram emailed you."
    )
    st.stop()

st.success(f"Loaded {len(followers)} followers and {len(following)} following.")

# --- Optional live status check ---
st.subheader("Live account status check (optional)")
st.caption(
    "Checks which accounts you follow are still active vs dead/deactivated by "
    "querying Instagram's public profile pages. This is slow and rate-limited by "
    "Instagram on purpose : keep batch sizes modest. Without being logged in, "
    "Instagram often won't reveal enough to tell either way, so expect a chunk "
    "of results to come back **unknown** rather than active/dead : that's "
    "intentional, to avoid wrongly flagging real accounts as dead."
)

col1, col2, col3 = st.columns(3)
with col1:
    do_check = st.checkbox("Enable status check", value=False)
with col2:
    max_checks = st.slider("Max accounts to check", 10, 300, 50, disabled=not do_check)
with col3:
    delay = st.slider("Delay between checks (sec)", 1.0, 5.0, 2.0, disabled=not do_check)

status_map = {}
if do_check:
    if st.button("Run status check"):
        progress_bar = st.progress(0.0)
        status_text = st.empty()

        def progress_cb(done, total, username, status):
            progress_bar.progress(done / total if total else 1.0)
            status_text.text(f"Checking {username}... ({done}/{total}) -> {status}")

        with st.spinner("Checking accounts against Instagram (this can take a while)..."):
            session_cache = st.session_state.setdefault("status_cache", {})
            status_map = check_usernames_bulk(
                following,
                delay=delay,
                max_checks=max_checks,
                cache=session_cache,
                progress_callback=progress_cb,
            )
        st.session_state["status_map"] = status_map
        progress_bar.empty()
        status_text.empty()
        st.success("Status check complete.")

status_map = st.session_state.get("status_map", {})

# Analysis 
results = calculate_results(followers, following, status_map=status_map)
stats = results["stats"]

st.subheader("Overview")
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Followers", stats["followers_count"])
m2.metric("Following", stats["following_count"])
m3.metric("Mutuals", stats["mutuals_count"])
m4.metric("Not Following Back", stats["not_following_back_count"])
m5.metric("Follow-back Ratio", f"{stats['follow_back_ratio']}%")

if status_map:
    s1, s2, s3 = st.columns(3)
    s1.metric("Active", stats["active_count"])
    s2.metric("Dead / Inactive", stats["dead_count"])
    s3.metric("Unknown", stats["unknown_or_unchecked_count"])

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    pie_df = pd.DataFrame(
        {
            "Category": ["Mutuals", "Not Following Back", "You Don't Follow Back"],
            "Count": [
                stats["mutuals_count"],
                stats["not_following_back_count"],
                stats["you_dont_follow_back_count"],
            ],
        }
    )
    fig = px.pie(pie_df, names="Category", values="Count", title="Relationship Breakdown", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

with chart_col2:
    if status_map:
        status_counts = Counter(status_map.values())
        status_df = pd.DataFrame(
            {"Status": list(status_counts.keys()), "Count": list(status_counts.values())}
        )
        fig2 = px.bar(
            status_df, x="Status", y="Count", title="Account Status (people you follow)",
            color="Status",
            color_discrete_map={"active": "#2ecc71", "dead": "#95a5a6", "unknown": "#f1c40f"},
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Run the status check above to see active/dead account breakdown here.")

# --- Tables ---
st.subheader("📋 Details")
tab1, tab2, tab3 = st.tabs(["Not Following Back", "Mutuals", "You Don't Follow Back"])

with tab1:
    df = to_dataframe(results["not_following_back"])
    st.dataframe(df.style.map(style_status, subset=["status"]) if not df.empty else df, use_container_width=True)

with tab2:
    df = to_dataframe(results["mutuals"])
    st.dataframe(df.style.map(style_status, subset=["status"]) if not df.empty else df, use_container_width=True)

with tab3:
    df = to_dataframe(results["you_dont_follow_back"])
    st.dataframe(df.style.map(style_status, subset=["status"]) if not df.empty else df, use_container_width=True)

# --- Downloads ---
st.subheader("Export")

wb = build_workbook(
    results["mutuals"],
    results["not_following_back"],
    results["you_dont_follow_back"],
    stats,
)
excel_buffer = io.BytesIO()
wb.save(excel_buffer)

st.download_button(
    "Download full report (.xlsx, color-coded)",
    data=excel_buffer.getvalue(),
    file_name="instagram_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

csv_buffer = to_dataframe(results["not_following_back"]).to_csv(index=False).encode("utf-8")
st.download_button(
    "Download 'Not Following Back' (.csv)",
    data=csv_buffer,
    file_name="not_following_back.csv",
    mime="text/csv",
)