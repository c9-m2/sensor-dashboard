import os
import time
import random
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Sensor Dashboard", layout="wide")

# ---------- Sidebar: logo + adjustable limits ----------
logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
if os.path.exists(logo_path):
    st.sidebar.image(logo_path, use_container_width=True)

st.sidebar.header("Alert Limits | حدود التحذير")

# sensor name: (min reading, max reading, default limit, unit, slider min, slider max)
SENSORS = {
    "Motor Temperature": (60.0, 75.0, 90.0, "C", 40.0, 120.0),
    "Motor Speed": (1400.0, 1600.0, 1800.0, "RPM", 1000.0, 2200.0),
    "Voltage": (11.5, 12.5, 13.5, "V", 10.0, 16.0),
    "Vibration": (0.1, 0.6, 1.0, "g", 0.0, 2.0),
}

# The sliders live in the sidebar. Their values are kept in session_state
# so a change is picked up on the very next refresh.
limits = {}
for name, (low, high, default, unit, smin, smax) in SENSORS.items():
    limits[name] = st.sidebar.slider(
        f"{name} ({unit})",
        min_value=smin,
        max_value=smax,
        value=default,
        key=f"limit_{name}",
    )

# ---------- Title ----------
st.title("Mechatronics Sensor Monitoring Dashboard")
st.subheader("لوحة مراقبة الحساسات – هندسة الميكاترونكس | جامعة البصرة")
st.subheader(" المهندس: منتظر الاسدي")

MAX_POINTS = 60

if "history" not in st.session_state:
    st.session_state.history = {name: [] for name in SENSORS}
if "alerts_count" not in st.session_state:
    st.session_state.alerts_count = {name: 0 for name in SENSORS}
if "running" not in st.session_state:
    st.session_state.running = True


def analyze():
    """Smart analysis: rule-based report from the latest readings."""
    lines = []
    for name, (low, high, default, unit, smin, smax) in SENSORS.items():
        data = st.session_state.history[name]
        if len(data) < 5:
            continue
        limit = limits[name]
        recent = data[-10:]
        avg = sum(recent) / len(recent)
        peak = max(recent)
        trend = recent[-1] - recent[0]
        alerts = st.session_state.alerts_count[name]

        if peak > limit:
            status = "DANGER"
            advice = "exceeded the safe limit, inspect immediately"
        elif avg > limit * 0.9:
            status = "WARNING"
            advice = "close to the limit, monitor closely"
        else:
            status = "OK"
            advice = "working normally"

        direction = "rising" if trend > 0 else "falling"
        lines.append(
            f"[{status}] {name}: average {avg:.2f} {unit}, peak {peak:.2f} {unit}, "
            f"{direction}, alerts so far: {alerts}. The sensor is {advice}."
        )

    if not lines:
        return "Not enough data yet. Wait a few seconds and try again."
    return "\n\n".join(lines)


def read_sensors():
    alerts = []
    cols = st.columns(len(SENSORS))
    for col, (name, (low, high, default, unit, smin, smax)) in zip(cols, SENSORS.items()):
        limit = limits[name]
        value = random.uniform(low, high)
        # now and then, a sudden spike so the alert can be shown
        if random.random() < 0.05:
            value = high + random.uniform(0.1, 0.3) * high

        data = st.session_state.history[name]
        data.append(value)
        if len(data) > MAX_POINTS:
            data.pop(0)

        if value > limit:
            st.session_state.alerts_count[name] += 1
            alerts.append(f"{name} exceeded the limit: {value:.2f} {unit}")
            col.error(f"{name}\n\n{value:.2f} {unit}")
        else:
            col.success(f"{name}\n\n{value:.2f} {unit}")

    for message in alerts:
        st.warning(message)

    chart_cols = st.columns(2)
    for i, name in enumerate(SENSORS):
        with chart_cols[i % 2]:
            st.caption(name)
            st.line_chart(pd.DataFrame(st.session_state.history[name], columns=[name]))


# ---------- Controls ----------
c1, c2 = st.columns(2)
if c1.button("Pause / Resume"):
    st.session_state.running = not st.session_state.running
show_report = c2.button("Analyze readings")

if show_report:
    st.session_state.running = False

if st.session_state.running:
    read_sensors()
    time.sleep(1)
    st.rerun()
else:
    st.info("Live readings are paused. Press Pause / Resume to continue.")
    st.subheader("Smart Analysis Report")
    st.text(analyze())
