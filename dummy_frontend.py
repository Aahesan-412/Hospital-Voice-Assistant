## Step 5 : Streamlit dashboard app for testing

import datetime as dt
import requests
import streamlit as st

st.title("Mumbai Hospital Appointment Booking Portal")
base_url = st.text_input("Backend URL", " https://young-zoos-sniff.loca.lt").rstrip("/")

patient_name = st.text_input("Patient Name")
reason = st.text_input("Reason")
start_date = st.date_input("Date", value=dt.date.today() + dt.timedelta(days=1))

# Creates half-hour choices from 9 AM to 5 PM
time_choices = [dt.time(h, m) for h in range(9, 18) for m in (0, 30)]

# Shows choices as dropdown with AM/PM format
start_time = st.selectbox(
    "Time", time_choices, format_func=lambda t: t.strftime("%I:%M %p")
)


if st.button("Schedule"):
    start_dt = dt.datetime.combine(start_date, start_time)
    payload = {
        "patient_name": patient_name.strip(),
        "reason": reason.strip() or None,
        "start_time": start_dt.isoformat(),
    }
    try:
        resp = requests.post(
            f"{base_url}/schedule_appointment/", json=payload, timeout=10
        )
        resp.raise_for_status()
        st.success("Scheduled Successfully!")
        # AI Voice text box (st.info) yahan se hata diya gaya hai
    except requests.RequestException as exc:
        st.error(f"Scheduled Failed: {exc}")


st.divider()
st.subheader("Cancel")

cancel_name = st.text_input("Patient Name to Cancel", key="cancel_name")
cancel_date = st.date_input(
    "Date to Cancel", key="cancel_date", value=dt.date.today()
)

if st.button("Cancel Appointment"):
    payload = {"patient_name": cancel_name.strip(), "date": cancel_date.isoformat()}
    try:
        resp = requests.post(
            f"{base_url}/cancel_appointment/", json=payload, timeout=10
        )
        resp.raise_for_status()
        data = resp.json() if resp.content else {}

        if "error" in data:
            st.warning(data["error"])
        else:
            st.success(f"Canceled: {data.get('canceled_count', 0)}")
       
    except requests.RequestException as exc:
        st.error(f"Cancel Failed: {exc}")


st.divider()
st.subheader("Check Appointments")

appointments_date = st.date_input(
    "Date of check Appointments", key="check_appointment_date", value=dt.date.today()
)
if st.button("Check appointments"):
    try:
        params = {"date": appointments_date.isoformat()}
        resp = requests.get(
            f"{base_url}/list_appointment/", params=params, timeout=10
        )
        resp.raise_for_status()
        data = resp.json()

        appointments_list = data.get("appointments", [])

        if appointments_list:
            st.dataframe(
                appointments_list, use_container_width=True, hide_index=True
            )
        else:
            st.write("No active appointments found for this date.")
        # AI Voice text box (st.info) yahan se hata diya gaya hai
    except requests.RequestException as exc:
        st.warning(f"Could not load Appointments : {exc}")
