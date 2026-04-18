import json
from pathlib import Path

def load_mentors():
    data_path = Path(__file__).parent.parent / "data" / "mentors.json"
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)

def match_mentors(profile: dict, top_n: int = 4) -> list:
    mentors_data = load_mentors()
    mentors = mentors_data["mentors"]
    leadership_types = mentors_data["leadership_types"]
    primary_type = profile["primary_type"]
    secondary_type = profile["secondary_type"]
    scored_mentors = []
    for mentor in mentors:
        match_score = 0
        if mentor["type"] == primary_type:
            match_score += 3
        if mentor["type"] == secondary_type:
            match_score += 2
        if match_score > 0:
            scored_mentors.append({
                **mentor,
                "match_score": match_score,
                "type_info": leadership_types[mentor["type"]]
            })
    scored_mentors.sort(key=lambda x: x["match_score"], reverse=True)
    return scored_mentors[:top_n]

def get_mentor_by_id(mentor_id: int) -> dict:
    mentors_data = load_mentors()
    for mentor in mentors_data["mentors"]:
        if mentor["id"] == mentor_id:
            mentor["type_info"] = mentors_data["leadership_types"][mentor["type"]]
            return mentor
    return None

def get_all_mentors_with_types() -> list:
    mentors_data = load_mentors()
    result = []
    for mentor in mentors_data["mentors"]:
        result.append({
            **mentor,
            "type_info": mentors_data["leadership_types"][mentor["type"]]
        })
    return result
