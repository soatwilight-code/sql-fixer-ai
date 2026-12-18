
import re
import streamlit as st
import sqlfluff


# ==========================================
# 1. 페이지 설정
# ==========================================

st.set_page_config(
    page_title="QQQ | SQL FIXER",
    page_icon="🐣",
    layout="wide"
)


# ==========================================
# 2. CSS 디자인
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Pretendard:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Pretendard', sans-serif;
}

.stApp {
    background-color: #F5F7FB;
}

.block-container {
    padding-top: 2rem;
    max-width: 1150px;
}

.main-title {
    color: #172B4D;
    font-size: 42px;
    font-weight: 800;
    letter-spacing: -1.5px;
}

.sub-title {
    color: #64748B;
    font-size: 16px;
    margin-bottom: 25px;
}

.section-title {
    color: #172B4D;
    font-size: 23px;
    font-weight: 700;
    margin-top: 20px;
}

.info-box {
    background-color: white;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 15px;
}

div.stButton > button {
    background-color: #172B4D;
    color: white;
    border-radius: 9px;
    border: none;
    font-weight: 600;
    min-height: 45px;
}

div.stButton > button:hover {
    background-color: #29466F;
    color: white;
}

div[data-testid="stTextArea"] textarea {
    background-color: white;
    border-radius: 10px;
    border: 1px solid #CBD5E1;
    font-family: Consolas, monospace;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. SQL 학습 데이터
# ==========================================

LESSONS = {
    "SELECT": {
        "description": "테이블에서 조회하고 싶은 데이터를 선택하는 명령어",
        "syntax": "SELECT 컬럼명 FROM 테이블명;",
        "example": "SELECT name, age FROM student;",
        "tip": "*를 사용하면 모든 컬럼을 조회할 수 있어요."
    },
    "FROM": {
        "description": "데이터를 가져올 테이블을 지정하는 명령어",
        "syntax": "SELECT 컬럼명 FROM 테이블명;",
        "example": "SELECT * FROM student;",
        "tip": "FROM 뒤에 데이터를 가져올 테이블명을 작성해요."
    },
    "WHERE": {
        "description": "특정 조건에 맞는 데이터만 조회하는 명령어",
        "syntax": "SELECT * FROM student WHERE age >= 20;",
        "example": "SELECT * FROM student WHERE age >= 20;",
        "tip": "조건에 맞는 데이터만 조회할 때 사용해요."
    },
    "GROUP BY": {
        "description": "같은 값을 가진 데이터끼리 그룹으로 묶는 명령어",
        "syntax": "SELECT department FROM student GROUP BY department;",
        "example": "SELECT department, COUNT(*) FROM student GROUP BY department;",
        "tip": "COUNT, SUM, AVG 등의 집계 함수와 자주 사용해요."
    },
    "ORDER BY": {
        "description": "조회 결과를 특정 기준으로 정렬하는 명령어",
        "syntax": "SELECT * FROM student ORDER BY age DESC;",
        "example": "SELECT * FROM student ORDER BY age ASC;",
        "tip": "ASC는 오름차순, DESC는 내림차순이에요."
    },
    "JOIN": {
        "description": "두 개 이상의 테이블을 연결하는 명령어",
        "syntax": "SELECT * FROM A INNER JOIN B ON A.id = B.id;",
        "example": "SELECT * FROM student INNER JOIN department ON student.dept_id = department.id;",
        "tip": "공통된 컬럼을 기준으로 테이블을 연결해요."
    },
    "INSERT": {
        "description": "테이블에 새로운 데이터를 추가하는 명령어",
        "syntax": "INSERT INTO student (name, age) VALUES ('Kim', 20);",
        "example": "INSERT INTO student (name, age) VALUES ('Kim', 20);",
        "tip": "VALUES 뒤에 삽입할 값을 작성해요."
    },
    "UPDATE": {
        "description": "기존 테이블의 데이터를 수정하는 명령어",
        "syntax": "UPDATE student SET age = 21 WHERE id = 1;",
        "example": "UPDATE student SET age = 21 WHERE id = 1;",
        "tip": "WHERE를 생략하면 모든 행이 수정될 수 있어요."
    },
    "DELETE": {
        "description": "테이블의 데이터를 삭제하는 명령어",
        "syntax": "DELETE FROM student WHERE id = 1;",
        "example": "DELETE FROM student WHERE id = 1;",
        "tip": "WHERE를 생략하면 모든 행이 삭제될 수 있어요."
    },
    "PIVOT": {
        "description": "행 데이터를 열 형태로 변환하는 연산자",
        "syntax": "SELECT * FROM table_name PIVOT (...);",
        "example": "SELECT * FROM sales PIVOT (SUM(amount) FOR year IN ([2024], [2025])) AS p;",
        "tip": "SQL Server에서 행과 열의 형태를 바꿀 때 사용해요."
    },
    "UNPIVOT": {
        "description": "열 데이터를 행 형태로 변환하는 연산자",
        "syntax": "SELECT * FROM table_name UNPIVOT (...);",
        "example": "SELECT * FROM sales UNPIVOT (amount FOR year IN ([2024], [2025])) AS u;",
        "tip": "PIVOT과 반대되는 개념이에요."
    },
    "PARTITION BY": {
        "description": "윈도우 함수에서 데이터를 그룹별로 나누는 구문",
        "syntax": "OVER (PARTITION BY department)",
        "example": "SELECT name, RANK() OVER (PARTITION BY department ORDER BY score DESC) FROM student;",
        "tip": "GROUP BY와 달리 행을 합치지 않아요."
    },
    "ROW_NUMBER": {
        "description": "각 행에 순번을 부여하는 윈도우 함수",
        "syntax": "ROW_NUMBER() OVER (ORDER BY age)",
        "example": "SELECT ROW_NUMBER() OVER (ORDER BY age) FROM student;",
        "tip": "각 행에 서로 다른 순번을 부여해요."
    },
    "RANK": {
        "description": "순위를 부여하는 윈도우 함수",
        "syntax": "RANK() OVER (ORDER BY score DESC)",
        "example": "SELECT RANK() OVER (ORDER BY score DESC) FROM student;",
        "tip": "동점자가 있으면 다음 순위를 건너뛰어요."
    },
    "DENSE_RANK": {
        "description": "중간 순위를 건너뛰지 않고 순위를 부여하는 함수",
        "syntax": "DENSE_RANK() OVER (ORDER BY score DESC)",
        "example": "SELECT DENSE_RANK() OVER (ORDER BY score DESC) FROM student;",
        "tip": "RANK와 달리 동점자 다음 순위를 건너뛰지 않아요."
    }
}


# ==========================================
# 4. SQL 예제 데이터
# ==========================================

SQL_EXAMPLES = {
    "기본 SELECT": "SELECT * FROM student;",

    "컬럼 지정 조회": "SELECT name, age FROM student;",

    "조건 검색": "SELECT * FROM student WHERE age >= 20;",

    "정렬하기": "SELECT * FROM student ORDER BY age DESC;",

    "그룹화": "SELECT department, COUNT(*) FROM student GROUP BY department;",

    "테이블 조인": """
SELECT student.name, department.dept_name
FROM student
INNER JOIN department
ON student.dept_id = department.id;
""",

    "데이터 추가": """
INSERT INTO student (name, age)
VALUES ('Kim', 20);
""",

    "데이터 수정": """
UPDATE student
SET age = 21
WHERE id = 1;
""",

    "데이터 삭제": """
DELETE FROM student
WHERE id = 1;
"""
}


# ==========================================
# 5. 세션 상태 초기화
# ==========================================

if "sql_input" not in st.session_state:
    st.session_state["sql_input"] = ""


# ==========================================
# 6. 예제 불러오기 콜백
# ==========================================

def load_example():

    selected = st.session_state.get(
        "selected_example",
        "기본 SELECT"
    )

    st.session_state["sql_input"] = SQL_EXAMPLES[selected]


# ==========================================
# 7. SQL 입력창 초기화 콜백
# ==========================================

def clear_sql():

    st.session_state["sql_input"] = ""


# ==========================================
# 8. 문자열 및 주석 마스킹
# ==========================================

def mask_comments_and_strings(sql):

    pattern = re.compile(
        r"'(?:''|[^'])*'"
        r'|"(?:\"\"|[^"])*"'
        r"|\[[^\]]*\]"
        r"|--[^\n]*"
        r"|/\*[\s\S]*?\*/"
    )

    return pattern.sub(
        lambda m: re.sub(r"[^\n]", " ", m.group()),
        sql
    )


# ==========================================
# 9. FROM 뒤 테이블명 및 별칭 검사
# ==========================================

def check_from_table(after_from):

    identifier = (
        r"(?:\[[^\]]+\]|"
        r"[A-Za-z가-힣_][A-Za-z가-힣0-9_$#]*)"
    )

    table_pattern = re.compile(
        r"\s*(" + identifier +
        r"(?:\s*\.\s*" + identifier + r")*)"
    )

    table_match = table_pattern.match(after_from)

    if not table_match:
        return {
            "type": "missing_table",
            "wrong": ""
        }

    rest = after_from[table_match.end():].strip()

    if not rest or rest == ";":
        return None

    clause_pattern = re.compile(
        r"^(?:WHERE|INNER|LEFT|RIGHT|FULL|CROSS|"
        r"JOIN|GROUP|ORDER|HAVING|UNION|EXCEPT|"
        r"INTERSECT|OPTION|PIVOT|UNPIVOT|ON|FOR)\b"
        r"|^;",
        re.IGNORECASE
    )

    if clause_pattern.match(rest):
        return None

    alias_pattern = re.compile(
        r"^(?:AS\s+)?"
        r"(?:\[[^\]]+\]|[A-Za-z가-힣_][A-Za-z가-힣0-9_$#]*)",
        re.IGNORECASE
    )

    alias_match = alias_pattern.match(rest)

    if not alias_match:
        return {
            "type": "invalid_table_name",
            "wrong": rest.split()[0]
        }

    remainder = rest[alias_match.end():].strip()

    if not remainder or remainder == ";":
        return None

    valid_after_alias = re.match(
        r"^(?:WHERE|INNER|LEFT|RIGHT|FULL|CROSS|"
        r"JOIN|GROUP|ORDER|HAVING|UNION|EXCEPT|"
        r"INTERSECT|OPTION|PIVOT|UNPIVOT|ON)\b",
        remainder,
        re.IGNORECASE
    )

    if valid_after_alias:
        return None

    return {
        "type": "invalid_table_name",
        "wrong": remainder.split()[0]
    }


# ==========================================
# 10. SELECT의 FROM 오타 검사
# ==========================================

def find_keyword_typos(sql):

    masked = mask_comments_and_strings(sql)
    results = []

    statements = re.finditer(
        r"[^;]+;?",
        masked,
        re.DOTALL
    )

    identifier = r"[^\W\d]\w*"

    for statement_match in statements:

        statement = statement_match.group()

        select_match = re.search(
            r"\bSELECT\b",
            statement,
            re.IGNORECASE
        )

        if not select_match:
            continue

        after_select = statement[select_match.end():]

        base_position = (
            statement_match.start() + select_match.end()
        )

        from_match = re.search(
            r"\bFROM\b",
            after_select,
            re.IGNORECASE
        )

        if from_match:

            after_from = after_select[from_match.end():]

            table_error = check_from_table(after_from)

            if table_error:

                results.append({
                    "type": table_error["type"],
                    "position": base_position + from_match.end(),
                    "wrong": table_error["wrong"]
                })

            continue

        leading = re.match(
            r"\s*(?:DISTINCT\s+)?",
            after_select,
            re.IGNORECASE
        )

        content = after_select[leading.end():]

        content_position = (
            base_position + leading.end()
        )

        star_pattern = re.match(
            r"\s*\*\s+(" + identifier + r")\s+(" + identifier + r")",
            content
        )

        if star_pattern:

            results.append({
                "type": "wrong_from",
                "position": content_position + star_pattern.start(1),
                "wrong": star_pattern.group(1)
            })

            continue

        columns_pattern = re.match(
            r"\s*((?:" + identifier +
            r"\s*,\s*)+" + identifier +
            r")\s+(" + identifier +
            r")\s+(" + identifier + r")",
            content
        )

        if columns_pattern:

            results.append({
                "type": "wrong_from",
                "position": content_position + columns_pattern.start(2),
                "wrong": columns_pattern.group(2)
            })

    return results


# ==========================================
# 11. FROM 오타 자동 수정
# ==========================================

def apply_keyword_corrections(sql, findings):

    corrected_sql = sql

    wrong_from_findings = [
        item for item in findings
        if item["type"] == "wrong_from"
    ]

    for item in sorted(
        wrong_from_findings,
        key=lambda x: x["position"],
        reverse=True
    ):

        start = item["position"]
        end = start + len(item["wrong"])

        corrected_sql = (
            corrected_sql[:start]
            + "FROM"
            + corrected_sql[end:]
        )

    return corrected_sql


# ==========================================
# 12. SQL 입력 여부 검사
# ==========================================

def is_sql_input(sql):

    sql_keywords = [
        "SELECT", "INSERT", "UPDATE",
        "DELETE", "CREATE", "ALTER",
        "DROP", "WITH", "EXEC",
        "DECLARE", "MERGE"
    ]

    upper_sql = sql.upper()

    return any(
        re.search(
            r"\b" + keyword + r"\b",
            upper_sql
        )
        for keyword in sql_keywords
    )


# ==========================================
# 13. SQL 문법 검사
# ==========================================

def check_sql(sql):

    findings = find_keyword_typos(sql)

    try:

        lint_results = sqlfluff.lint(
            sql,
            dialect="tsql"
        )

        parse_errors = [
            item for item in lint_results
            if item.get("code", "").startswith("PRS")
        ]

    except Exception as e:

        parse_errors = [{
            "description": str(e)
        }]

    return findings, parse_errors


# ==========================================
# 14. 상단 헤더
# ==========================================

st.markdown(
    '<div class="main-title">🐣 QQQ</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">SQL FIXER · SQL 문법 검사 및 학습 도우미</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# 15. SQL 입력 영역
# ==========================================

st.markdown(
    '<div class="section-title">SQL 문법 검사</div>',
    unsafe_allow_html=True
)

st.write(
    "작성한 SQL 코드를 입력하면 문법 오류를 확인할 수 있어요."
)

sql_code = st.text_area(
    "SQL 코드 입력",
    key="sql_input",
    height=230,
    placeholder="예시: SELECT * FROM student;"
)

col1, col2 = st.columns(2)

with col1:

    check_button = st.button(
        "🔍 SQL 오류 검사",
        use_container_width=True,
        key="check_sql_button"
    )

with col2:

    st.button(
        "초기화",
        use_container_width=True,
        key="clear_sql_button",
        on_click=clear_sql
    )


# ==========================================
# 16. 검사 결과
# ==========================================

if check_button:

    if not sql_code.strip():

        st.warning("SQL 코드를 입력해 주세요.")

    elif not is_sql_input(sql_code):

        st.error(
            "SQL 문장을 인식하지 못했어요. "
            "SELECT, INSERT 등의 SQL 명령어를 확인해 주세요."
        )

    else:

        findings, parse_errors = check_sql(sql_code)

        if findings:

            st.error("SQL 문법 오류가 발견되었어요.")

            for finding in findings:

                if finding["type"] == "wrong_from":

                    st.markdown(
                        f"""
                        **잘못 입력한 키워드:** `{finding['wrong']}`

                        **수정 방법:** `{finding['wrong']}` 대신 `FROM`을 입력해 주세요.
                        """
                    )

                elif finding["type"] == "invalid_table_name":

                    st.markdown(
                        f"""
                        **테이블명 뒤의 추가 입력을 확인해 주세요:** `{finding['wrong']}`

                        별칭을 사용할 때는 테이블명 뒤에 별칭 하나를 작성해 주세요.
                        """
                    )

                elif finding["type"] == "missing_table":

                    st.markdown(
                        """
                        **테이블 이름이 누락되었어요.**

                        FROM 뒤에 조회할 테이블 이름을 작성해 주세요.
                        """
                    )

            corrected = apply_keyword_corrections(
                sql_code,
                findings
            )

            if corrected != sql_code:

                st.markdown("### 수정 예시")

                st.code(
                    corrected,
                    language="sql"
                )

        elif parse_errors:

            st.error(
                "SQL 문장의 구조에서 문법 오류가 발견되었어요."
            )

            for error in parse_errors:

                st.write(
                    "- " + error.get(
                        "description",
                        "문법 오류"
                    )
                )

        else:

            st.success(
                "문장 구조에서 문법 오류를 찾지 못했어요! 🎉"
            )

            st.caption(
                "이 검사는 SQL 문법의 일부를 확인하는 도구이며, "
                "실제 데이터베이스 실행 결과까지 보장하지는 않아요."
            )


# ==========================================
# 17. SQL 학습 영역
# ==========================================

st.divider()

st.markdown(
    '<div class="section-title">📚 SQL 학습실</div>',
    unsafe_allow_html=True
)

st.write(
    "SQL 명령어를 선택하고 사용법과 예제를 확인해 보세요."
)

selected_lesson = st.selectbox(
    "학습할 SQL 명령어",
    list(LESSONS.keys()),
    key="selected_lesson"
)

lesson = LESSONS[selected_lesson]

st.markdown(
    f"""
    <div class="info-box">
        <h3 style="color:#172B4D;">{selected_lesson}</h3>
        <p>{lesson['description']}</p>
        <hr>
        <b>기본 문법</b>
        <p><code>{lesson['syntax']}</code></p>
        <b>사용 예시</b>
        <p><code>{lesson['example']}</code></p>
        <b>기억할 점</b>
        <p>{lesson['tip']}</p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==========================================
# 18. SQL 예제 연습
# ==========================================

st.divider()

st.markdown(
    '<div class="section-title">💻 SQL 예제 연습</div>',
    unsafe_allow_html=True
)

st.write(
    "예제를 선택하면 SQL 코드와 내용을 미리 확인할 수 있어요."
)

selected_example = st.selectbox(
    "SQL 예제 선택",
    list(SQL_EXAMPLES.keys()),
    key="selected_example"
)

# 선택한 예제 코드 미리보기
st.markdown("### 선택한 SQL 예제")

st.code(
    SQL_EXAMPLES[selected_example],
    language="sql"
)

# 선택한 예제를 입력창으로 불러오기
st.button(
    "예제 코드 불러오기",
    use_container_width=True,
    key="load_example_button",
    on_click=load_example
)


# ==========================================
# 19. 하단
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; padding:20px; color:#64748B;">
        <b style="color:#172B4D;">QQQ · Query Quest Qube</b>
        <p>SQL을 처음 배우는 사람들을 위한 문법 검사 및 학습 도우미</p>
    </div>
    """,
    unsafe_allow_html=True
)
