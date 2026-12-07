import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# Page configuration
st.set_page_config(page_title="Procrastination Lab", page_icon="⏳", layout="wide")

st.title("⏳ Procrastination Lab: Study, Scroll or Sleep?")
st.markdown("This interactive product analyzes student time management and allows you to run a live **'What-If' experiment**.")

# Sidebar - Student data input
st.sidebar.header("🧪 Join the Experiment")
student_name = st.sidebar.text_input("What is your name?", value="Aisha")
daily_limit = st.sidebar.slider("Daily social media limit (hours)", 0.5, 8.0, 2.5, 0.5)

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
default_social = [3.0, 4.0, 2.0, 5.0, 3.0, 4.0, 5.0]
default_study = [4.0, 3.0, 5.0, 2.0, 4.0, 3.0, 2.0]

st.sidebar.subheader("Enter your weekly hours:")
social_hours = []
study_hours = []

for i, day in enumerate(days):
    col1, col2 = st.sidebar.columns(2)
    with col1:
        soc = st.number_input(f"{day[:3]} - Social", 0.0, 16.0, default_social[i], 0.5, key=f"soc_{i}")
    with col2:
        std = st.number_input(f"{day[:3]} - Study", 0.0, 16.0, default_study[i], 0.5, key=f"std_{i}")
    social_hours.append(soc)
    study_hours.append(std)

# Core calculations
total_social = sum(social_hours)
total_study = sum(study_hours)
procrastination_index = (total_social / (total_social + total_study) * 100) if (total_social + total_study) > 0 else 0
days_over_limit = sum(1 for h in social_hours if h > daily_limit)

# Display Results (Metrics)
st.subheader(f"📊 Analysis Results for {student_name}")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Social Media (weekly)", f"{total_social} hrs", delta=f"{days_over_limit} days over limit", delta_color="inverse")
m2.metric("Study Time (weekly)", f"{total_study} hrs")
m3.metric("Procrastination Index", f"{procrastination_index:.1f}%")
m4.metric("Yearly Social Media Time", f"{int(total_social * 52)} hrs (~{int((total_social * 52)/24)} days)")

# Procrastination level evaluation
if procrastination_index > 55:
    st.error("🚨 **High Procrastination Level!** You spend significantly more time scrolling than studying.")
elif procrastination_index > 35:
    st.warning("⚠️ **Moderate Level.** You have a decent balance, but there is room to improve your focus.")
else:
    st.success("✅ **Low Procrastination!** You manage your time very effectively.")

# Chart and "What-If" Simulator
col_left, col_right = st.columns([1.2, 1])

with col_left:
    st.subheader("📈 Weekly Comparison Chart")
    df = pd.DataFrame({
        "Day": days,
        "Social Media": social_hours,
        "Study": study_hours
    })
    fig, ax = plt.subplots(figsize=(7, 4))
    df.plot(x="Day", y=["Social Media", "Study"], kind="bar", ax=ax, color=["#FF6B6B", "#4ECDC4"])
    plt.ylabel("Hours")
    plt.xticks(rotation=30)
    plt.tight_layout()
    st.pyplot(fig)

with col_right:
    st.subheader("🔮 'Reclaim Your Time' Experiment")
    reduce_mins = st.slider("How many minutes per day should we cut from social media?", 15, 180, 45, 15)
    saved_weekly = sum(min(reduce_mins / 60, h) for h in social_hours)
    saved_yearly = saved_weekly * 52
    
    st.info(f"""
    If you save just **{reduce_mins} minutes** a day:
    * You will free up **{saved_weekly:.1f} hours** per week;
    * You will save **{saved_yearly:.0f} hours** in 1 year;
    * In that time, you could read about **{int(saved_yearly / 15)} books** or learn a new programming language!
    """)

    # Save to shared database button
    if st.button("💾 Add Result to Class Statistics"):
        file_exists = os.path.isfile("experiment_results.csv")
        new_row = pd.DataFrame([{
            "Name": student_name,
            "Social_hrs": total_social,
            "Study_hrs": total_study,
            "Index_%": round(procrastination_index, 1)
        }])
        new_row.to_csv("experiment_results.csv", mode="a", header=not file_exists, index=False, encoding="utf-8-sig")
        st.toast("Data saved successfully!")

# Leaderboard / Statistics of all participants
if os.path.isfile("experiment_results.csv"):
    st.divider()
    st.subheader("🏆 Live Experiment Participants Statistics")
    all_data = pd.read_csv("experiment_results.csv")
    st.dataframe(all_data, use_container_width=True)