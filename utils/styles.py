import streamlit as st
from streamlit_option_menu import option_menu
from utils.auth import is_logged_in, logout

def apply_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700;900&display=swap');

    html, body, [class*="css"] { font-family: 'Noto Sans KR', sans-serif; }

    /* 카드 스타일 */
    .card {
        background: linear-gradient(135deg, #1e1e2f 0%, #2a2a3d 100%);
        border: 1px solid rgba(200,169,110,0.2);
        border-radius: 16px;
        padding: 24px;
        margin: 8px 0;
    }
    .card-light {
        background: linear-gradient(135deg, #f5f0e8 0%, #faf7f2 100%);
        border: 1px solid rgba(200,169,110,0.3);
        border-radius: 16px;
        padding: 24px;
        margin: 8px 0;
        color: #1a1a2e;
    }

    /* 히어로 배너 */
    .hero-banner {
        background: linear-gradient(135deg, #1a1a2e 0%, #2d2d44 50%, #1a1a2e 100%);
        border: 1px solid rgba(200,169,110,0.3);
        border-radius: 20px;
        padding: 48px 32px;
        text-align: center;
        margin-bottom: 24px;
    }
    .hero-banner h1 {
        color: #fafafa;
        font-size: 2.2em;
        font-weight: 900;
        margin-bottom: 12px;
        line-height: 1.3;
    }
    .hero-banner p {
        color: #b0b0b0;
        font-size: 1em;
        line-height: 1.6;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(200,169,110,0.15);
        color: #c8a96e;
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 0.85em;
        margin-bottom: 16px;
        border: 1px solid rgba(200,169,110,0.3);
    }

    /* 멘토 카드 */
    .mentor-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(200,169,110,0.15);
        border-radius: 12px;
        padding: 20px 12px;
        text-align: center;
        transition: all 0.3s;
    }
    .mentor-card:hover {
        border-color: rgba(200,169,110,0.5);
        background: rgba(200,169,110,0.05);
    }
    .mentor-name { font-weight: 700; font-size: 0.95em; margin: 8px 0 4px; color: #fafafa; }
    .mentor-type-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 10px;
        font-size: 0.75em;
        font-weight: 500;
    }

    /* 진단 문항 카드 */
    .question-card {
        background: linear-gradient(135deg, #f5f0e8 0%, #faf7f2 100%);
        border-radius: 16px;
        padding: 32px;
        color: #1a1a2e;
    }
    .situation-box {
        background: rgba(200,169,110,0.1);
        border-left: 3px solid #c8a96e;
        padding: 12px 16px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 16px;
        font-size: 0.9em;
    }
    .situation-label { color: #c8a96e; font-size: 0.8em; font-weight: 600; }

    /* 통계 카드 */
    .stat-card {
        background: rgba(200,169,110,0.08);
        border: 1px solid rgba(200,169,110,0.2);
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
    .stat-number { font-size: 1.8em; font-weight: 900; color: #c8a96e; }
    .stat-label { font-size: 0.8em; color: #888; margin-top: 4px; }

    /* 키워드 태그 */
    .keyword-tag {
        display: inline-block;
        background: rgba(200,169,110,0.12);
        color: #c8a96e;
        padding: 4px 12px;
        border-radius: 16px;
        font-size: 0.8em;
        margin: 2px;
        border: 1px solid rgba(200,169,110,0.2);
    }

    /* 인용구 */
    .quote-box {
        background: rgba(200,169,110,0.06);
        border-left: 3px solid #c8a96e;
        padding: 16px 20px;
        border-radius: 0 8px 8px 0;
        font-style: italic;
        color: #d0d0d0;
    }

    /* 추천 질문 버튼 */
    .suggest-btn {
        background: rgba(200,169,110,0.08);
        border: 1px solid rgba(200,169,110,0.25);
        border-radius: 12px;
        padding: 14px 16px;
        color: #d0d0d0;
        cursor: pointer;
        transition: all 0.2s;
        text-align: left;
        font-size: 0.9em;
    }

    /* 섹션 타이틀 */
    .section-title {
        color: #c8a96e;
        font-size: 0.85em;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-align: center;
        margin-bottom: 8px;
    }

    /* 사이드바 */
    section[data-testid="stSidebar"] {
        background: #12121f;
        border-right: 1px solid rgba(200,169,110,0.15);
    }

    /* 스트림릿 기본 요소 개선 */
    .stProgress > div > div { background-color: #c8a96e; }
    div[data-testid="stExpander"] {
        border: 1px solid rgba(200,169,110,0.2);
        border-radius: 12px;
    }
    </style>
    """, unsafe_allow_html=True)


def render_top_nav():
    """레이아웃의 상단 네비게이션 바 렌더링"""
    if not is_logged_in():
        return None

    menu_options = ["홈", "리더십 진단", "멘토 목록", "윤리 토론", "멘토링 챗", "My 페이지", "관리자페이지"]
    current = st.session_state.get("current_page", "홈")
    if current not in menu_options:
        current = "홈"

    # 다른 페이지에서 버튼으로 current_page를 변경한 경우,
    # option_menu의 key를 변경하여 강제로 동기화
    nav_key = f"main_nav_{current}"

    selected = option_menu(
        menu_title=None,
        options=menu_options,
        icons=["house-fill", "clipboard-check", "people-fill", "chat-square-text", "chat-dots-fill", "person-circle", "gear-fill"],
        default_index=menu_options.index(current),
        orientation="horizontal",
        key=nav_key,
        styles={
            "container": {"padding": "0", "background-color": "#0e1117", "border-bottom": "1px solid rgba(200,169,110,0.2)"},
            "icon": {"color": "#c8a96e", "font-size": "14px"},
            "nav-link": {"font-size": "14px", "text-align": "center", "margin": "0px", "color": "#aaa", "font-family": "'Noto Sans KR'", "padding": "12px 16px"},
            "nav-link-selected": {"background-color": "transparent", "color": "#c8a96e", "border-bottom": "2px solid #c8a96e", "font-weight": "700"},
        }
    )

    # 메뉴에서 직접 클릭한 경우 세션 업데이트
    if selected != current:
        st.session_state["current_page"] = selected
        st.rerun()

    return current


def render_sidebar():
    """사이드바 렌더링"""
    with st.sidebar:
        if is_logged_in():
            user_name = st.session_state.get("user_name", "")
            st.markdown(f"🔒 **{user_name}**님 환영합니다.")
            if st.button("로그아웃", use_container_width=True):
                logout()
                st.rerun()
            st.divider()