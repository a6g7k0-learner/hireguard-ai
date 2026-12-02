import pandas as pd
from agent import score_candidate, manager_email

def test_empty_logs_safe_failure():
    r = score_candidate({"notice_days_remaining":30}, pd.DataFrame())
    assert r["risk_level"] == "Insufficient data"
    assert r["risk_score"] is None

def test_competing_offer_detected():
    logs = pd.DataFrame([{"timestamp":pd.Timestamp.now(),"message":"I have another offer","missed_meeting":False}])
    assert "Possible competing offer" in score_candidate({"role_demand":"High"}, logs)["triggers"]

def test_negated_competing_offer_not_flagged():
    logs = pd.DataFrame([{"timestamp":pd.Timestamp.now(),"message":"I do not have a competing offer","missed_meeting":False}])
    assert "Possible competing offer" not in score_candidate({}, logs)["triggers"]

def test_personalized_email():
    email = manager_email({"candidate_name":"Asha"}, {"actions":["Call"]})
    assert "Hi Asha" in email
