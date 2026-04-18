import streamlit as st
from utils.auth import get_current_user
from utils.matching import load_mentors

def render():
    user = get_current_user()
    if not user:
        st.warning("사용자 정보를 불러올 수 없습니다.")
        return

    mentors_data = load_mentors()
    types = mentors_data["leadership_types"]

    diagnosis_history = user.get("diagnosis_history", [])
    chat_history = user.get("chat_history", [])

    # ─── 프로필 카드 ───
    st.markdown(f"""
    <div class="card" style="text-align:center; padding:32px;">
        <div style="font-size:3em;">👑</div>
        <h2 style="margin:8px 0;">{user['name']}</h2>
        <p style="color:#888;">{user.get('email', '')}</p>
    </div>
    """, unsafe_allow_html=True)

    # 통계
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(chat_history)}</div>
            <div class="stat-label">멘토링 대화</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{len(diagnosis_history)}</div>
            <div class="stat-label">진단 기록</div>
        </div>
        """, unsafe_allow_html=True)

    # 바로가기
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("📋 리더십 진단\n새로운 진단 시작하기", use_container_width=True):
            st.session_state["current_page"] = "리더십 진단"
            st.rerun()
    with c2:
        if st.button("👑 위인 멘토\n새로운 멘토 선택하기", use_container_width=True):
            st.session_state["current_page"] = "멘토 목록"
            st.rerun()

    st.markdown("---")

    # ─── 탭: 대화 기록 / 진단 이력 ───
    tab_chat, tab_diag = st.tabs(["💬 대화 기록", "☆ 진단 이력"])

    with tab_chat:
        if not chat_history:
            st.info("아직 대화 기록이 없습니다. 멘토링 챗에서 위인과 대화를 시작해보세요!")
        else:
            for record in reversed(chat_history):
                mentor_name = record.get("mentor_name", "알 수 없음")
                mentor_type = record.get("mentor_type", "")
                date = record.get("date", "")
                msg_count = record.get("message_count", 0)

                with st.container():
                    col_icon, col_info, col_arrow = st.columns([0.5, 4, 0.5])
                    with col_icon:
                        st.markdown("👑")
                    with col_info:
                        st.markdown(f"**{mentor_name}** `{mentor_type}`")
                        st.caption(f"{mentor_name}과의 대화 · 🕐 {date}")
                    with col_arrow:
                        st.markdown("›")
                    st.markdown("---")

    with tab_diag:
        if not diagnosis_history:
            st.info("아직 진단 기록이 없습니다. 리더십 진단을 시작해보세요!")
        else:
            for idx, record in enumerate(reversed(diagnosis_history)):
                primary_name = record.get("primary_name", record.get("primary_type", ""))
                date = record.get("date", "")
                scores = record.get("scores", {})

                with st.container():
                    col_info, col_btn = st.columns([4, 1])
                    with col_info:
                        st.markdown(f"**☆ {primary_name}**")
                        st.caption(f"🕐 {date}")

                        # 상위 3개 유형 바 차트
                        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3]
                        for type_key, score in sorted_scores:
                            if type_key in types:
                                t = types[type_key]
                                max_s = max(scores.values()) if scores.values() else 1
                                c_name, c_bar, c_score = st.columns([1, 3, 0.5])
                                with c_name:
                                    st.markdown(f"<small>{t['name']}</small>", unsafe_allow_html=True)
                                with c_bar:
                                    st.progress(score / max_s if max_s > 0 else 0)
                                with c_score:
                                    st.markdown(f"<small>{score}</small>", unsafe_allow_html=True)

                    with col_btn:
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.button("👑 멘토 보기", key=f"mentor_btn_{idx}_{date}", use_container_width=True)

                    st.markdown("---")
