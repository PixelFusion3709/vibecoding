import random

import streamlit as st

st.set_page_config(page_title="중앙고 오늘의 점심 & 행운 룰렛", page_icon="🍀")
st.title("중앙고 오늘의 점심 & 행운 룰렛")
mood = st.radio("오늘 기분을 선택하세요", ["피곤함", "보통", "최고"])

menus = ["김치볶음밥", "돈가스", "제육덮밥", "카레라이스", "잔치국수"]
cheers = ["오늘도 충분히 잘하고 있어!", "작은 행운이 찾아올 거야!", "맛있는 점심 먹고 힘내자!"]
colors = ["빨강", "파랑", "초록", "노랑", "보라", "주황"]

if st.button("오늘의 추천 뽑기!", type="primary"):
    st.caption(f"오늘 기분: {mood}")
    cards = st.columns(3)
    results = [
        ("🍱 오늘의 메뉴", random.choice(menus)),
        ("💬 응원 한마디", random.choice(cheers)),
        ("🎨 행운의 색깔", random.choice(colors)),
    ]
    for column, (title, result) in zip(cards, results):
        with column:
            with st.container(border=True):
                st.subheader(title)
                st.write(result)
    st.balloons()
