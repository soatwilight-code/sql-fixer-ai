
import streamlit as st

st.set_page_config(
    page_title="QQQ",
    page_icon="🐣",
    layout="centered"
)

st.title("🐣 QQQ")
st.subheader("SQL FIXER AI")

st.write(
    "SQL 초보자를 위한 AI 오류 진단 및 학습 도우미"
)

st.divider()

sql_code = st.text_area(
    "SQL 코드를 입력해 주세요",
    placeholder="SELECT * FROM Students;",
    height=200
)

if st.button("🔍 오류 검사하기"):
    if sql_code.strip():
        st.info("SQL 오류 검사 기능을 준비하고 있어요!")
    else:
        st.warning("SQL 코드를 먼저 입력해 주세요.")
