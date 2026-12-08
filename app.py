import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import time
import os

# Page configuration
st.set_page_config(page_title="Procrastination Lab & YPT Timer", page_icon="⏳", layout="wide")

st.title("⏳ Procrastination Lab: Study, Scroll or Sleep?")
st.markdown("Analyze your screen time habits and use the built-in **YPT Focus Timer** to study together.")

# Sidebar - Student profile
st.sidebar.header("👤 Student Profile")
student_name = st.sidebar.text_input("Your Name", value="Aisha")

# Create two main tabs
tab1, tab2 = st.tabs(["📊 Procrastination Analysis", "⏱️ YPT Focus Timer"])

# ==========================================
# TAB 1: PROCRASTINATION ANALYSIS
# ==========================================
with tab1:
    st.sidebar.divider()
    st.sidebar.header("🧪 Weekly Screen Time")
    daily_limit = st.sidebar.slider("Daily social media limit (hours)", 0.5, 8.0, 2.5, 0.5)

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    default_social = [3.0, 4.0, 2.0, 5.0, 3.0, 4.0, 5.0]
    default_study = [4.0, 3.0, 5.0, 2.0, 4.0, 3.0, 2.0]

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

    total_social = sum(social_hours)
    total_study = sum(study_hours)
    procrastination_index = (total_social / (total_social + total_study) * 100) if (total_social + total_study) > 0 else 0
    days_over_limit = sum(1 for h in social_hours if h > daily_limit)

    st.subheader(f"📊 Analysis Results for {student_name}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Social Media (weekly)", f"{total_social} hrs", delta=f"{days_over_limit} days over limit", delta_color="inverse")
    m2.metric("Study Time (weekly)", f"{total_study} hrs")
    m3.metric("Procrastination Index", f"{procrastination_index:.1f}%")
    m4.metric("Yearly Social Media Time", f"{int(total_social * 52)} hrs (~{int((total_social * 52)/24)} days)")

    if procrastination_index > 55:
        st.error("🚨 **High Procrastination Level!** Switch to the **YPT Focus Timer** tab to start a study session.")
    elif procrastination_index > 35:
        st.warning("⚠️ **Moderate Level.** Decent balance, but you can boost your focus using the timer.")
    else:
        st.success("✅ **Low Procrastination!** You manage your time effectively.")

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
        * In that time, you could read about **{int(saved_yearly / 15)} books** or learn a new skill!
        """)

        if st.button("💾 Save Analysis to Class Statistics"):
            file_exists = os.path.isfile("experiment_results.csv")
            new_row = pd.DataFrame([{
                "Name": student_name,
                "Social_hrs": total_social,
                "Study_hrs": total_study,
                "Index_%": round(procrastination_index, 1)
            }])
            new_row.to_csv("experiment_results.csv", mode="a", header=not file_exists, index=False, encoding="utf-8-sig")
            st.toast("Analysis saved!")

    if os.path.isfile("experiment_results.csv"):
        st.divider()
        st.subheader("🏆 Class Procrastination Statistics")
        all_data = pd.read_csv("experiment_results.csv")
        st.dataframe(all_data, use_container_width=True)

# ==========================================
# TAB 2: YPT FOCUS TIMER & STUDY GROUP
# ==========================================
with tab2:
    st.subheader(f"⏱️ YPT Focus Session — {student_name}")
    st.markdown("Select a subject, start the live timer, and log your focus session to the class leaderboard.")

    if "is_running" not in st.session_state:
        st.session_state.is_running = False
    if "start_time" not in st.session_state:
        st.session_state.start_time = 0.0
    if "elapsed_seconds" not in st.session_state:
        st.session_state.elapsed_seconds = 0

    col_t1, col_t2 = st.columns([1, 1.2])

    with col_t1:
        subject = st.selectbox(
            "📚 Choose Subject:",
            ["Mathematics", "English", "Physics / Chemistry", "Computer Science", "History", "Reading / Homework"]
        )
        
        b1, b2, b3 = st.columns(3)
        if b1.button("▶️ Start", use_container_width=True, disabled=st.session_state.is_running):
            st.session_state.is_running = True
            st.session_state.start_time = time.time() - st.session_state.elapsed_seconds
            st.rerun()

        if b2.button("⏸️ Pause", use_container_width=True, disabled=not st.session_state.is_running):
            st.session_state.is_running = False
            st.session_state.elapsed_seconds = int(time.time() - st.session_state.start_time)
            st.rerun()

        if b3.button("🔄 Reset", use_container_width=True):
            st.session_state.is_running = False
            st.session_state.elapsed_seconds = 0
            st.rerun()

        # Timer display placeholder
        timer_display = st.empty()

        # Save session button
        if st.session_state.elapsed_seconds > 0 and not st.session_state.is_running:
            mins_studied = round(st.session_state.elapsed_seconds / 60, 1)
            if st.button(f"📥 Log {mins_studied} min ({st.session_state.elapsed_seconds} sec) to Leaderboard", type="primary"):
                ypt_exists = os.path.isfile("ypt_sessions.csv")
                session_row = pd.DataFrame([{
                    "Student": student_name,
                    "Subject": subject,
                    "Seconds": st.session_state.elapsed_seconds,
                    "Minutes": mins_studied
                }])
                session_row.to_csv("ypt_sessions.csv", mode="a", header=not ypt_exists, index=False, encoding="utf-8-sig")
                st.session_state.elapsed_seconds = 0
                st.success("Session recorded to the study group!")
                st.rerun()

    with col_t2:
        st.subheader("🔥 Live Study Group Leaderboard")
        if os.path.isfile("ypt_sessions.csv"):
            ypt_df = pd.read_csv("ypt_sessions.csv")
            
            # Group by student for ranking
            leaderboard = ypt_df.groupby("Student", as_index=False)["Minutes"].sum().sort_values(by="Minutes", ascending=False)
            leaderboard.insert(0, "Rank", [f"#{i+1}" for i in range(len(leaderboard))])
            st.dataframe(leaderboard, use_container_width=True, hide_index=True)

            with st.expander("📋 View Recent Study Logs"):
                st.dataframe(ypt_df.tail(10), use_container_width=True, hide_index=True)
        else:
            st.info("No study sessions logged yet. Start the timer and be the first on the leaderboard!")

    # Live ticking loop when timer is running
    if st.session_state.is_running:
        st.warning("📵 Focus Mode Active! Keep this tab open and stay away from social media.")
        while st.session_state.is_running:
            current_elapsed = int(time.time() - st.session_state.start_time)
            st.session_state.elapsed_seconds = current_elapsed
            hrs, rem = divmod(current_elapsed, 3600)
            mins, secs = divmod(rem, 60)
            timer_display.markdown(f"<h1 style='text-align: center; color: #4ECDC4; font-size: 64px;'>{hrs:02d}:{mins:02d}:{secs:02d}</h1>", unsafe_allow_html=True)
            time.sleep(1)
    else:
        hrs, rem = divmod(st.session_state.elapsed_seconds, 3600)
        mins, secs = divmod(rem, 60)
        timer_display.markdown(f"<h1 style='text-align: center; font-size: 64px;'>{hrs:02d}:{mins:02d}:{secs:02d}</h1>", unsafe_allow_html=True)
