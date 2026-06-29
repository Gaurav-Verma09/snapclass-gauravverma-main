from datetime import datetime

import pandas as pd
import streamlit as st

from src.components.dialog_attendance_results import show_attendance_result
from src.database.config import supabase
from src.pipelines.voice_pipeline import process_bulk_audio


@st.dialog("Voice Attendance")
def voice_attendance_dialog(selected_subject_id):
    st.write("Record audio of students saying I am present. Then AI will recognize the students.")

    audio_key = f"voice_attendance_audio_{selected_subject_id}"
    audio_bytes_key = f"{audio_key}_bytes"
    audio_data = st.audio_input("Record classroom audio", key=audio_key)

    if audio_data is not None:
        st.session_state[audio_bytes_key] = audio_data.getvalue()
        st.caption("Audio captured. You can analyze it now.")

    if st.button("Analyze Audio", width="stretch", type="primary"):
        audio_bytes = st.session_state.get(audio_bytes_key)
        if not audio_bytes:
            st.warning("Please record audio before analyzing.")
            return

        with st.spinner("Processing Audio Data"):
            enrolled_res = (
                supabase.table("subject_students")
                .select("*, students(*)")
                .eq("subject_id", selected_subject_id)
                .execute()
            )
            enrolled_students = enrolled_res.data or []

            if not enrolled_students:
                st.warning("No students enrolled in this course")
                return

            candidates_dict = {
                student["student_id"]: student["voice_embedding"]
                for node in enrolled_students
                if (student := node.get("students")) and student.get("voice_embedding")
            }
            if not candidates_dict:
                st.error("No enrolled students have a registered voice profile")
                return

            detected_scores = process_bulk_audio(audio_bytes, candidates_dict)

            results = []
            attendance_to_log = []
            current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

            for node in enrolled_students:
                student = node.get("students")
                if not student:
                    continue

                score = detected_scores.get(student["student_id"], 0.0)
                is_present = score > 0

                results.append(
                    {
                        "Name": student["name"],
                        "ID": student["student_id"],
                        "Source": f"{score:.2f}" if is_present else "_",
                        "Status": "Present" if is_present else "Absent",
                    }
                )

                attendance_to_log.append(
                    {
                        "student_id": student["student_id"],
                        "subject_id": selected_subject_id,
                        "timestamp": current_timestamp,
                        "is_present": bool(is_present),
                    }
                )

            st.session_state.voice_attendance_results = (
                pd.DataFrame(results),
                attendance_to_log,
            )

    if st.session_state.get("voice_attendance_results"):
        st.divider()
        df_results, logs = st.session_state.voice_attendance_results
        show_attendance_result(df_results, logs)
