

import streamlit as st
import sqlfluff

# --------------------------------
# 기본 화면 설정
# --------------------------------

st.set_page_config(
    page_title="QQQ",
    page_icon="🐣",
    layout="centered"
)

st.title("🐣 QQQ")
st.subheader("SQL FIXER AI")
st.write("SQL 초보자를 위한 AI 오류 진단 및 학습 도우미")

st.divider()

# --------------------------------
# SQL 입력창
# --------------------------------

sql_code = st.text_area(
    "SQL 코드를 입력해 주세요",
    placeholder="SELECT * FROM Students;",
    height=200
)

# --------------------------------
# SQL 오류 검사
# --------------------------------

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
                st.success(
                    "검사 결과: 발견된 문법 및 규칙 위반이 없어요!"
                )

            else:
                st.warning(
                    f"검사 결과: {len(results)}개의 항목을 발견했어요."
                )

                # 한국어 오류 설명 사전
                korean_explanations = {
                    "AM04": (
                        "SELECT 문에서 반환되는 열의 개수를 "
                        "미리 확인하기 어려워요. "
                        "SELECT * 대신 필요한 열 이름을 직접 작성해 보세요."
                    ),

                    "CP02": (
                        "테이블명이나 열 이름의 대소문자 표기가 "
                        "일관되지 않아요. "
                        "대문자 또는 소문자 표기 규칙을 통일해 보세요."
                    ),

                    "LT12": (
                        "SQL 코드 마지막에 줄바꿈이 필요해요. "
                        "코드 마지막에서 Enter를 한 번 눌러 보세요."
                    )
                }

                # 검사 결과 출력
                for error in results:

                    code = error.get(
                        "code",
                        "알 수 없음"
                    )

                    line_no = error.get(
                        "start_line_no",
                        error.get("line_no", "?")
                    )

                    line_pos = error.get(
                        "start_line_pos",
                        error.get("line_pos", "?")
                    )

                    description = korean_explanations.get(
                        code,
                        "이 검사 항목의 한국어 설명은 아직 준비 중이에요. "
                        "오류 코드를 확인해 주세요."
                    )

                    st.divider()

                    st.write(f"📍 오류 위치: {line_no}행 {line_pos}열")

                    st.write(f"🔎 오류 코드: {code}")

                    st.write(f"💡 한국어 설명: {description}")

        except Exception as e:
            st.error(
                f"SQL 검사 중 문제가 발생했어요: {e}"
            )

st.divider()

st.caption(
    "QQQ | SQL FIXER AI - 초보자를 위한 SQL 학습 도우미"
)
