import time
import random
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Sensor Dashboard", layout="wide")
st.title("Mechatronics Sensor Monitoring Dashboard")

# sensor name: (min reading, max reading, safe limit, unit)
SENSORS = {
    "Motor Temperature": (60, 75, 90, "C"),
    "Motor Speed": (1400, 1600, 1800, "RPM"),
    "Voltage": (11.5, 12.5, 13.5, "V"),
    "Vibration": (0.1, 0.6, 1.0, "g"),
}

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
    for name, (low, high, limit, unit) in SENSORS.items():
        data = st.session_state.history[name]
        if len(data) < 5:
            continue
        recent = data[-10:]
        avg = sum(recent) / len(recent)
        peak = max(recent)
        trend = recent[-1] - recent[0]
        alerts = st.session_state.alerts_count[name]

        if peak > limit:
            status = "DANGER"
            advice = "exceeded the safe limit, inspect immediately"
        elif avg > high * 0.97:
            status = "WARNING"
            advice = "close to the upper range, monitor closely"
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
    for col, (name, (low, high, limit, unit)) in zip(cols, SENSORS.items()):
        value = random.uniform(low, high)
        if random.random() < 0.05:
            value = limit + random.uniform(0.01, 0.1) * limit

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


# Controls: pause the live readings so the analysis button can be used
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