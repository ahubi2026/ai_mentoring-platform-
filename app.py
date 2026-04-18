"""
AI 멘토링 플랫폼 - 메인 앱
"""
import streamlit as st

st.set_page_config(
    page_title="AI 멘토링 플랫폼",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

from utils.styles import apply_custom_css, render_top_nav, render_sidebar
from utils.auth import is_logged_in, login, register

apply_custom_css()

# ─── 비로그인 상태: 로그인 화면 ───
if not is_logged_in():
    col_space1, col_login, col_space2 = st.columns([1, 2, 1])
    with col_login:
        st.markdown("<div style='text-align:center; padding-top:60px;'>", unsafe_allow_html=True)
        st.markdown("## 🔒 리더십 멘토링 로그인")
        st.markdown("</div>", unsafe_allow_html=True)

        tab_login, tab_register = st.tabs(["로그인", "회원가입"])

        with tab_login:
            with st.form("login_form"):
                login_id = st.text_input("아이디")
                login_pw = st.text_input("비밀번호", type="password")
                submitted = st.form_submit_button("로그인", use_container_width=True, type="primary")
                if submitted:
                    success, msg = login(login_id, login_pw)
                    if success:
                        st.session_state["current_page"] = "홈"
                        st.rerun()
                    else:
                        st.error(msg)

        with tab_register:
            with st.form("register_form"):
                reg_name = st.text_input("이름")
                reg_email = st.text_input("이메일")
                reg_id = st.text_input("아이디")
                reg_pw = st.text_input("비밀번호", type="password")
                reg_pw2 = st.text_input("비밀번호 확인", type="password")
                submitted = st.form_submit_button("회원가입", use_container_width=True)
                if submitted:
                    if reg_pw != reg_pw2:
                        st.error("비밀번호가 일치하지 않습니다.")
                    else:
                        success, msg = register(reg_id, reg_pw, reg_name, reg_email)
                        if success:
                            st.success(msg + " 로그인해주세요!")
                        else:
                            st.error(msg)
    st.stop()

# ─── 로그인 상태: 사이드바 + 상단 네비게이션 ───
render_sidebar()
selected = render_top_nav()

# ─── 페이지 라우팅 ───
if selected == "홈":
    from views import page_home
    page_home.render()
elif selected == "리더십 진단":
    from views import page_diagnosis
    page_diagnosis.render()
elif selected == "멘토 목록":
    from views import page_mentors
    page_mentors.render()
elif selected == "윤리 토론":
    from views import page_ethics
    page_ethics.render()
elif selected == "멘토링 챗":
    from views import page_chat
    page_chat.render()
elif selected == "My 페이지":
    from views import page_mypage
    page_mypage.render()
elif selected == "관리자페이지":
    from views import page_admin
    page_admin.render()
