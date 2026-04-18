import streamlit as st
from utils.matching import load_mentors

def render():
    mentors_data = load_mentors()
    types = mentors_data["leadership_types"]
    mentors = mentors_data["mentors"]

    st.markdown('<div class="section-title">MEET YOUR MENTORS</div>', unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'>위인 멘토 20인</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#888;'>각 위인의 철학, 어록, 가치관을 학습한 AI가 여러분의 고민에 위인의 목소리로 답합니다.</p>", unsafe_allow_html=True)

    # 유형별 필터
    filter_options = ["전체"] + [t["name"] for t in types.values()]
    type_filter = st.selectbox("리더십 유형으로 필터", options=filter_options)

    filtered = mentors
    if type_filter != "전체":
        type_key = [k for k, v in types.items() if v["name"] == type_filter][0]
        filtered = [m for m in mentors if m["type"] == type_key]

    st.markdown("---")

    # 멘토 카드 그리드 - 한 줄에 4개
    for i in range(0, len(filtered), 4):
        cols = st.columns(4)
        for j in range(4):
            if i + j < len(filtered):
                mentor = filtered[i + j]
                type_info = types[mentor["type"]]
                with cols[j]:
                    # 멘토 카드
                    st.markdown(f"### {type_info['emoji']}")
                    st.markdown(f"**{mentor['name']}**")
                    st.markdown(f"<span style='background:{type_info['color']}22; color:{type_info['color']}; padding:2px 10px; border-radius:10px; font-size:0.8em;'>{type_info['name']}</span>", unsafe_allow_html=True)
                    st.caption(f"{mentor['era']}")
                    st.caption(f"{mentor['core_message']}")

                    if st.button(f"💬 대화하기", key=f"mentor_chat_{mentor['id']}", use_container_width=True):
                        st.session_state["selected_mentor_id"] = mentor["id"]
                        st.session_state["current_page"] = "멘토링 챗"
                        st.rerun()

                    st.markdown("---")
