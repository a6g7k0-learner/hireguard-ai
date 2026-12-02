import re
import pandas as pd

def score_candidate(candidate, interactions):
    score, triggers, actions = 0, [], []
    if interactions is None or interactions.empty:
        return {"risk_score": None, "risk_level": "Insufficient data", "triggers": ["No interaction history"], "actions": ["Schedule a welcome check-in and collect engagement data"], "counter_offer_probability": None}
    logs = interactions.copy()
    logs["timestamp"] = pd.to_datetime(logs["timestamp"], errors="coerce")
    logs = logs.dropna(subset=["timestamp"]).sort_values("timestamp")
    if logs.empty:
        return {"risk_score": None, "risk_level": "Insufficient data", "triggers": ["No valid interaction timestamps"], "actions": ["Verify interaction records"], "counter_offer_probability": None}
    text = " ".join(logs["message"].fillna("").astype(str).str.lower())
    negated = bool(re.search(r"\b(no|not|never|don't|do not)\s+(have|received|got|considering)\s+(a\s+)?(competing\s+)?(offer|offers)\b", text))
    competing = bool(re.search(r"\b(competing offer|another offer|counter offer|other offer)\b", text)) and not negated
    if competing:
        score += 25; triggers.append("Possible competing offer"); actions.append("Arrange a supportive career and offer discussion")
    if any(w in text for w in ["salary", "compensation", "ctc", "pay package"]):
        score += 12; triggers.append("Compensation concern or question"); actions.append("Offer a transparent compensation discussion")
    if any(w in text for w in ["not sure", "having doubts", "unhappy", "concerned", "disappointed", "hesitant"]):
        score += 15; triggers.append("Negative or uncertain sentiment"); actions.append("Ask an empathetic manager to understand concerns")
    if len(logs) >= 2:
        gaps = logs["timestamp"].diff().dt.total_seconds().div(3600).dropna()
        max_gap = gaps.max() if not gaps.empty else 0
        if max_gap >= 72:
            score += 25; triggers.append("Response gap of 72+ hours"); actions.append("Send a personal check-in and offer a quick call")
        elif max_gap >= 48:
            score += 18; triggers.append("Response gap of 48–72 hours"); actions.append("Follow up through the candidate's preferred channel")
        elif max_gap >= 24:
            score += 10; triggers.append("Response gap of 24–48 hours"); actions.append("Send a low-pressure check-in")
    missed = int(logs.get("missed_meeting", pd.Series(False, index=logs.index)).fillna(False).astype(bool).sum())
    if missed:
        score += 20 if missed >= 2 else 10; triggers.append(f"{missed} missed meeting(s)"); actions.append("Reschedule with flexible timing and confirm availability")
    last = logs["timestamp"].max()
    now = pd.Timestamp.now(tz=last.tz) if last.tzinfo else pd.Timestamp.now()
    days_silent = max(0, (now - last).days)
    if days_silent >= 14:
        score += 25; triggers.append("No touchpoint for 14+ days"); actions.append("Escalate to a human-led retention conversation")
    elif days_silent >= 7:
        score += 15; triggers.append("No touchpoint for 7–13 days"); actions.append("Send a personalized welcome update")
    score = min(100, score)
    level = "High" if score >= 60 else "Medium" if score >= 30 else "Low"
    if not actions: actions = ["Continue regular onboarding updates and maintain a consistent point of contact"]
    demand = str(candidate.get("role_demand", "Medium")).lower()
    demand_add = {"low": 0, "medium": 5, "high": 10}.get(demand, 5)
    notice = float(candidate.get("notice_days_remaining", 30) or 30)
    probability = min(85, max(5, round(10 + .35 * notice + demand_add + (15 if competing else 0))))
    return {"risk_score": score, "risk_level": level, "triggers": triggers or ["No significant risk trigger detected"], "actions": actions, "counter_offer_probability": probability}

def manager_email(candidate, result):
    name = candidate.get("candidate_name", "there")
    actions = "; ".join(result.get("actions", []))
    return f"""Subject: Checking in and supporting your transition

Hi {name},

I hope you are doing well. We are excited about the possibility of you joining our team. I wanted to check how things are progressing with your transition and whether there is anything we can clarify or help make easier during your notice period.

If useful, we can arrange a short conversation with your future manager or a future teammate. Please feel free to share any questions or concerns at a time convenient for you.

Best regards,
Talent Acquisition Team

Internal suggested next step: {actions}
"""
