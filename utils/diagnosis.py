import json
from pathlib import Path

def load_questions():
    data_path = Path(__file__).parent.parent / "data" / "questions.json"
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)

def calculate_scores(answers: dict) -> dict:
    """answers: {question_id: choice_index(0~3)}"""
    questions_data = load_questions()
    questions = questions_data["questions"]
    scores = {"visionary": 0, "servant": 0, "transformational": 0, "emotional": 0, "democratic": 0}
    for question in questions:
        q_id = question["id"]
        if q_id in answers:
            idx = answers[q_id]
            if 0 <= idx < len(question["choices"]):
                for ltype, score in question["choices"][idx]["scores"].items():
                    scores[ltype] += score
    return scores

def get_profile(scores: dict) -> dict:
    sorted_types = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    primary_type = sorted_types[0][0]
    secondary_type = sorted_types[1][0]
    total = sum(scores.values())
    percentages = {k: round((v / total) * 100, 1) if total > 0 else 0 for k, v in scores.items()}
    return {
        "primary_type": primary_type,
        "secondary_type": secondary_type,
        "scores": scores,
        "percentages": percentages,
        "sorted_types": sorted_types
    }

def get_profile_description(primary: str, secondary: str) -> str:
    descriptions = {
        ("visionary", "servant"): "미래를 내다보면서도 구성원을 섬기는, 비전과 헌신의 균형을 갖춘 리더입니다.",
        ("visionary", "transformational"): "새로운 비전을 제시하고 과감한 변화를 주도하는 혁신 리더입니다.",
        ("visionary", "emotional"): "미래를 설계하면서도 사람들의 마음을 움직이는, 영감의 리더입니다.",
        ("visionary", "democratic"): "큰 그림을 그리면서도 모두의 의견을 존중하는, 참여형 비전 리더입니다.",
        ("servant", "visionary"): "다른 사람을 섬기면서도 미래 방향을 제시하는 겸손한 비전가입니다.",
        ("servant", "transformational"): "묵묵히 헌신하면서도 필요할 때 변화를 이끄는 행동하는 봉사자입니다.",
        ("servant", "emotional"): "깊은 공감과 헌신으로 주변 사람들을 성장시키는 돌봄의 리더입니다.",
        ("servant", "democratic"): "모두를 섬기면서 공정한 참여를 이끄는 포용의 리더입니다.",
        ("transformational", "visionary"): "세상을 바꾸는 비전과 실행력을 동시에 갖춘 변화의 선구자입니다.",
        ("transformational", "servant"): "사회 변혁을 추구하면서도 약자를 돌보는 따뜻한 혁명가입니다.",
        ("transformational", "emotional"): "변화의 필요성을 마음으로 느끼게 하는 감성적 변혁가입니다.",
        ("transformational", "democratic"): "변화를 주도하되 모두의 동의를 이끌어내는 합의형 변혁 리더입니다.",
        ("emotional", "visionary"): "사람들의 마음을 이해하면서 미래를 함께 그리는 감성적 비전가입니다.",
        ("emotional", "servant"): "깊은 공감으로 마음을 치유하고 성장을 돕는 따뜻한 멘토입니다.",
        ("emotional", "transformational"): "감정의 힘으로 변화를 이끄는 열정적인 소통가입니다.",
        ("emotional", "democratic"): "모든 사람의 감정을 존중하며 함께 결정하는 공감형 리더입니다.",
        ("democratic", "visionary"): "모두의 의견을 모아 새로운 미래를 설계하는 참여형 설계자입니다.",
        ("democratic", "servant"): "공정한 의사결정과 헌신으로 팀을 이끄는 민주적 봉사자입니다.",
        ("democratic", "transformational"): "합의를 통해 변화를 만들어가는 민주적 변혁가입니다.",
        ("democratic", "emotional"): "다양한 목소리에 공감하며 함께 결정하는 포용적 조정자입니다.",
    }
    return descriptions.get((primary, secondary), "독특한 리더십 조합을 가진 당신만의 리더십 스타일입니다.")
