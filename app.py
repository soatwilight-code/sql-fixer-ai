

import streamlit as st
import sqlfluff

st.set_page_config(
    page_title="QQQ",
    page_icon="🐣",
    layout="centered"
)

st.title("🐣 QQQ")
st.subheader("SQL FIXER AI")
st.write("SQL 초보자를 위한 AI 오류 진단 및 학습 도우미")

st.divider()

sql_code = st.text_area(
    "SQL 코드를 입력해 주세요",
    placeholder="SELECT * FROM Students;",
    height=200
)

if st.button("🔍 오류 검사하기"):

    if not sql_code.strip():
        st.warning("SQL 코드를 먼저 입력해 주세요.")

    else:
        try:
            results = sqlfluff.lint(
                sql_code,
                dialect="tsql"
            )

            if not results:
                st.success("검사 결과: 문법 및 규칙 위반을 찾지 못했어요!")

            else:
                st.warning(
                    f"검사 결과: {len(results)}개의 항목을 발견했어요."
                )

                for error in results:
                    line_no = error.get("start_line_no") or "?"
                    line_pos = error.get("start_line_pos") or "?"
                    code = error.get("code", "알 수 없음")
                    description = error.get(
                        "description",
                        "상세 설명이 없습니다."
                    )

                    st.write("---")
                    st.write(f"📍 위치: {line_no}행 {line_pos}열")
                    st.write(f"🔎 오류 코드: {code}")
                    st.write(f"💡 설명: {description}")

        except Exception as e:
            st.error(f"검사 중 문제가 발생했어요: {e}")
