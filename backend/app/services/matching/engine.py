from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Any
import re

# Configurable weights
WEIGHTS = {
    "skills": 0.35,
    "interests": 0.25,
    "availability": 0.20,
    "experience": 0.10,
    "location": 0.10,
}

SKILL_SYNONYMS = {
    "teaching": {"tutoring", "mentoring", "training", "education"},
    "programming": {"coding", "software development", "web development", "python", "javascript"},
    "healthcare": {"medical", "first aid", "nursing", "health"},
    "communication": {"public speaking", "outreach", "presentation"},
    "event management": {"event planning", "coordination", "organizing"},
    "fundraising": {"donor outreach", "grant writing", "sponsorship"},
    "graphic design": {"design", "visual design", "branding"},
    "content writing": {"writing", "copywriting", "blogging"},
    "environmental awareness": {"sustainability", "conservation", "climate"},
    "social work": {"community support", "counseling", "case work"},
}

EXPERIENCE_RANK = {"beginner": 1, "intermediate": 2, "experienced": 3}


def normalize_skill(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[^a-z0-9\s\+/#-]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s


def expand_skill(skill: str) -> set[str]:
    base = normalize_skill(skill)
    expanded = {base}
    for k, vals in SKILL_SYNONYMS.items():
        if base == k or base in vals:
            expanded.add(k)
            expanded.update(vals)
    # loose token match
    for k, vals in SKILL_SYNONYMS.items():
        if k in base or base in k:
            expanded.add(k)
            expanded.update(vals)
    return {normalize_skill(x) for x in expanded}


def skill_match_score(volunteer_skills: List[str], required: List[str], preferred: List[str]) -> tuple[float, Dict[str, Any]]:
    vset_raw = [normalize_skill(s) for s in volunteer_skills if s.strip()]
    vexpanded: set[str] = set()
    for s in vset_raw:
        vexpanded |= expand_skill(s)

    req = [normalize_skill(s) for s in required if s.strip()]
    pref = [normalize_skill(s) for s in preferred if s.strip()]

    matched_required = []
    missing_required = []
    for s in req:
        if expand_skill(s) & vexpanded:
            matched_required.append(s)
        else:
            missing_required.append(s)

    matched_preferred = []
    for s in pref:
        if expand_skill(s) & vexpanded:
            matched_preferred.append(s)

    if req:
        req_score = len(matched_required) / len(req)
    else:
        req_score = 1.0 if vset_raw else 0.5
    pref_score = (len(matched_preferred) / len(pref)) if pref else 0.5
    # required dominates
    score = (0.8 * req_score + 0.2 * pref_score) * 100
    return score, {
        "matched_required": matched_required,
        "missing_required": missing_required,
        "matched_preferred": matched_preferred,
        "required_score": round(req_score * 100, 1),
        "preferred_score": round(pref_score * 100, 1),
    }


def interest_score(volunteer_interests: List[str], opportunity_cause: str, opportunity_desc: str = "") -> tuple[float, Dict[str, Any]]:
    vins = {normalize_skill(i) for i in volunteer_interests if i.strip()}
    cause = normalize_skill(opportunity_cause)
    desc = normalize_skill(opportunity_desc)
    matched = []
    for i in vins:
        if i and (i in cause or cause in i or i in desc):
            matched.append(i)
    # also map common cause keywords
    cause_keywords = set(cause.replace("&", " ").replace("/", " ").split())
    overlap = vins & cause_keywords
    for o in overlap:
        if o not in matched:
            matched.append(o)
    if not vins:
        score = 30.0
    elif matched:
        score = min(100.0, 60.0 + (len(matched) / max(1, len(vins))) * 40.0)
    elif cause in vins:
        score = 100.0
    else:
        score = 35.0
    return score, {"matched_interests": matched, "cause": opportunity_cause}


def availability_score(volunteer_days: List[str], volunteer_type: str | None, opp_start_day: str | None, opp_end_day: str | None) -> tuple[float, Dict[str, Any]]:
    vdays = {d.strip().lower() for d in volunteer_days if d}
    if not vdays:
        return 40.0, {"matched_days": [], "note": "No availability set"}
    opp_days = {d for d in [opp_start_day, opp_end_day] if d}
    # If no specific day info, give partial credit for having availability
    if not opp_days:
        return 75.0, {"matched_days": sorted(vdays), "note": "Opportunity schedule is flexible/unspecified"}
    matched = sorted(vdays & opp_days)
    if matched:
        return 100.0, {"matched_days": matched}
    # recurring volunteers get partial
    if (volunteer_type or "").lower() == "recurring":
        return 50.0, {"matched_days": [], "note": "No exact day match but volunteer is recurring"}
    return 20.0, {"matched_days": [], "note": "No overlapping availability"}


def experience_score(vol_level: str | None, required: str | None) -> tuple[float, Dict[str, Any]]:
    v = EXPERIENCE_RANK.get((vol_level or "beginner").strip().lower(), 1)
    r = EXPERIENCE_RANK.get((required or "beginner").strip().lower(), 1)
    if v >= r:
        # slight bonus for exact/overqualified but not penalize
        score = 100.0 if v == r else 95.0
        note = "Meets or exceeds requirement"
    elif v == r - 1:
        score = 60.0
        note = "Slightly below preferred experience; still a good learning fit"
    else:
        score = 30.0
        note = "Experience gap exists"
    return score, {"volunteer_level": vol_level or "Beginner", "required_level": required or "Beginner", "note": note}


def location_score(vol_city: str | None, opp_city: str | None, work_mode: str | None, preferred_mode: str | None) -> tuple[float, Dict[str, Any]]:
    vc = normalize_skill(vol_city or "")
    oc = normalize_skill(opp_city or "")
    wm = (work_mode or "onsite").lower()
    pm = (preferred_mode or "").lower()

    mode_match = True
    if pm and pm != "any":
        mode_match = pm == wm or wm == "hybrid" or pm == "hybrid"
    mode_score = 100.0 if mode_match else 40.0

    if wm == "remote":
        city_score = 100.0
        note = "Remote opportunity"
    elif vc and oc and vc == oc:
        city_score = 100.0
        note = "Same city"
    elif vc and oc:
        # simple heuristic: partial token overlap
        vtokens = set(vc.split())
        otokens = set(oc.split())
        city_score = 70.0 if vtokens & otokens else 35.0
        note = "Different city" if city_score < 70 else "Nearby/related location"
    else:
        city_score = 50.0
        note = "Location unspecified"

    score = 0.5 * mode_score + 0.5 * city_score
    return score, {"volunteer_city": vol_city, "opportunity_city": opp_city, "work_mode": wm, "preferred_mode": pm, "note": note}


def compute_match(volunteer: Dict[str, Any], opportunity: Dict[str, Any]) -> Dict[str, Any]:
    s_score, s_detail = skill_match_score(
        volunteer.get("skills", []),
        opportunity.get("required_skills", []),
        opportunity.get("preferred_skills", []),
    )
    i_score, i_detail = interest_score(
        volunteer.get("interests", []),
        opportunity.get("cause_category", ""),
        opportunity.get("description", ""),
    )
    a_score, a_detail = availability_score(
        volunteer.get("availability_days", []),
        volunteer.get("availability_type"),
        opportunity.get("start_day"),
        opportunity.get("end_day"),
    )
    e_score, e_detail = experience_score(
        volunteer.get("experience_level"),
        opportunity.get("experience_required"),
    )
    l_score, l_detail = location_score(
        volunteer.get("city"),
        opportunity.get("city") or opportunity.get("location"),
        opportunity.get("work_mode"),
        volunteer.get("preferred_work_mode"),
    )

    overall = (
        WEIGHTS["skills"] * s_score
        + WEIGHTS["interests"] * i_score
        + WEIGHTS["availability"] * a_score
        + WEIGHTS["experience"] * e_score
        + WEIGHTS["location"] * l_score
    )
    overall = round(max(0, min(100, overall)), 1)

    reasons = []
    if s_detail["matched_required"]:
        reasons.append(f"Your skills in {', '.join(s_detail['matched_required'][:3])} match the role requirements.")
    if s_detail["missing_required"]:
        reasons.append(f"Skills to strengthen: {', '.join(s_detail['missing_required'][:3])}.")
    if i_detail["matched_interests"]:
        reasons.append(f"Your interest in {', '.join(i_detail['matched_interests'][:2])} aligns with this cause.")
    if a_detail.get("matched_days"):
        reasons.append(f"Your availability on {', '.join(a_detail['matched_days'][:3])} fits the schedule.")
    else:
        reasons.append(a_detail.get("note", "Availability is partially compatible."))
    if l_detail.get("note"):
        reasons.append(f"Location: {l_detail['note']}.")
    reasons.append(e_detail.get("note", ""))

    explanation = " ".join([r for r in reasons if r])

    suggestions = []
    for ms in s_detail["missing_required"][:3]:
        suggestions.append(f"Consider building experience in {ms} to improve fit.")
    if overall < 70:
        suggestions.append("Update your profile with more skills and availability details for better matches.")
    if not volunteer.get("availability_days"):
        suggestions.append("Add your weekly availability to improve scheduling matches.")

    return {
        "score": overall,
        "breakdown": {
            "skills": round(s_score, 1),
            "interests": round(i_score, 1),
            "availability": round(a_score, 1),
            "experience": round(e_score, 1),
            "location": round(l_score, 1),
            "weights": WEIGHTS,
        },
        "details": {
            "skills": s_detail,
            "interests": i_detail,
            "availability": a_detail,
            "experience": e_detail,
            "location": l_detail,
        },
        "explanation": explanation,
        "suggestions": suggestions,
    }
