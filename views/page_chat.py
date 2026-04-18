import streamlit as st
from utils.matching import get_mentor_by_id, get_all_mentors_with_types, load_mentors
from utils.auth import save_chat_record

def render():
    mentors_data = load_mentors()
    all_mentors = get_all_mentors_with_types()

    # 멘토 선택 상태
    if "selected_mentor_id" not in st.session_state:
        st.session_state.selected_mentor_id = all_mentors[0]["id"]

    mentor = get_mentor_by_id(st.session_state.selected_mentor_id)
    if not mentor:
        mentor = get_mentor_by_id(1)

    # 추천 질문 목록
    suggested = [
        "리더로서 어떤 마음가짐이 가장 중요한가요?",
        "친구들과 갈등이 생겼을 때 어떻게 해결하면 좋을까요?",
        "꿈을 향해 나아갈 때 두려움은 어떻게 극복하나요?",
        "팀을 이끌 때 가장 어려운 점은 무엇인가요?"
    ]

    # ─── 사이드바에 멘토 정보 표시 ───
    with st.sidebar:
        st.markdown("### 멘토링 챗")

        # 멘토 선택 드롭다운
        mentor_names = [f"{m['type_info']['emoji']} {m['name']} ({m['type_info']['name']})" for m in all_mentors]
        current_idx = next((i for i, m in enumerate(all_mentors) if m["id"] == mentor["id"]), 0)

        selected_option = st.selectbox(
            "← 다른 멘토 선택",
            options=mentor_names,
            index=current_idx
        )

        # 선택 변경 감지
        selected_idx = mentor_names.index(selected_option)
        new_mentor_id = all_mentors[selected_idx]["id"]
        if new_mentor_id != st.session_state.selected_mentor_id:
            st.session_state.selected_mentor_id = new_mentor_id
            st.rerun()

        st.markdown("---")

        # 멘토 프로필
        st.markdown(f"""
        <div style="text-align:center; padding:16px 0;">
            <div style="font-size:3em;">{mentor['type_info']['emoji']}</div>
            <div style="font-size:1.2em; font-weight:700; margin:8px 0;">{mentor['name']}</div>
            <div class="mentor-type-badge" style="background:{mentor['type_info']['color']}22; color:{mentor['type_info']['color']};">
                {mentor['type_info']['name']}
            </div>
            <div style="color:#888; font-size:0.85em; margin-top:8px;">{mentor['era']}</div>
        </div>
        """, unsafe_allow_html=True)

        # 핵심 가치
        st.markdown("**핵심 가치**")
        tags_html = " ".join(f'<span class="keyword-tag">{k}</span>' for k in mentor["keywords"])
        st.markdown(tags_html, unsafe_allow_html=True)

        # 대표 어록
        st.markdown("<br>**대표 어록**", unsafe_allow_html=True)
        st.markdown(f"""<div class="quote-box" style="font-size:0.85em;">"{mentor['quote']}"</div>""", unsafe_allow_html=True)

        # 추천 질문
        st.markdown("<br>**추천 질문**", unsafe_allow_html=True)
        for idx, sq in enumerate(suggested):
            if st.button(sq, key=f"sidebar_suggest_{mentor['id']}_{idx}", use_container_width=True):
                st.session_state.pending_question = sq
                st.rerun()

    # ─── 메인 채팅 영역 ───
    chat_key = f"messages_{mentor['id']}"

    # 채팅 이력 초기화 - 반드시 리스트로
    if chat_key not in st.session_state or not isinstance(st.session_state[chat_key], list):
        st.session_state[chat_key] = []

    messages = st.session_state[chat_key]

    # 채팅이 비어있으면 멘토 소개 표시
    if len(messages) == 0:
        st.markdown(f"""
        <div style="text-align:center; padding:40px 20px;">
            <h2>{mentor['name']}과의 대화를 시작하세요</h2>
            <p style="color:#888; max-width:600px; margin:0 auto;">
                {mentor['core_message']}. {mentor['philosophy']}
            </p>
        </div>
        """, unsafe_allow_html=True)

        # 추천 질문 카드 (메인 영역)
        cols = st.columns(2)
        for i, sq in enumerate(suggested):
            with cols[i % 2]:
                st.markdown(f'<div class="suggest-btn">{sq}</div>', unsafe_allow_html=True)

    # 메시지 표시
    for msg in messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # 사용자 입력
    prompt = st.chat_input(f"{mentor['name']}에게 질문하세요... (Enter로 전송)")

    # 추천 질문에서 온 입력 처리
    if "pending_question" in st.session_state:
        prompt = st.session_state.pending_question
        del st.session_state.pending_question

    if prompt:
        # 사용자 메시지 추가
        st.session_state[chat_key].append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        # AI 응답 생성
        with st.chat_message("assistant"):
            response = _generate_mentor_response(mentor, prompt)
            st.markdown(response)

        st.session_state[chat_key].append({"role": "assistant", "content": response})

        # 대화 기록 저장
        save_chat_record(
            st.session_state.get("username", ""),
            mentor["name"],
            mentor["type_info"]["name"],
            st.session_state[chat_key]
        )

    # AI 안내 문구
    st.markdown(f"""
    <div style="text-align:center; color:#666; font-size:0.8em; padding:8px;">
        AI가 생성한 답변이며, {mentor['name']}의 철학과 어록을 기반으로 합니다.
    </div>
    """, unsafe_allow_html=True)

    # 결과 다운로드
    if len(messages) > 0:
        st.markdown("---")
        if st.button("📥 진단 결과 및 토론 기록 다운로드 (.docx)", use_container_width=True):
            st.info("다운로드 기능은 향후 업데이트 예정입니다.")


def _generate_mentor_response(mentor, user_input):
    name = mentor["name"]
    response = (
        f"흥미로운 질문이다. {mentor['philosophy']}\n\n"
        f"가장 먼저, **그 본질을 파악해야 한다.** "
        f"나 {name}은(는) {mentor['core_message']}라는 신념으로 살아왔다. "
        f"이는 \"{mentor['quote']}\"라는 말에 담겨 있다.\n\n"
        f"그 다음, **너의 목표를 명확히 하라.** "
        f"어떤 문제를 해결하고 싶은가? 어떤 정보를 얻고 싶은가? "
        f"목표가 분명해야 효과적으로 활용할 전략을 세울 수 있다.\n\n"
        f"마지막으로, **끊임없이 시험하고 개선하라.** "
        f"이 과정에서 너의 지략은 더욱 날카로워질 것이다. "
        f"이로써 너는 싸우지 않고도 많은 것을 얻는 지혜를 배울 것이다."
    )
    return response
