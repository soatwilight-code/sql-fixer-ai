
import re
import difflib
import streamlit as st
import sqlfluff


# ==========================================
# 1. 화면 설정
# ==========================================

st.set_page_config(
    page_title="QQQ - SQL 학습 도우미",
    page_icon="🐣",
    layout="centered"
)

st.title("🐣 QQQ")
st.subheader("SQL FIXER AI")
st.write("SQL 초보자를 위한 오류 진단 및 학습 도우미")
st.caption("SQL Server 2019 · T-SQL 학습용")

st.divider()


# ==========================================
# 2. SQL 키워드 오타 검사
# ==========================================

def mask_comments_and_strings(sql):
    pattern = re.compile(
        r"'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|\[[^\]]*\]|--[^\n]*|/\*[\s\S]*?\*/"
    )

    return pattern.sub(
        lambda m: re.sub(r"[^\n]", " ", m.group()),
        sql
    )


def find_keyword_typos(sql):
    masked = mask_comments_and_strings(sql)
    results = []

    known_typos = {
        "FORM": "FROM",
        "FOM": "FROM",
        "FOOM": "FROM",
        "FRM": "FROM",
        "FRO": "FROM",
        "FRON": "FROM",
    }

    pattern = re.compile(
        r"\bSELECT\b\s+\*\s+([A-Za-z_][A-Za-z0-9_]*)\s+(?=(?:\[|#|[A-Za-z_]))",
        re.IGNORECASE
    )

    for match in pattern.finditer(masked):
        wrong = match.group(1)
        normalized = wrong.upper()

        if normalized == "FROM":
            continue

        correct = known_typos.get(normalized)

        if correct is None:
            ratio = difflib.SequenceMatcher(
                None, normalized, "FROM"
            ).ratio()

            if ratio >= 0.50 and len(normalized) <= 6:
                correct = "FROM"

        if correct:
            pos = match.start(1)

            results.append({
                "wrong": wrong,
                "correct": correct,
                "line": sql.count("\n", 0, pos) + 1,
                "column": pos - sql.rfind("\n", 0, pos),
                "start": pos,
                "end": pos + len(wrong),
            })

    return results


def apply_keyword_corrections(sql, typos):
    corrected = sql

    for typo in sorted(
        typos,
        key=lambda item: item["start"],
        reverse=True
    ):
        corrected = (
            corrected[:typo["start"]]
            + typo["correct"]
            + corrected[typo["end"]:]
        )

    return corrected


# ==========================================
# 3. SQL 입력값 확인
# ==========================================

def is_sql_input(sql):
    masked = mask_comments_and_strings(sql)

    sql_keywords = [
        r"\bSELECT\b",
        r"\bINSERT\b",
        r"\bUPDATE\b",
        r"\bDELETE\b",
        r"\bCREATE\b",
        r"\bALTER\b",
        r"\bDROP\b",
        r"\bEXEC\b",
        r"\bDECLARE\b",
        r"\bWITH\b"
    ]

    return any(
        re.search(keyword, masked, re.IGNORECASE)
        for keyword in sql_keywords
    )


# ==========================================
# 4. SQL 개념 설명 자료
# ==========================================

LESSONS = {
    "SELECT": {
        "title": "SELECT - 데이터를 조회하는 명령어",
        "description": "SELECT는 테이블에서 어떤 열의 데이터를 가져올지 선택하는 명령어예요.",
        "example": "SELECT name, age\nFROM student;",
        "example_explain": "student 테이블에서 name과 age 열의 데이터를 가져와요.",
        "tip": "모든 열을 가져오고 싶다면 SELECT *이라고 작성할 수 있어요."
    },

    "FROM": {
        "title": "FROM - 데이터를 가져올 테이블 지정",
        "description": "FROM은 데이터를 어느 테이블에서 가져올지 알려주는 명령어예요.",
        "example": "SELECT *\nFROM student;",
        "example_explain": "student 테이블의 모든 열과 데이터를 조회해요.",
        "tip": "FROM 뒤에는 조회할 테이블 이름이 들어가요."
    },

    "WHERE": {
        "title": "WHERE - 조건에 맞는 데이터 조회",
        "description": "WHERE는 원하는 조건에 해당하는 데이터만 골라낼 때 사용해요.",
        "example": "SELECT *\nFROM student\nWHERE age >= 20;",
        "example_explain": "student 테이블에서 나이가 20세 이상인 학생만 조회해요.",
        "tip": "WHERE 뒤에는 비교 조건을 작성해요."
    },

    "GROUP BY": {
        "title": "GROUP BY - 같은 데이터끼리 묶기",
        "description": "GROUP BY는 같은 값을 가진 데이터끼리 그룹으로 묶어 계산할 때 사용해요.",
        "example": "SELECT department, COUNT(*)\nFROM student\nGROUP BY department;",
        "example_explain": "학과별 학생 수를 계산해요.",
        "tip": "COUNT, SUM, AVG 같은 집계 함수와 함께 자주 사용해요."
    },

    "ORDER BY": {
        "title": "ORDER BY - 조회 결과 정렬",
        "description": "ORDER BY는 조회 결과를 원하는 순서로 정렬해요.",
        "example": "SELECT *\nFROM student\nORDER BY age DESC;",
        "example_explain": "나이가 많은 학생부터 내림차순으로 보여줘요.",
        "tip": "ASC는 오름차순, DESC는 내림차순이에요."
    },

    "JOIN": {
        "title": "JOIN - 여러 테이블 연결하기",
        "description": "JOIN은 서로 관련 있는 여러 테이블의 데이터를 연결할 때 사용해요.",
        "example": "SELECT student.name, department.dept_name\nFROM student\nINNER JOIN department\nON student.dept_id = department.dept_id;",
        "example_explain": "학생 테이블과 학과 테이블을 학과 번호를 기준으로 연결해요.",
        "tip": "ON 뒤에는 두 테이블을 연결할 조건을 작성해요."
    },

    "INSERT": {
        "title": "INSERT INTO - 새로운 데이터 추가",
        "description": "INSERT INTO는 테이블에 새로운 행을 추가할 때 사용해요.",
        "example": "INSERT INTO student (name, age)\nVALUES ('홍길동', 20);",
        "example_explain": "student 테이블에 홍길동이라는 학생 정보를 추가해요.",
        "tip": "VALUES 뒤에는 추가할 데이터 값을 작성해요."
    },

    "UPDATE": {
        "title": "UPDATE - 기존 데이터 수정",
        "description": "UPDATE는 테이블에 이미 저장된 데이터를 수정해요.",
        "example": "UPDATE student\nSET age = 21\nWHERE name = '홍길동';",
        "example_explain": "홍길동 학생의 나이를 21세로 변경해요.",
        "tip": "WHERE를 빠뜨리면 의도하지 않은 여러 행이 수정될 수 있어요."
    },

    "DELETE": {
        "title": "DELETE - 데이터 삭제",
        "description": "DELETE는 테이블에 저장된 행을 삭제하는 명령어예요.",
        "example": "DELETE FROM student\nWHERE name = '홍길동';",
        "example_explain": "홍길동 학생의 데이터를 삭제해요.",
        "tip": "WHERE가 없으면 테이블의 모든 행이 삭제될 수 있어요."
    },

    "PIVOT": {
        "title": "PIVOT - 행 데이터를 열로 바꾸기",
        "description": "PIVOT은 행으로 나뉘어 있는 데이터를 열 방향으로 바꾸어 정리할 때 사용해요.",
        "example": "SELECT *\nFROM sales\nPIVOT (\n    SUM(amount)\n    FOR year IN ([2025], [2026])\n) AS p;",
        "example_explain": "연도별 매출 데이터를 열 방향으로 정리하는 예시예요.",
        "tip": "PIVOT은 집계 함수와 함께 사용해요."
    },

    "UNPIVOT": {
        "title": "UNPIVOT - 열 데이터를 행으로 바꾸기",
        "description": "UNPIVOT은 여러 열에 나뉜 데이터를 행 형태로 바꾸는 기능이에요.",
        "example": "SELECT product, year, amount\nFROM sales\nUNPIVOT (\n    amount FOR year IN ([2025], [2026])\n) AS u;",
        "example_explain": "연도별로 나뉜 매출 열을 행 형태로 정리해요.",
        "tip": "PIVOT과 반대 방향으로 데이터를 변환해요."
    },

    "PARTITION BY": {
        "title": "PARTITION BY - 그룹별로 나누어 계산",
        "description": "PARTITION BY는 데이터를 그룹별로 나눈 뒤 각 그룹 안에서 순위나 계산을 수행해요.",
        "example": "SELECT name, department,\nROW_NUMBER() OVER (\n    PARTITION BY department\n    ORDER BY age DESC\n) AS ranking\nFROM student;",
        "example_explain": "학과별로 나누고 각 학과 안에서 나이가 많은 순서대로 번호를 매겨요.",
        "tip": "OVER 안에서 ORDER BY와 함께 자주 사용해요."
    },

    "ROW_NUMBER": {
        "title": "ROW_NUMBER - 중복 없는 순번",
        "description": "ROW_NUMBER는 조회 결과에 1부터 시작하는 순번을 매겨요.",
        "example": "SELECT name,\nROW_NUMBER() OVER (ORDER BY age DESC) AS ranking\nFROM student;",
        "example_explain": "나이가 많은 학생부터 1, 2, 3 순서로 번호를 매겨요.",
        "tip": "같은 값이 있어도 서로 다른 순번을 부여해요."
    },

    "RANK": {
        "title": "RANK - 같은 값에 같은 순위",
        "description": "RANK는 같은 값을 가진 데이터에 동일한 순위를 부여해요.",
        "example": "SELECT name,\nRANK() OVER (ORDER BY score DESC) AS ranking\nFROM student;",
        "example_explain": "점수가 같은 학생에게 같은 순위를 부여하고 다음 순위는 건너뛰어요.",
        "tip": "1위가 두 명이면 다음 순위는 3위가 돼요."
    },

    "DENSE_RANK": {
        "title": "DENSE_RANK - 순위를 건너뛰지 않기",
        "description": "DENSE_RANK도 같은 값에 같은 순위를 주지만 다음 순위를 건너뛰지 않아요.",
        "example": "SELECT name,\nDENSE_RANK() OVER (ORDER BY score DESC) AS ranking\nFROM student;",
        "example_explain": "1위가 두 명이어도 다음 순위는 2위가 돼요.",
        "tip": "RANK와 DENSE_RANK의 차이를 기억해 보세요."
    }
}


# ==========================================
# 5. SQL 입력창
# ==========================================

if "sql_input" not in st.session_state:
    st.session_state["sql_input"] = ""

st.subheader("🔍 SQL 오류 검사")

sql_code = st.text_area(
    "SQL 코드를 입력해 주세요.",
    placeholder="SELECT * FROM student;",
    height=200,
    key="sql_input"
)

st.caption("SQL Server 2019의 T-SQL 문법을 기준으로 검사합니다.")


# ==========================================
# 6. 오류 검사
# ==========================================

if st.button("🔍 오류 검사하기", use_container_width=True):

    if not sql_code.strip():

        st.warning("먼저 SQL 코드를 입력해 주세요.")

    elif not is_sql_input(sql_code):

        st.error("SQL 문장을 확인할 수 없어요.")

        st.info(
            "입력한 내용에서 SQL 명령어를 찾지 못했어요. "
            "SQL 문장을 입력해 주세요."
        )

        st.markdown("**입력 예시**")

        st.code(
            "SELECT * FROM student;",
            language="sql"
        )

    else:

        try:
            typos = find_keyword_typos(sql_code)

            lint_results = sqlfluff.lint(
                sql_code,
                dialect="tsql"
            )

            parse_errors = [
                e for e in lint_results
                if e.get("code", "").startswith("PRS")
            ]

            st.divider()
            st.subheader("📋 검사 결과")

            if typos:

                st.error(
                    f"SQL 키워드 오타 {len(typos)}개를 발견했어요."
                )

                corrected_sql = apply_keyword_corrections(
                    sql_code,
                    typos
                )

                for typo in typos:

                    st.markdown(
                        f"### ❌ {typo['wrong']}이(가) 잘못 입력됐어요."
                    )

                    st.write(
                        f"📍 {typo['line']}행 {typo['column']}열"
                    )

                    st.markdown("**왜 오류일까요?**")

                    st.info(
                        f"FROM은 데이터를 가져올 테이블을 알려주는 SQL 명령어예요. "
                        f"하지만 {typo['wrong']}은(는) 이 위치에서 사용할 수 있는 "
                        "올바른 SQL 키워드가 아니에요."
                    )

                    st.markdown("**어떻게 고치면 될까요?**")

                    st.code(
                        f"올바른 키워드: {typo['correct']}",
                        language="sql"
                    )

                    st.markdown("**쉽게 이해하기**")

                    st.write(
                        "SELECT는 데이터를 가져오라는 뜻이고, "
                        "FROM은 어느 테이블에서 가져올지 알려주는 뜻이에요."
                    )

                st.markdown("### ✏️ 수정 제안")

                st.code(
                    corrected_sql,
                    language="sql"
                )

                st.caption(
                    "수정 제안이며 입력한 원본 코드는 변경되지 않아요."
                )

            elif parse_errors:

                st.error(
                    f"SQL 문장 구조 오류를 {len(parse_errors)}개 발견했어요."
                )

                st.markdown("### 💡 쉽게 설명하면")

                st.info(
                    "SQL 명령어의 순서나 문장 구조가 올바르지 않을 수 있어요. "
                    "표시된 위치 주변의 명령어, 쉼표, 괄호를 확인해 보세요."
                )

                for error in parse_errors:

                    st.write(
                        f"📍 {error.get('line_no', '?')}행 "
                        f"{error.get('line_pos', '?')}열"
                    )

            else:

                st.success(
                    "문장 구조에서 문법 오류를 찾지 못했어요!"
                )

                st.info(
                    "예를 들어 SELECT * FROM student; 는 "
                    "모든 열을 조회하는 올바른 SQL 문장이에요."
                )

            # ==================================
            # 7. 입력한 SQL의 개념 학습
            # ==================================

            st.divider()
            st.subheader("📚 입력한 SQL 이해하기")

            masked_sql = mask_comments_and_strings(sql_code)

            found_lessons = []

            patterns = [
                ("SELECT", r"\bSELECT\b"),
                ("FROM", r"\bFROM\b"),
                ("WHERE", r"\bWHERE\b"),
                ("GROUP BY", r"\bGROUP\s+BY\b"),
                ("ORDER BY", r"\bORDER\s+BY\b"),
                ("JOIN", r"\bJOIN\b"),
                ("INSERT", r"\bINSERT\s+INTO\b"),
                ("UPDATE", r"\bUPDATE\b"),
                ("DELETE", r"\bDELETE\b"),
                ("PIVOT", r"\bPIVOT\b"),
                ("UNPIVOT", r"\bUNPIVOT\b"),
                ("PARTITION BY", r"\bPARTITION\s+BY\b"),
                ("ROW_NUMBER", r"\bROW_NUMBER\s*\("),
                ("RANK", r"\bRANK\s*\("),
                ("DENSE_RANK", r"\bDENSE_RANK\s*\(")
            ]

            for name, pattern in patterns:

                if re.search(
                    pattern,
                    masked_sql,
                    re.IGNORECASE
                ):
                    found_lessons.append(name)

            if found_lessons:

                for name in found_lessons:

                    lesson = LESSONS[name]

                    with st.expander(lesson["title"]):

                        st.write(lesson["description"])

                        st.markdown("**예제 코드**")

                        st.code(
                            lesson["example"],
                            language="sql"
                        )

                        st.markdown("**예제를 해석하면?**")

                        st.write(lesson["example_explain"])

                        st.info("💡 " + lesson["tip"])

            else:

                st.write(
                    "아직 설명할 수 있는 SQL 명령어를 찾지 못했어요."
                )

            st.caption(
                "실제 테이블 존재 여부와 데이터 실행 결과는 "
                "SQL Server 연결 후 확인할 수 있어요."
            )

        except Exception as e:

            st.error("검사 중 문제가 발생했어요.")
            st.caption(f"개발자 확인용: {e}")


# ==========================================
# 8. SQL 예제 학습실
# ==========================================

st.divider()

st.title("📖 SQL 예제 학습실")

st.write(
    "SQL 명령어를 선택하고 예제를 보면서 공부해 보세요."
)

st.caption(
    "예제는 SQL Server 2019 T-SQL을 기준으로 작성했어요."
)

category = st.selectbox(
    "공부하고 싶은 SQL 개념을 선택하세요.",
    list(LESSONS.keys())
)

lesson = LESSONS[category]

st.subheader(lesson["title"])

st.write(lesson["description"])

st.markdown("**📝 예제 코드**")

st.code(
    lesson["example"],
    language="sql"
)

st.markdown("**💡 예제 해설**")

st.info(lesson["example_explain"])

st.markdown("**기억하면 좋은 점**")

st.write(lesson["tip"])


# ==========================================
# 9. 예제를 입력창에 전달하는 함수
# ==========================================

def load_example(example):
    st.session_state["sql_input"] = example


st.button(
    "이 예제를 입력창에 넣기",
    on_click=load_example,
    args=(lesson["example"],)
)


# ==========================================
# 10. 마무리
# ==========================================

st.divider()

st.caption(
    "🐣 QQQ | SQL FIXER AI - 초보자를 위한 SQL 학습 도우미"
)
