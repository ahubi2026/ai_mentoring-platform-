import streamlit as st
from datetime import datetime
from utils.diagnosis import load_questions, calculate_scores, get_profile
from utils.auth import save_diagnosis_result

def render():
    questions_data = load_questions()
    questions = questions_data["questions"]
    total = len(questions)

    # 세션 초기화
    if "diag_answers" not in st.session_state:
        st.session_state.diag_answers = {}
    if "diag_page" not in st.session_state:
        st.session_state.diag_page = 0

    current = st.session_state.diag_page

    # ─── 진단 완료 상태 ───
    if current >= total:
        _show_result(questions)
        return

    q = questions[current]
    progress = current / total

    # ─── 헤더 ───
    st.markdown('<div class="hero-badge" style="display:block; text-align:center;">📋 리더십 성향 진단</div>', unsafe_allow_html=True)
    st.markdown(f"<h2 style='text-align:center; margin-bottom:4px;'>나는 어떤 리더일까?</h2>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center; color:#888;'>각 상황에서 가장 자연스러운 행동을 선택해 주세요.</p>", unsafe_allow_html=True)

    # ─── 진행률 ───
    col_num, col_pct = st.columns([1, 1])
    with col_num:
        st.markdown(f"### {current + 1}/{total}")
    with col_pct:
        st.markdown(f"<div style='text-align:right; padding-top:12px;'>{int(progress * 100)}% 완료</div>", unsafe_allow_html=True)
    st.progress(progress)

    # ─── 문항 카드 ───
    st.markdown(f"""
    <div class="question-card">
        <div class="situation-box">
            <div class="situation-label">상황</div>
            {q['situation']}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"**{q['question']}**")

    # 선택지
    options = [c["text"] for c in q["choices"]]
    prev_answer = st.session_state.diag_answers.get(q["id"])

    selected = st.radio(
        label="선택",
        options=range(len(options)),
        format_func=lambda x: options[x],
        index=prev_answer if prev_answer is not None else None,
        key=f"q_{q['id']}",
        label_visibility="collapsed"
    )

    if selected is not None:
        st.session_state.diag_answers[q["id"]] = selected

    # ─── 네비게이션 버튼 ───
    st.markdown("<br>", unsafe_allow_html=True)

    if current == 0:
        # 첫 문항: 다음만
        if st.button("다음 ›", use_container_width=True, type="primary",
                      disabled=(selected is None)):
            st.session_state.diag_page = current + 1
            st.rerun()
    elif current < total - 1:
        # 중간: 이전 + 다음
        c1, c2 = st.columns(2)
        with c1:
            if st.button("‹ 이전", use_container_width=True):
                st.session_state.diag_page = current - 1
                st.rerun()
        with c2:
            if st.button("다음 ›", use_container_width=True, type="primary",
                          disabled=(selected is None)):
                st.session_state.diag_page = current + 1
                st.rerun()
    else:
        # 마지막 문항: 이전 + 진단 완료
        c1, c2 = st.columns(2)
        with c1:
            if st.button("‹ 이전", use_container_width=True):
                st.session_state.diag_page = current - 1
                st.rerun()
        with c2:
            if st.button("⊙ 진단 완료", use_container_width=True, type="primary",
                          disabled=(selected is None)):
                st.session_state.diag_page = total
                st.rerun()


def _show_result(questions):
    """진단 결과 표시"""
    from utils.diagnosis import get_profile_description
    from utils.matching import match_mentors, load_mentors
    import plotly.graph_objects as go

    scores = calculate_scores(st.session_state.diag_answers)
    profile = get_profile(scores)
    mentors_data = load_mentors()
    types = mentors_data["leadership_types"]

    primary = profile["primary_type"]
    primary_info = types[primary]
    secondary = profile["secondary_type"]
    secondary_info = types[secondary]

    # 세션에 결과 저장
    st.session_state["diagnosis_result"] = profile

    # 사용자 이력 저장
    save_diagnosis_result(st.session_state.get("username", ""), {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "scores": scores,
        "primary_type": primary,
        "secondary_type": secondary,
        "primary_name": primary_info["name"],
        "secondary_name": secondary_info["name"]
    })

    # ─── 결과 헤더 ───
    st.markdown('<div class="hero-badge" style="display:block; text-align:center;">☆ 진단 완료</div>', unsafe_allow_html=True)
    st.markdown(f"<h2 style='text-align:center;'>나의 리더십 유형은</h2>", unsafe_allow_html=True)
    st.markdown(f"<h1 style='text-align:center; color:{primary_info['color']};'>{primary_info['emoji']} {primary_info['name']}</h1>", unsafe_allow_html=True)

    st.markdown("---")

    # ─── 매칭 멘토: 해당 유형 전체 표시 ───
    # 주 유형에 해당하는 모든 멘토
    primary_mentors = [m for m in mentors_data["mentors"] if m["type"] == primary]
    # 부 유형에 해당하는 모든 멘토
    secondary_mentors = [m for m in mentors_data["mentors"] if m["type"] == secondary]

    # 기본 선택: 첫 번째 멘토
    if "result_selected_mentor" not in st.session_state:
        st.session_state.result_selected_mentor = primary_mentors[0]["id"] if primary_mentors else 1

    # 현재 선택된 멘토 정보
    from utils.matching import get_mentor_by_id
    selected_mentor = get_mentor_by_id(st.session_state.result_selected_mentor)
    if not selected_mentor:
        selected_mentor = get_mentor_by_id(primary_mentors[0]["id"])

    col_mentor, col_chart = st.columns([3, 2])

    with col_mentor:
        # ─── 멘토 선택 카드 (주 유형) ───
        st.markdown(f"**{primary_info['emoji']} {primary_info['name']} 위인 멘토** — 대화할 멘토를 선택하세요")

        mentor_cols = st.columns(len(primary_mentors))
        for idx, m in enumerate(primary_mentors):
            with mentor_cols[idx]:
                is_selected = (m["id"] == st.session_state.result_selected_mentor)
                border_color = primary_info["color"] if is_selected else "rgba(200,169,110,0.15)"
                bg = f"{primary_info['color']}15" if is_selected else "transparent"
                st.markdown(f"""
                <div style="text-align:center; border:2px solid {border_color}; background:{bg};
                            border-radius:12px; padding:12px 4px; min-height:100px;">
                    <div style="font-size:1.5em;">{primary_info['emoji']}</div>
                    <div style="font-weight:700; font-size:0.9em; margin-top:4px;">{m['name']}</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"선택", key=f"select_primary_{m['id']}", use_container_width=True,
                             type="primary" if is_selected else "secondary"):
                    st.session_state.result_selected_mentor = m["id"]
                    st.rerun()

        # 부 유형 멘토도 표시
        if secondary_mentors:
            st.markdown(f"<br>**{secondary_info['emoji']} {secondary_info['name']} 위인 멘토**", unsafe_allow_html=True)
            sec_cols = st.columns(len(secondary_mentors))
            for idx, m in enumerate(secondary_mentors):
                with sec_cols[idx]:
                    is_selected = (m["id"] == st.session_state.result_selected_mentor)
                    border_color = secondary_info["color"] if is_selected else "rgba(200,169,110,0.15)"
                    bg = f"{secondary_info['color']}15" if is_selected else "transparent"
                    st.markdown(f"""
                    <div style="text-align:center; border:2px solid {border_color}; background:{bg};
                                border-radius:12px; padding:12px 4px; min-height:100px;">
                        <div style="font-size:1.5em;">{secondary_info['emoji']}</div>
                        <div style="font-weight:700; font-size:0.9em; margin-top:4px;">{m['name']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"선택", key=f"select_secondary_{m['id']}", use_container_width=True,
                                 type="primary" if is_selected else "secondary"):
                        st.session_state.result_selected_mentor = m["id"]
                        st.rerun()

        # ─── 선택된 멘토 상세 정보 ───
        st.markdown("---")
        st.markdown(f"""
        <div class="card-light">
            <div style="color:#888; font-size:0.85em;">당신의 멘토 위인</div>
            <h2 style="color:#1a1a2e; margin:4px 0;">{selected_mentor['type_info']['emoji']} {selected_mentor['name']}</h2>
            <div style="color:#888; font-size:0.85em;">{selected_mentor['era']}</div>
            <div style="margin:12px 0;">
                {''.join(f'<span class="keyword-tag">{k}</span>' for k in selected_mentor['keywords'])}
            </div>
            <p style="color:#333; font-size:0.95em;">
                당신은 {selected_mentor['name']}처럼 {selected_mentor['type_info']['description'].replace("리더십", "").strip()} 리더입니다.
            </p>
            <div class="quote-box" style="color:#555;">
                "{selected_mentor['quote']}"<br>
                <small>— {selected_mentor['name']}</small>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # 강점 & 성장 포인트
        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**⭐ 나의 강점**")
            for s in primary_info.get("strengths", []):
                st.markdown(f"• {s}")
        with c2:
            st.markdown(f"**› 성장 포인트**")
            st.markdown(primary_info.get("growth", ""))

    with col_chart:
        # 리더십 역량 분석 차트
        st.markdown("**📊 나의 리더십 역량 분석**")
        fig = go.Figure()
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        names = [types[k]["name"] for k, v in sorted_scores]
        values = [v for k, v in sorted_scores]
        colors = [types[k]["color"] for k, v in sorted_scores]
        fig.add_trace(go.Bar(x=names, y=values, marker_color=colors))
        fig.update_layout(
            height=300,
            margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#fafafa", size=12),
            yaxis=dict(gridcolor="rgba(200,169,110,0.1)")
        )
        st.plotly_chart(fig, use_container_width=True)

        # 멘토별 매칭 점수 테이블
        st.markdown("**멘토/위인 매칭 점수**")
        all_matched = match_mentors(profile, top_n=10)
        for m in all_matched:
            st.markdown(f"{m['type_info']['emoji']} {m['name']} — `{m['match_score']}점`")

    # ─── 리더십 유형 분포 ───
    st.markdown("---")
    st.markdown("**리더십 유형 분포**")
    for type_key, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
        t = types[type_key]
        max_score = max(scores.values()) if max(scores.values()) > 0 else 1
        pct = score / max_score
        col_name, col_bar, col_score = st.columns([1, 4, 0.5])
        with col_name:
            st.markdown(f"{t['name']}")
        with col_bar:
            st.progress(pct)
        with col_score:
            st.markdown(f"**{score}**")

    # ─── 하단 버튼 ───
    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        if st.button(f"💬 {selected_mentor['name']}과 대화 시작하기",
                      use_container_width=True, type="primary"):
            st.session_state["selected_mentor_id"] = selected_mentor["id"]
            st.session_state["current_page"] = "멘토링 챗"
            st.rerun()
    with c2:
        if st.button("🔄 다시 진단하기", use_container_width=True):
            st.session_state.diag_answers = {}
            st.session_state.diag_page = 0
            for key in ["diagnosis_result", "result_selected_mentor"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

    # 결과 저장 버튼
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("📁 결과 저장 및 멘토링 시작하기", use_container_width=True, type="primary"):
        st.session_state["selected_mentor_id"] = selected_mentor["id"]
        st.session_state["current_page"] = "멘토링 챗"
        st.rerun()
