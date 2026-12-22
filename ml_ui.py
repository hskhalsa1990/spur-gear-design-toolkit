"""Streamlit tab for the ml package."""
import cv2
import numpy as np
import pandas as pd
import streamlit as st

import design_insights
import ml_data as data
import ml_models as models
import ml_timeseries as timeseries
import ml_vision as vision


@st.cache_resource
def surrogate():
    return models.train_ml(data.make_dataset())


def render(current):
    st.markdown("#### ML safety-factor estimate")
    if st.checkbox("Train model (synthetic data)", key="ml_train"):
        model, score = surrogate()
        row = pd.DataFrame([{k: current[k] for k in data.RAW}])
        bend, contact = np.exp(model.predict(data.features(row))[0])
        st.write(f"Bending SF {bend:.2f}, pitting SF {contact:.2f} (test R² {score:.3f})")
        st.caption("Assumes 150 / 550 MPa steel, no helix or shift. Use the formulas for design.")

    st.markdown("#### Vibration trend")
    log = st.file_uploader("CSV with an 'rms' column (hourly, mm/s)", type="csv", key="ml_csv")
    if log is not None:
        try:
            table, hours = timeseries.analyse(pd.read_csv(log)["rms"].dropna())
            st.line_chart(table[["rms", "mean"]])
            st.write(f"Anomalies: {int(table.anomaly.sum())}")
            st.write("No rising trend" if hours is None else f"Hours to 7.1 mm/s: {hours:.0f}")
        except Exception as e:
            st.error(f"Could not read the file: {e}")

    st.markdown("#### Count teeth from a photo")
    photo = st.file_uploader("Dark gear, plain light background, face-on", type=["png", "jpg", "jpeg"], key="ml_img")
    if photo is not None:
        gray = cv2.imdecode(np.frombuffer(photo.getvalue(), np.uint8), cv2.IMREAD_GRAYSCALE)
        try:
            if gray is None:
                raise ValueError("not a readable image")
            st.image(gray, width=300)
            st.metric("Estimated teeth", vision.count_teeth(gray))
        except ValueError as e:
            st.error(str(e))

    st.markdown("#### Identify an unknown spur gear")
    z = int(st.number_input("Number of teeth", 8, value=20, key="id_z"))
    od = st.number_input("Measured outside diameter (mm)", 1.0, value=66.0, key="id_od")
    found = design_insights.identify_gear(z, od)
    st.write(f"Closest standard: {found['standard']}, pitch diameter {found['pitch_dia_mm']} mm "
             f"(error {found['error_%']}%)")
    if not found["close"]:
        st.warning("Poor match: the gear may be profile-shifted, helical, stub-tooth or worn.")
