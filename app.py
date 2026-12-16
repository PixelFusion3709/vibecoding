import base64
import copy
import json
import uuid
from datetime import date

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="김중앙 | 진학 포트폴리오",
    page_icon="🎓",
    layout="wide",
)

DEFAULT_DATA = {
    "projects": [
        {
            "id": "p1",
            "title": "중앙고 학교생활 대시보드 & 스터디 플래너",
            "cat": "웹·코딩",
            "summary": "시험 D-Day, 주간 시간표, 뽀모도로 타이머, 과목별 완료율 막대를 한 화면에 통합한 학습 도우미 웹앱",
            "tech": ["HTML5", "CSS3", "JavaScript", "localStorage"],
            "detail": "동기: 시험 기간마다 시간표와 할 일을 여러 앱에서 따로 확인하는 불편함을 해결하고자 제작했습니다. 과정: 기능을 3단계로 분해해 뼈대를 먼저 잡고 localStorage로 새로고침 후에도 데이터가 유지되게 구현했습니다. 배운 점: 브라우저 Application 탭으로 데이터 구조를 검증하는 습관을 길렀습니다.",
            "img": "",
        },
        {
            "id": "p2",
            "title": "Ollama 연동 개인 진학 상담 챗봇 (JSON 파일 기반)",
            "cat": "웹·코딩",
            "summary": "내 성적·희망학과·세특 키워드(JSON)를 바탕으로 맞춤형 세특·면접 조언을 해주는 로컬 AI 웹 상담실",
            "tech": ["Python", "http.server", "JSON", "Ollama 3B"],
            "detail": "동기: 무료 로컬 AI를 내 진로 정보와 연결해 언제든 세특 아이디어를 얻고 싶었습니다. 과정: 무거운 DB 대신 student_profile.json과 counsel_history.json 파일을 읽고 쓰는 파이썬 서버를 구축하고, timeout=180 설정으로 Windows CPU 환경의 안정성을 확보했습니다.",
            "img": "",
        },
        {
            "id": "p3",
            "title": "티처블머신 API 활용 분리수거 이미지 판별기",
            "cat": "교과탐구",
            "summary": "플라스틱·캔·종이 사진을 올리면 학습된 모델 URL을 통해 실시간 판별 확률(%)을 보여주는 AI 비전 웹앱",
            "tech": ["Teachable Machine", "TensorFlow.js", "HTML/JS"],
            "detail": "동기: 교내 분리수거함 오분류 문제를 AI 시각 인식으로 줄여보고자 탐구했습니다. 과정: 클래스별 사진 30장씩을 학습시켜 모델 URL을 연결하고, 웹캠 없는 교실 PC에서도 쓸 수 있게 이미지 파일 업로드 방식으로 개선했습니다.",
            "img": "",
        },
        {
            "id": "p4",
            "title": "학급 공부시간 통계 & Streamlit 데이터 대시보드",
            "cat": "동아리",
            "summary": "과목별 자습 시간을 슬라이더로 기록하고 실시간 막대그래프와 CSV 파일로 내보내는 동아리 공동 도구",
            "tech": ["Python", "Streamlit", "CSV"],
            "detail": "동기: 동아리 부원들의 주간 학습 패턴을 한눈에 비교하기 위해 제작했습니다. 과정: st.session_state로 누적 데이터를 관리하고 st.bar_chart로 시각화해 확률과 통계 수업의 막대그래프 해석과 연결했습니다.",
            "img": "",
        },
    ],
    "books": [
        {
            "id": "b1",
            "title": "소프트웨어 장인",
            "author": "산드로 만쿠소",
            "quote": "프로페셔널은 단순히 동작하는 코드가 아니라, 책임질 수 있는 코드를 만든다.",
            "link": "AI가 짜준 코드를 무조건 믿지 않고 F12 콘솔과 5대 테스트로 직접 검산하는 태도로 연결함.",
        },
        {
            "id": "b2",
            "title": "틀리지 않는 법",
            "author": "조던 엘렌버그",
            "quote": "수학적 사고란 숫자를 계산하는 것이 아니라, 보이지 않는 구조를 꿰뚫어 보는 힘이다.",
            "link": "학습 시간 통계와 티처블머신 예측 확률을 해석하며 표본 편향의 위험성을 탐구함.",
        },
        {
            "id": "b3",
            "title": "AI 시대의 인간",
            "author": "제리 카플란",
            "quote": "인공지능은 도구일 뿐, 어떤 문제를 풀지 결정하는 것은 결국 인간의 질문이다.",
            "link": "Meta Muse와 Ollama 프롬프트를 설계할 때 명확한 제약과 윤리 기준을 세우는 계기가 됨.",
        },
    ],
    "skills": [
        {"id": "sk1", "name": "전공 탐구력 (소프트웨어·AI)", "val": 92},
        {"id": "sk2", "name": "문제해결 & 디버깅", "val": 88},
        {"id": "sk3", "name": "웹·파이썬 구현력", "val": 85},
        {"id": "sk4", "name": "협업 및 피드백 소통", "val": 90},
    ],
    "guestbook": [
        {
            "author": "정보 담당 교사",
            "msg": "CPU 환경의 제약을 스스로 분석하고 해결한 점이 매우 인상적입니다!",
            "date": "2026-12-15",
        },
        {
            "author": "같은 반 짝꿍",
            "msg": "너가 만든 플래너 덕분에 시험 기간 계획 세우기가 훨씬 편해졌어!",
            "date": "2026-12-15",
        },
    ],
}

ACTIVITIES = [
    {
        "시기": "2026.05",
        "활동명": "교내 바이브코딩 해커톤",
        "구분": "교내대회",
        "역할 및 성과": "우수상 · 스터디 플래너 및 진학 챗봇 시연 발표",
    },
    {
        "시기": "2026.07",
        "활동명": "정보·SW 탐구 동아리 부장",
        "구분": "동아리",
        "역할 및 성과": "신입생 대상 HTML/Streamlit 기초 멘토링 4회 운영",
    },
    {
        "시기": "2026.09",
        "활동명": "수학-정보 융합 통계 프로젝트",
        "구분": "교과탐구",
        "역할 및 성과": "학급 자습 시간 데이터 시각화 및 오차 분석 보고서 제출",
    },
    {
        "시기": "2026.11",
        "활동명": "교내 AI 윤리·안전 캠페인",
        "구분": "봉사·자치",
        "역할 및 성과": "개인정보 보호 및 AI 팩트체크 가이드 카드뉴스 제작",
    },
]

QAS = [
    (
        "1. 왜 클라우드 유료 AI 대신 로컬 Ollama(3B) 환경으로 프로젝트를 구현했나요?",
        "학교 실습실 PC의 보안과 비용 제약을 극복하면서도 누구나 무료로 쓸 수 있는 도구를 만들고 싶었습니다. 응답 속도가 느린 CPU 환경의 한계를 '150줄 이내 조각 프롬프트', 'timeout=180', '최근 6턴 컨텍스트 제한' 같은 공학적 최적화로 직접 해결하며 시스템 원리를 깊이 이해할 수 있었습니다.",
    ),
    (
        "2. 진학 상담 챗봇에서 DB 대신 JSON 파일 연동을 선택한 이유는 무엇인가요?",
        "단일 사용자 중심의 개인 상담 도구에서는 무거운 DB 서버 설치보다 Python 기본 내장 json 모듈로 student_profile.json과 counsel_history.json을 관리하는 것이 유지보수와 이식성 면에서 훨씬 효율적이라고 판단했습니다.",
    ),
    (
        "3. 프로젝트 진행 중 가장 기억에 남는 오류와 해결 과정은 무엇인가요?",
        "스터디 플래너에서 할 일을 모두 삭제해 0개가 되었을 때 진행률이 'NaN%'로 깨지는 버그를 발견했습니다. F12 콘솔과 경계값 테스트를 통해 0으로 나누기 문제를 찾아내고 방어 조건을 추가하며 예외 처리의 중요성을 체감했습니다.",
    ),
    (
        "4. 대학 진학 후 어떤 분야를 더 깊이 연구하고 싶나요?",
        "작은 컴퓨팅 자원에서도 빠르고 안전하게 동작하는 경량 AI 모델 최적화와, 학생·시민 누구나 쉽게 쓸 수 있는 교육용 웹 서비스 설계를 전공으로 삼아 연구하고 싶습니다.",
    ),
]

ROADMAP = [
    (
        "1학년 · 기초 탐색",
        "바이브코딩 입문 & 학교생활 문제 해결 웹앱 제작",
        "HTML/CSS/JS 기초와 티처블머신 이미지 분류, Streamlit 웹앱을 경험하며 내 아이디어를 실제 동작하는 소프트웨어로 구현하는 자신감을 얻음.",
    ),
    (
        "2학년 · 심화 탐구",
        "로컬 LLM(Ollama) API 연동 & JSON 데이터 영속성 구현",
        "파이썬 서버와 JSON 파일 저장 구조를 직접 설계해 개인 진학 상담 챗봇을 개발하고, 확률과 통계 교과와 연계한 학습 데이터 분석 보고서 작성.",
    ),
    (
        "3학년 · 전공 연결",
        "오픈소스 포트폴리오 공개 & AI 윤리·알고리즘 심화",
        "3년간의 탐구 결과물을 웹 포트폴리오로 통합 정리하고, 면접 대비 논리적 설명력과 공학적 문제 해결력을 완성하여 목표 학과 진학.",
    ),
]


def initialize_state():
    for key, value in DEFAULT_DATA.items():
        if key not in st.session_state:
            st.session_state[key] = copy.deepcopy(value)


def portfolio_data():
    return {key: st.session_state[key] for key in DEFAULT_DATA}


def import_backup(uploaded_file):
    try:
        parsed = json.loads(uploaded_file.getvalue().decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        st.sidebar.error(f"JSON 파일을 읽을 수 없습니다: {error}")
        return

    if not isinstance(parsed, dict) or any(
        not isinstance(parsed.get(key), list) for key in DEFAULT_DATA
    ):
        st.sidebar.error("프로젝트·독서·역량·방명록 목록이 포함된 포트폴리오 JSON이 아닙니다.")
        return

    required_fields = {
        "projects": {"id", "title", "cat", "summary", "tech", "detail", "img"},
        "books": {"id", "title", "author", "quote", "link"},
        "skills": {"id", "name", "val"},
        "guestbook": {"author", "msg", "date"},
    }
    for key, fields in required_fields.items():
        records = parsed[key]
        if any(
            not isinstance(record, dict)
            or not fields.issubset(record)
            or any(not isinstance(record[field], str) for field in fields - {"tech", "val"})
            for record in records
        ):
            st.sidebar.error(f"백업 파일의 '{key}' 항목 형식이 올바르지 않습니다.")
            return
        if key in {"projects", "books", "skills"}:
            ids = [record["id"] for record in records]
            if any(not item for item in ids) or len(ids) != len(set(ids)):
                st.sidebar.error(f"백업 파일의 '{key}' 항목 ID가 비어 있거나 중복됩니다.")
                return
    if any(
        not isinstance(project["tech"], list)
        or any(not isinstance(item, str) for item in project["tech"])
        or not isinstance(project["img"], str)
        for project in parsed["projects"]
    ):
        st.sidebar.error("백업 파일의 프로젝트 도구 또는 이미지 형식이 올바르지 않습니다.")
        return
    if any(
        not isinstance(skill["val"], int) or not 40 <= skill["val"] <= 100
        for skill in parsed["skills"]
    ):
        st.sidebar.error("백업 파일의 역량 점수는 40~100 사이의 정수여야 합니다.")
        return

    st.session_state["projects"] = parsed["projects"]
    st.session_state["books"] = parsed["books"]
    st.session_state["skills"] = parsed["skills"]
    st.session_state["guestbook"] = parsed["guestbook"]
    for skill in parsed["skills"]:
        st.session_state.pop(f"skill_{skill.get('id', '')}", None)
    st.sidebar.success("백업 데이터를 복원했습니다.")


initialize_state()
st.sidebar.title("포트폴리오 도구")
st.sidebar.caption("현재 브라우저 세션에 데이터가 유지됩니다. JSON 백업으로 보관할 수 있습니다.")
st.sidebar.download_button(
    "JSON 백업 내보내기",
    data=json.dumps(portfolio_data(), ensure_ascii=False, indent=2),
    file_name="my_portfolio_backup.json",
    mime="application/json",
    width="stretch",
)
backup_file = st.sidebar.file_uploader("JSON 백업 불러오기", type=["json"])
if backup_file and st.sidebar.button("백업 복원", width="stretch"):
    import_backup(backup_file)
if st.sidebar.button("샘플 데이터로 초기화", type="secondary", width="stretch"):
    for key, value in DEFAULT_DATA.items():
        st.session_state[key] = copy.deepcopy(value)
        if key == "skills":
            for skill in value:
                st.session_state.pop(f"skill_{skill['id']}", None)
    st.sidebar.success("샘플 데이터로 초기화했습니다.")

st.title("🎓 김중앙의 진로·탐구 포트폴리오")
st.caption("중앙고등학교 바이브코딩 시작! · 대학 진학용 개인 포트폴리오")
st.markdown(
    "작은 불편함을 발견하면 로컬 AI(Ollama)와 코드로 직접 해결책을 만들어 검증하는 "
    "**예비 소프트웨어·AI 데이터 공학도**입니다."
)
st.info(
    "기술은 거창한 것이 아니라, 내 주변의 불편함을 1% 줄이는 도구입니다. "
    "Windows CPU 환경에서도 로컬 LLM을 연결해 학습 도우미와 진학 상담 챗봇을 구현하며 "
    "제한된 자원을 최적화하는 공학적 사고를 길렀습니다."
)

metric_columns = st.columns(3)
metric_columns[0].metric("탐구 프로젝트", len(st.session_state.projects))
metric_columns[1].metric("진로 독서", len(st.session_state.books))
metric_columns[2].metric("수상·활동", len(ACTIVITIES))

st.subheader("진학 목표")
goal_columns = st.columns(3)
goal_columns[0].write("**희망 계열/학과**\n\n컴퓨터공학 · AI데이터학과")
goal_columns[1].write("**핵심 강점 교과**\n\n정보, 확률과 통계, 통합과학")
goal_columns[2].write("**활용 기술 스택**\n\nHTML/JS, Python, Ollama, Streamlit")
st.markdown("**핵심 키워드:** #소프트웨어공학 · #로컬AI·Ollama · #데이터기반문제해결 · #자기주도탐구 · #협업·소통")

st.header("교과 세특 연계 핵심 역량")
subject_columns = st.columns(3)
subject_data = [
    (
        "정보 · 프로그래밍",
        "JavaScript와 Python 내장 모듈을 활용해 웹앱과 로컬 LLM API 연동 프로그램을 설계·구현하고 F12 디버깅으로 예외를 검증함.",
    ),
    (
        "확률과 통계",
        "학급 학습 시간 데이터와 티처블머신 분류 확률을 막대그래프로 시각화하여 데이터 기반 의사결정 과정을 탐구함.",
    ),
    (
        "통합과학 · 탐구실험",
        "실험 측정값을 정리·분석하는 보조 웹 도구를 직접 제작해 오차 원인을 체계적으로 기록하고 팀원과 공유함.",
    ),
]
for column, (title, description) in zip(subject_columns, subject_data):
    with column:
        st.markdown(f"**{title}**")
        st.write(description)

st.subheader("전공 역량 자기평가")
skill_columns = st.columns(2)
for index, skill in enumerate(st.session_state.skills):
    with skill_columns[index % 2]:
        widget_key = f"skill_{skill['id']}"
        if widget_key not in st.session_state:
            st.session_state[widget_key] = int(skill["val"])
        skill["val"] = st.slider(
            skill["name"], min_value=40, max_value=100, key=widget_key
        )

st.header("대표 탐구 & 바이브코딩 프로젝트")
category = st.selectbox("프로젝트 분류", ["전체", "웹·코딩", "교과탐구", "동아리"])
visible_projects = [
    project
    for project in st.session_state.projects
    if category == "전체" or project.get("cat") == category
]
if not visible_projects:
    st.info("해당 카테고리에 등록된 프로젝트가 없습니다.")
for start in range(0, len(visible_projects), 2):
    columns = st.columns(2)
    for column, project in zip(columns, visible_projects[start : start + 2]):
        with column:
            with st.container(border=True):
                if project.get("img"):
                    image_data = project["img"].split(",", 1)[-1]
                    st.image(base64.b64decode(image_data), width="stretch")
                st.caption(project.get("cat", ""))
                st.subheader(project.get("title", "제목 없음"))
                st.write(project.get("summary", ""))
                st.caption(" · ".join(project.get("tech", [])))
                with st.expander("탐구 동기 · 과정 · 배운 점"):
                    st.write(project.get("detail", ""))
                if st.button("프로젝트 삭제", key=f"delete_project_{project['id']}"):
                    st.session_state.projects = [
                        item
                        for item in st.session_state.projects
                        if item.get("id") != project["id"]
                    ]
                    st.rerun()

with st.expander("새 탐구 프로젝트 직접 추가하기"):
    with st.form("add_project_form", clear_on_submit=True):
        project_title = st.text_input("프로젝트 제목")
        project_category = st.selectbox("분류", ["웹·코딩", "교과탐구", "동아리"])
        project_tech = st.text_input("사용 도구 (쉼표로 구분)", placeholder="Python, Streamlit")
        project_summary = st.text_area("한 줄 요약")
        project_detail = st.text_area("탐구 동기 · 문제 해결 과정 · 배운 점")
        project_image = st.file_uploader("프로젝트 이미지", type=["png", "jpg", "jpeg"])
        if st.form_submit_button("프로젝트 추가 저장"):
            if not project_title.strip() or not project_summary.strip():
                st.error("프로젝트 제목과 한 줄 요약을 입력해 주세요.")
            else:
                image_data = ""
                if project_image:
                    encoded = base64.b64encode(project_image.getvalue()).decode("ascii")
                    image_data = f"data:{project_image.type};base64,{encoded}"
                st.session_state.projects.insert(
                    0,
                    {
                        "id": uuid.uuid4().hex,
                        "title": project_title.strip(),
                        "cat": project_category,
                        "summary": project_summary.strip(),
                        "tech": [item.strip() for item in project_tech.split(",") if item.strip()]
                        or ["바이브코딩"],
                        "detail": project_detail.strip() or project_summary.strip(),
                        "img": image_data,
                    },
                )
                st.success("새 프로젝트가 추가되었습니다.")
                st.rerun()

st.subheader("시행착오와 성장 노트")
st.warning(
    "CPU 환경의 Ollama 타임아웃 오류를 `timeout=180`과 컨텍스트 슬라이싱으로 해결했습니다. "
    "처음 파이썬으로 로컬 AI 챗봇을 실행할 때 발생한 TimeoutError의 원인을 분석하고, "
    "타임아웃을 180초로 조정하고 대화 기록을 최근 6턴(`[-6:]`)만 유지하도록 최적화했습니다."
)

st.header("고교 3년 진로 성장 로드맵")
for stage, title, description in ROADMAP:
    with st.container(border=True):
        st.caption(stage)
        st.subheader(title)
        st.write(description)

st.header("진로 연계 독서 탐구 기록")
book_columns = st.columns(3)
for index, book in enumerate(st.session_state.books):
    with book_columns[index % 3]:
        with st.container(border=True):
            st.caption(book.get("author", "저자 미상"))
            st.subheader(book.get("title", ""))
            st.markdown(f"> {book.get('quote', '')}")
            st.write(f"**진로 연결:** {book.get('link', '')}")
            if st.button("독서 기록 삭제", key=f"delete_book_{book['id']}"):
                st.session_state.books = [
                    item
                    for item in st.session_state.books
                    if item.get("id") != book["id"]
                ]
                st.rerun()

with st.expander("새 독서 기록 추가하기"):
    with st.form("add_book_form", clear_on_submit=True):
        book_title = st.text_input("도서명")
        book_author = st.text_input("저자")
        book_quote = st.text_input("인상 깊은 문장")
        book_link = st.text_area("진로·탐구와의 연결점")
        if st.form_submit_button("독서 기록 추가"):
            if not book_title.strip() or not book_link.strip():
                st.error("도서명과 진로 연결점을 입력해 주세요.")
            else:
                st.session_state.books.insert(
                    0,
                    {
                        "id": uuid.uuid4().hex,
                        "title": book_title.strip(),
                        "author": book_author.strip() or "저자 미상",
                        "quote": book_quote.strip() or "핵심 탐구 도서",
                        "link": book_link.strip(),
                    },
                )
                st.success("독서 기록이 추가되었습니다.")
                st.rerun()

st.header("수상 및 교내외 활동 기록")
activity_query = st.text_input("활동명·역할 검색", placeholder="검색어를 입력하세요")
filtered_activities = [
    activity
    for activity in ACTIVITIES
    if activity_query.lower()
    in " ".join(str(value) for value in activity.values()).lower()
]
if filtered_activities:
    st.dataframe(
        pd.DataFrame(filtered_activities),
        hide_index=True,
        width="stretch",
    )
else:
    st.info("일치하는 활동 기록이 없습니다.")

st.header("대학 면접 대비 핵심 Q&A")
for question, answer in QAS:
    with st.expander(question):
        st.write(answer)

st.header("선생님 · 동료 피드백 방명록")
with st.form("guestbook_form", clear_on_submit=True):
    guest_columns = st.columns([1, 3])
    guest_author = guest_columns[0].text_input("작성자")
    guest_message = guest_columns[1].text_input("응원이나 조언 한마디")
    if st.form_submit_button("피드백 등록"):
        if not guest_message.strip():
            st.error("메시지를 입력해 주세요.")
        else:
            st.session_state.guestbook.insert(
                0,
                {
                    "author": guest_author.strip() or "방문자",
                    "msg": guest_message.strip(),
                    "date": date.today().isoformat(),
                },
            )
            st.rerun()

for entry in st.session_state.guestbook:
    st.markdown(
        f"**{entry.get('author', '방문자')}** · {entry.get('date', '')}  \n"
        f"{entry.get('msg', '')}"
    )

st.divider()
st.caption(
    "© 2026 중앙고등학교 | 김중앙 진학 포트폴리오 "
    "(개인정보 보호를 위해 전화번호·집주소는 비공개)"
)
st.caption("이메일: kim.joongang@example.com")
