import streamlit as st


def footer_credit(text_color):
    st.markdown(
        f"""
        <div style="margin-top:2rem; display:flex; gap:6px; justify-content:center; align-items:center;">
            <p style="font-weight:bold; color:{text_color}; margin:0;">Created by</p>
            <p style="font-weight:900; margin:0; background:linear-gradient(90deg,#5865F2,#EB459E); -webkit-background-clip:text; color:transparent;">
                Gaurav Verma
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def footer_home():
    footer_credit("white")


def footer_dashboard():
    footer_credit("black")
