import streamlit as st

def render():
    st.markdown('<div class="section-title">AI ETHICS DISCUSSION</div>', unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'>윤리 토론</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#888;'>AI 시대의 리더로서 알아야 할 윤리적 쟁점을 토론합니다.</p>", unsafe_allow_html=True)

    st.markdown("---")

    # 토론 주제 카드
    topics = [
        {"title": "AI가 사람의 일자리를 대체해도 괜찮을까?",
         "desc": "AI 자동화로 인한 실업 문제와 새로운 직업 창출에 대해 토론합니다.",
         "tag": "AI와 노동"},
        {"title": "AI의 판단을 얼마나 신뢰해야 할까?",
         "desc": "AI 의사결정의 투명성과 인간 감독의 필요성에 대해 토론합니다.",
         "tag": "AI 신뢰성"},
        {"title": "개인정보 수집, 어디까지 허용해야 할까?",
         "desc": "AI 학습을 위한 데이터 수집과 개인 프라이버시 보호의 균형을 토론합니다.",
         "tag": "데이터 윤리"},
        {"title": "AI가 만든 창작물의 저작권은 누구의 것인가?",
         "desc": "AI 생성 콘텐츠의 소유권과 창작자 권리에 대해 토론합니다.",
         "tag": "AI 저작권"},
    ]

    for topic in topics:
        with st.container():
            st.markdown(f"""
            <div class="card" style="cursor:pointer;">
                <span class="keyword-tag">{topic['tag']}</span>
                <h4 style="margin:12px 0 8px;">{topic['title']}</h4>
                <p style="color:#888; font-size:0.9em;">{topic['desc']}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.info("💡 윤리 토론 기능은 AI 멘토와 함께하는 토론 모드로 확장 예정입니다.")
