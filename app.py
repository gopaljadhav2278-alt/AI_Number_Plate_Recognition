
import os
import re
from datetime import date

import cv2
import easyocr
import numpy as np
import pandas as pd
import streamlit as st

from PIL import Image
from dotenv import load_dotenv

from database import save_vehicle_record, fetch_vehicle_records

load_dotenv()

st.set_page_config(
    page_title="AI Number Plate Recognition",
    page_icon="🚗",
    layout="wide"
)

# ---------------- CSS ----------------

st.markdown("""
<style>
.stApp {
    background: #f4f7fb;
}
[data-testid="stSidebar"] {
    background: #14213d;
}
[data-testid="stSidebar"] * {
    color: white;
}
.main-title {
    background: linear-gradient(120deg,#14213d,#2563eb);
    padding: 25px;
    border-radius: 15px;
    color: white;
    margin-bottom: 20px;
}
div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)


# ---------------- LOGIN ----------------

def check_login(username, password):
    return (
        username == os.getenv("APP_USERNAME", "Gopal Jadhav")
        and password == os.getenv("APP_PASSWORD", "Gopal@123")
        and bool(os.getenv("APP_PASSWORD"))
    )


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


if not st.session_state.logged_in:

    st.markdown("<br><br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])

    with col2:

        st.markdown("""
        <div class="main-title">
            <h1>🚗 Vehicle Admin Portal</h1>
            <p>AI Based Number Plate Recognition System</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):

            username = st.text_input("Username")
            password = st.text_input(
                "Password",
                type="password"
            )

            login = st.form_submit_button(
                "Login",
                width="stretch"
            )

        if login:

            if check_login(username.strip(), password):
                st.session_state.logged_in = True
                st.rerun()

            else:
                st.error("Invalid username or password")

    st.stop()


# ---------------- OCR MODEL ----------------

@st.cache_resource
def load_reader():
    return easyocr.Reader(["en"], gpu=False)


def detect_number_plate(uploaded_file):

    image = Image.open(uploaded_file).convert("RGB")
    image = np.array(image)

    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    height, width = image.shape[:2]

    scale = min(1200 / width, 1.0)

    if scale < 1:
        image = cv2.resize(
            image,
            (int(width * scale), int(height * scale))
        )

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    gray = cv2.resize(
        gray, None,
        fx=2, fy=2,
        interpolation=cv2.INTER_CUBIC
    )

    gray = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    ).apply(gray)

    reader = load_reader()

    results = reader.readtext(
        gray,
        detail=1,
        paragraph=False,
        allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    )

    detected = []
    seen = set()

    for bbox, text, confidence in results:

        number = re.sub(
            r"[^A-Z0-9]",
            "",
            text.upper()
        )

        if re.fullmatch(
            r"[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{4}",
            number
        ):

            if number not in seen:

                seen.add(number)
                detected.append((number, float(confidence)))

                points = bbox

                x1 = int(min(p[0] for p in points) / 2)
                y1 = int(min(p[1] for p in points) / 2)
                x2 = int(max(p[0] for p in points) / 2)
                y2 = int(max(p[1] for p in points) / 2)

                cv2.rectangle(
                    image,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    3
                )

                cv2.putText(
                    image,
                    number,
                    (x1, max(y1 - 10, 25)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2
                )

    result = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    return detected, result


# ---------------- DATABASE ----------------

def get_data():

    rows = fetch_vehicle_records()

    columns = [
        "id",
        "vehicle_number",
        "confidence",
        "detection_date",
        "detection_time"
    ]

    df = pd.DataFrame(rows, columns=columns)

    if not df.empty:

        df["detection_date"] = pd.to_datetime(
            df["detection_date"],
            errors="coerce"
        ).dt.date

        confidence = pd.to_numeric(
            df["confidence"],
            errors="coerce"
        )

        # EasyOCR values are normally 0 to 1.
        # Existing percentage values are handled too.
        df["confidence_percent"] = np.where(
            confidence <= 1,
            confidence * 100,
            confidence
        )

        df["confidence_percent"] = (
            df["confidence_percent"].clip(0, 100)
        )

    return df


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("🚘 Vehicle Admin")

    st.caption("Number Plate Recognition")

    st.divider()

    if st.button("🏠 Dashboard", width="stretch"):
        st.session_state.page = "Dashboard"

    if st.button("📸 Upload Photo", width="stretch"):
        st.session_state.page = "Upload"

    if st.button("🗂️ Database Records", width="stretch"):
        st.session_state.page = "Records"

    st.divider()

    if st.button("🚪 Logout", width="stretch"):

        st.session_state.logged_in = False
        st.session_state.page = "Dashboard"
        st.rerun()


# ---------------- DASHBOARD ----------------

if st.session_state.page == "Dashboard":

    st.markdown("""
    <div class="main-title">
        <h1>📊 Vehicle Analytics Dashboard</h1>
        <p>AI-powered vehicle monitoring and detection analytics</p>
    </div>
    """, unsafe_allow_html=True)

    try:

        df = get_data()

        total = len(df)

        today_count = 0
        unique = 0
        avg_confidence = 0.0

        if total:

            today_count = int(
                (df["detection_date"] == date.today()).sum()
            )

            unique = df["vehicle_number"].nunique()

            avg_confidence = df[
                "confidence_percent"
            ].mean()

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("🚗 Total Detections", total)

        c2.metric("📅 Today's Detections", today_count)

        c3.metric("🔢 Unique Vehicles", unique)

        c4.metric(
            "🎯 Average Confidence",
            f"{avg_confidence:.1f}%"
        )

        st.divider()

        left, right = st.columns([1.5, 1])

        with left:

            st.subheader("📈 Daily Detection Analytics")

            if total:

                daily = (
                    df.groupby("detection_date")
                    .size()
                    .reset_index(name="Detections")
                    .sort_values("detection_date")
                )

                st.bar_chart(
                    daily.set_index("detection_date")
                )

            else:

                st.info("No detection data available.")

        with right:

            st.subheader("🎯 Confidence Analytics")

            if total:

                bins = pd.cut(
                    df["confidence_percent"],
                    bins=[-0.01, 50, 70, 85, 100],
                    labels=[
                        "Below 50%",
                        "50-70%",
                        "70-85%",
                        "85-100%"
                    ]
                )

                st.bar_chart(
                    bins.value_counts(sort=False)
                )

            else:

                st.info("Confidence data will appear here.")

        st.divider()

        st.subheader("🕒 Recent Vehicle Detections")

        if total:

            recent = df.head(10)[
                [
                    "vehicle_number",
                    "confidence_percent",
                    "detection_date",
                    "detection_time"
                ]
            ].copy()

            recent.columns = [
                "Vehicle Number",
                "Confidence",
                "Detection Date",
                "Detection Time"
            ]

            recent["Confidence"] = recent[
                "Confidence"
            ].map(lambda x: f"{x:.1f}%")

            st.dataframe(
                recent,
                width="stretch",
                hide_index=True
            )

        else:

            st.info("No vehicle records found.")

    except Exception as error:

        st.error("Database connection failed.")
        st.code(str(error))


# ---------------- UPLOAD ----------------

elif st.session_state.page == "Upload":

    st.markdown("""
    <div class="main-title">
        <h1>📸 Upload Vehicle Image</h1>
        <p>Detect and recognize vehicle registration numbers</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Choose vehicle image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file:

        st.image(
            uploaded_file,
            caption="Uploaded Vehicle Image",
            width="stretch"
        )

        if st.button(
            "🔍 Detect Number Plate",
            type="primary"
        ):

            try:

                with st.spinner("Detecting number plates..."):

                    detected, output = detect_number_plate(
                        uploaded_file
                    )

                st.image(
                    output,
                    caption="Detection Result",
                    width="stretch"
                )

                if detected:

                    st.success(
                        f"{len(detected)} number plate(s) detected"
                    )

                    for number, confidence in detected:

                        try:

                            save_vehicle_record(
                                number,
                                confidence
                            )

                            st.write(
                                f"**{number}** | "
                                f"Confidence: {confidence * 100:.1f}% "
                                "| Saved successfully"
                            )

                        except Exception as error:

                            st.error(
                                f"Database save failed for {number}: {error}"
                            )

                else:

                    st.warning(
                        "No valid number plate detected. "
                        "Try a clearer image."
                    )

            except Exception as error:

                st.error(f"Detection failed: {error}")


# ---------------- RECORDS ----------------

elif st.session_state.page == "Records":

    st.markdown("""
    <div class="main-title">
        <h1>🗂️ Vehicle Database Records</h1>
        <p>Search and export recognized vehicle records</p>
    </div>
    """, unsafe_allow_html=True)

    try:

        df = get_data()

        st.metric("Total Stored Records", len(df))

        if not df.empty:

            search = st.text_input(
                "Search Vehicle Number"
            )

            filtered = df.copy()

            if search:

                filtered = filtered[
                    filtered["vehicle_number"].str.contains(
                        search.strip(),
                        case=False,
                        na=False
                    )
                ]

            display = filtered[
                [
                    "id",
                    "vehicle_number",
                    "confidence_percent",
                    "detection_date",
                    "detection_time"
                ]
            ].copy()

            display.columns = [
                "ID",
                "Vehicle Number",
                "Confidence",
                "Detection Date",
                "Detection Time"
            ]

            display["Confidence"] = display[
                "Confidence"
            ].map(lambda x: f"{x:.1f}%")

            st.dataframe(
                display,
                width="stretch",
                hide_index=True
            )

            st.download_button(
                "⬇️ Download CSV",
                display.to_csv(index=False).encode("utf-8-sig"),
                file_name="vehicle_records.csv",
                mime="text/csv"
            )

        else:

            st.info("No database records available.")

    except Exception as error:

        st.error("Unable to load database records.")
        st.code(str(error))
