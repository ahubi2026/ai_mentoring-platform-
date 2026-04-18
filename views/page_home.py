import streamlit as st
from utils.matching import load_mentors

def render():
    mentors_data = load_mentors()
    types = mentors_data["leadership_types"]

    # ─── 히어로 배너 ───
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-badge">✨ AI 시대 청소년 리더십 교육 플랫폼</div>
        <h1>역사 속 위인에게서<br>나의 리더십을 발견하다</h1>
        <p>세종대왕, 이순신, 간디 등 20인의 위인이 AI 멘토가 되어 여러분의 리더십 성향을<br>
        진단하고, 맞춤형 지혜와 조언을 전합니다.</p>
    </div>
    """, unsafe_allow_html=True)

    # ─── CTA 버튼 ───
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("📋 리더십 진단 시작하기 →", use_container_width=True, type="primary"):
            st.session_state["current_page"] = "리더십 진단"
            st.rerun()
    with col2:
        if st.button("👑 위인 멘토 만나기", use_container_width=True):
            st.session_state["current_page"] = "멘토 목록"
            st.rerun()
    with col3:
        pass

    # ─── 통계 ───
    st.markdown("<br>", unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown('<div class="stat-card"><div class="stat-number">20인</div><div class="stat-label">역사 속 위인</div></div>', unsafe_allow_html=True)
    with s2:
        st.markdown('<div class="stat-card"><div class="stat-number">20문항</div><div class="stat-label">정밀 진단</div></div>', unsafe_allow_html=True)
    with s3:
        st.markdown('<div class="stat-card"><div class="stat-number">AI</div><div class="stat-label">맞춤 멘토링</div></div>', unsafe_allow_html=True)

    # ─── 멘토 소개 섹션 ───
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">MEET YOUR MENTORS</div>', unsafe_allow_html=True)
    st.markdown("<h3 style='text-align:center; margin-bottom:4px;'>역사를 빛낸 위인들이 당신의 멘토가 됩니다</h3>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#888; font-size:0.9em;'>각 위인의 철학, 어록, 가치관을 학습한 AI가 여러분의 고민에 위인의 목소리로 답합니다.</p>", unsafe_allow_html=True)

    # 멘토 카드 6명 미리보기
    preview_mentors = mentors_data["mentors"][:6]
    cols = st.columns(6)
    for i, mentor in enumerate(preview_mentors):
        type_info = types[mentor["type"]]
        with cols[i]:
            st.markdown(f"""
            <div class="mentor-card">
                <div style="font-size:2em;">{type_info['emoji']}</div>
                <div class="mentor-name">{mentor['name']}</div>
                <div class="mentor-type-badge" style="background:{type_info['color']}22; color:{type_info['color']};">{type_info['name']}</div>
            </div>
            """, unsafe_allow_html=True)

    # 전체 보기 링크
    st.markdown("<br>", unsafe_allow_html=True)
    col_center = st.columns([1, 1, 1])[1]
    with col_center:
        if st.button("위인 20인 전체 보기 →", use_container_width=True):
            st.session_state["current_page"] = "멘토 목록"
            st.rerun()
