import streamlit as st
from utils.auth import get_all_users
from utils.matching import load_mentors
import plotly.graph_objects as go
import plotly.express as px
from collections import Counter

def render():
    users = get_all_users()
    mentors_data = load_mentors()
    types = mentors_data["leadership_types"]

    st.markdown("### ⚫ 관리자 페이지")

    if not users:
        st.info("아직 등록된 사용자가 없습니다.")
        return

    # 관리자 제외 학생 데이터만
    students = {k: v for k, v in users.items() if not v.get("is_admin", False)}

    # ─── 전체 요약 ───
    total_students = len(students)
    total_diagnoses = sum(len(u.get("diagnosis_history", [])) for u in students.values())
    total_chats = sum(len(u.get("chat_history", [])) for u in students.values())
    total_messages = sum(
        sum(c.get("message_count", 0) for c in u.get("chat_history", []))
        for u in students.values()
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{total_students}</div><div class="stat-label">전체 학생</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{total_diagnoses}</div><div class="stat-label">진단 횟수</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{total_chats}</div><div class="stat-label">대화 세션</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{total_messages}</div><div class="stat-label">총 메시지</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    # ─── 탭 구성 ───
    tab_users, tab_types, tab_mentors, tab_chats, tab_age = st.tabs([
        "👥 사용자 목록", "📊 유형 분석", "👑 멘토 통계", "💬 대화 분석", "📈 연령 분석"
    ])

    # ─── 사용자 목록 ───
    with tab_users:
        st.markdown("**• 사용자 리스트**")

        # 테이블 헤더
        col_id, col_name, col_age, col_type, col_diag, col_chat = st.columns([1.5, 1.5, 0.8, 1, 0.8, 0.8])
        with col_id:
            st.markdown("**ID**")
        with col_name:
            st.markdown("**이름**")
        with col_age:
            st.markdown("**나이**")
        with col_type:
            st.markdown("**리더십 유형**")
        with col_diag:
            st.markdown("**진단**")
        with col_chat:
            st.markdown("**대화**")

        st.markdown("---")

        # 검색/필터
        search = st.text_input("🔍 이름 또는 ID 검색", placeholder="검색어 입력...")

        for username, data in sorted(students.items()):
            name = data.get("name", username)
            if search and search.lower() not in username.lower() and search.lower() not in name.lower():
                continue

            diag_count = len(data.get("diagnosis_history", []))
            chat_count = len(data.get("chat_history", []))
            age = data.get("age", "-")
            ptype = data.get("primary_type_name", "-")

            col_id, col_name, col_age, col_type, col_diag, col_chat = st.columns([1.5, 1.5, 0.8, 1, 0.8, 0.8])
            with col_id:
                st.markdown(f"⚫ {username}")
            with col_name:
                st.markdown(f"{name}")
            with col_age:
                st.markdown(f"{age}세")
            with col_type:
                st.markdown(f"{ptype}")
            with col_diag:
                st.markdown(f"{diag_count}")
            with col_chat:
                st.markdown(f"{chat_count}")

    # ─── 유형 분석 ───
    with tab_types:
        st.markdown("**• 리더십 유형별 분포**")

        type_counts = Counter()
        for u in students.values():
            pt = u.get("primary_type_name", "")
            if pt:
                type_counts[pt] += 1

        if type_counts:
            names = list(type_counts.keys())
            values = list(type_counts.values())
            colors = []
            for name in names:
                for k, v in types.items():
                    if v["name"] == name:
                        colors.append(v["color"])
                        break

            # 파이 차트
            fig_pie = go.Figure(data=[go.Pie(
                labels=names, values=values,
                marker_colors=colors,
                hole=0.4,
                textinfo="label+value+percent",
                textfont=dict(size=14)
            )])
            fig_pie.update_layout(
                title="리더십 유형 비율",
                height=400,
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#fafafa")
            )
            st.plotly_chart(fig_pie, use_container_width=True)

            # 바 차트
            fig_bar = go.Figure(data=[go.Bar(
                x=names, y=values, marker_color=colors,
                text=values, textposition="auto"
            )])
            fig_bar.update_layout(
                title="유형별 학생 수",
                height=350,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#fafafa"),
                yaxis=dict(gridcolor="rgba(200,169,110,0.1)")
            )
            st.plotly_chart(fig_bar, use_container_width=True)

    # ─── 멘토 통계 ───
    with tab_mentors:
        st.markdown("**• 인기 멘토 TOP 20**")

        mentor_counts = Counter()
        mentor_msg_counts = Counter()
        for u in students.values():
            for chat in u.get("chat_history", []):
                mn = chat.get("mentor_name", "")
                mentor_counts[mn] += 1
                mentor_msg_counts[mn] += chat.get("message_count", 0)

        if mentor_counts:
            sorted_mentors = mentor_counts.most_common(20)
            m_names = [m[0] for m in sorted_mentors]
            m_values = [m[1] for m in sorted_mentors]

            # 멘토별 대화 횟수
            fig_mentor = go.Figure(data=[go.Bar(
                y=m_names[::-1], x=m_values[::-1],
                orientation='h',
                marker_color='#c8a96e',
                text=m_values[::-1], textposition="auto"
            )])
            fig_mentor.update_layout(
                title="멘토별 대화 세션 수",
                height=600,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#fafafa"),
                xaxis=dict(gridcolor="rgba(200,169,110,0.1)")
            )
            st.plotly_chart(fig_mentor, use_container_width=True)

            # 멘토별 메시지 수
            st.markdown("**• 멘토별 총 메시지 수**")
            sorted_msgs = mentor_msg_counts.most_common(20)
            msg_names = [m[0] for m in sorted_msgs]
            msg_values = [m[1] for m in sorted_msgs]

            fig_msg = go.Figure(data=[go.Bar(
                y=msg_names[::-1], x=msg_values[::-1],
                orientation='h',
                marker_color='#00B894',
                text=msg_values[::-1], textposition="auto"
            )])
            fig_msg.update_layout(
                title="멘토별 총 메시지 수",
                height=600,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#fafafa"),
                xaxis=dict(gridcolor="rgba(200,169,110,0.1)")
            )
            st.plotly_chart(fig_msg, use_container_width=True)

    # ─── 대화 분석 ───
    with tab_chats:
        st.markdown("**• 대화 내용 분석**")

        # 전체 질문 수집
        all_questions = []
        all_topics = Counter()
        mentor_questions = {}

        for u in students.values():
            for chat in u.get("chat_history", []):
                mn = chat.get("mentor_name", "")
                if mn not in mentor_questions:
                    mentor_questions[mn] = []

                for msg in chat.get("messages", []):
                    if msg["role"] == "user":
                        q = msg["content"]
                        all_questions.append(q)
                        mentor_questions[mn].append(q)

                        # 토픽 분류
                        if any(k in q for k in ["리더", "이끌", "팀"]):
                            all_topics["리더십/팀워크"] += 1
                        if any(k in q for k in ["갈등", "다투", "싸움", "해결"]):
                            all_topics["갈등 해결"] += 1
                        if any(k in q for k in ["꿈", "미래", "진로", "목표"]):
                            all_topics["꿈/진로"] += 1
                        if any(k in q for k in ["두려", "불안", "걱정", "무서"]):
                            all_topics["두려움 극복"] += 1
                        if any(k in q for k in ["AI", "기술", "인공지능"]):
                            all_topics["AI/기술"] += 1
                        if any(k in q for k in ["자존감", "자신감", "사랑"]):
                            all_topics["자존감/자기애"] += 1
                        if any(k in q for k in ["용서", "차별", "부당", "불공정"]):
                            all_topics["정의/공정"] += 1
                        if any(k in q for k in ["실패", "포기", "힘들"]):
                            all_topics["실패/극복"] += 1
                        if any(k in q for k in ["공부", "교육", "배움"]):
                            all_topics["학습/교육"] += 1
                        if any(k in q for k in ["친구", "관계", "SNS"]):
                            all_topics["또래관계"] += 1

        # 대화 토픽 분포
        if all_topics:
            sorted_topics = all_topics.most_common(10)
            topic_names = [t[0] for t in sorted_topics]
            topic_values = [t[1] for t in sorted_topics]

            fig_topics = go.Figure(data=[go.Bar(
                x=topic_names, y=topic_values,
                marker_color='#6C5CE7',
                text=topic_values, textposition="auto"
            )])
            fig_topics.update_layout(
                title=f"대화 토픽 분포 (전체 질문 {len(all_questions)}개)",
                height=400,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#fafafa"),
                yaxis=dict(gridcolor="rgba(200,169,110,0.1)")
            )
            st.plotly_chart(fig_topics, use_container_width=True)

        # 자주 묻는 질문 TOP 10
        st.markdown("**• 가장 많이 한 질문 TOP 10**")
        q_counts = Counter(all_questions)
        for i, (q, c) in enumerate(q_counts.most_common(10)):
            st.markdown(f"{i+1}. **\"{q}\"** — {c}회")

        # 멘토별 질문 내용
        st.markdown("---")
        st.markdown("**• 멘토별 받은 질문**")
        selected_mentor = st.selectbox(
            "멘토 선택",
            options=sorted(mentor_questions.keys())
        )
        if selected_mentor and mentor_questions[selected_mentor]:
            st.markdown(f"**{selected_mentor}**에게 들어온 질문 ({len(mentor_questions[selected_mentor])}개):")
            q_counter = Counter(mentor_questions[selected_mentor])
            for q, c in q_counter.most_common(10):
                st.markdown(f"• \"{q}\" ({c}회)")

    # ─── 연령 분석 ───
    with tab_age:
        st.markdown("**• 연령대별 분석**")

        age_dist = Counter()
        age_type = {}  # {age: {type: count}}
        age_mentor = {}  # {age: {mentor: count}}

        for u in students.values():
            age = u.get("age", 0)
            ptype = u.get("primary_type_name", "")
            age_dist[age] += 1

            if age not in age_type:
                age_type[age] = Counter()
            age_type[age][ptype] += 1

            if age not in age_mentor:
                age_mentor[age] = Counter()
            for chat in u.get("chat_history", []):
                age_mentor[age][chat.get("mentor_name", "")] += 1

        # 연령 분포
        if age_dist:
            ages = sorted(age_dist.keys())
            age_values = [age_dist[a] for a in ages]
            age_labels = [f"{a}세" for a in ages]

            fig_age = go.Figure(data=[go.Bar(
                x=age_labels, y=age_values,
                marker_color='#E17055',
                text=age_values, textposition="auto"
            )])
            fig_age.update_layout(
                title="연령별 학생 수",
                height=350,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#fafafa"),
                yaxis=dict(gridcolor="rgba(200,169,110,0.1)")
            )
            st.plotly_chart(fig_age, use_container_width=True)

        # 연령별 리더십 유형 분포
        st.markdown("**• 연령별 리더십 유형 분포**")
        if age_type:
            all_type_names = sorted(set(t for counts in age_type.values() for t in counts.keys()))
            type_colors = {}
            for k, v in types.items():
                type_colors[v["name"]] = v["color"]

            fig_stacked = go.Figure()
            for tname in all_type_names:
                y_vals = [age_type.get(a, Counter()).get(tname, 0) for a in ages]
                fig_stacked.add_trace(go.Bar(
                    name=tname, x=age_labels, y=y_vals,
                    marker_color=type_colors.get(tname, "#888")
                ))
            fig_stacked.update_layout(
                barmode='stack',
                title="연령별 리더십 유형",
                height=400,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#fafafa"),
                yaxis=dict(gridcolor="rgba(200,169,110,0.1)"),
                legend=dict(orientation="h", y=-0.15)
            )
            st.plotly_chart(fig_stacked, use_container_width=True)

        # 연령별 인기 멘토
        st.markdown("**• 연령별 인기 멘토 TOP 3**")
        for age in sorted(age_mentor.keys()):
            top3 = age_mentor[age].most_common(3)
            top3_str = ", ".join(f"{m}({c}회)" for m, c in top3)
            st.markdown(f"**{age}세**: {top3_str}")
