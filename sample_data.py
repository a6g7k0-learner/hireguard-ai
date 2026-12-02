import pandas as pd

def load_sample_data():
    candidates = pd.DataFrame([
        {"candidate_id":"C001","candidate_name":"Aarav Sharma","role":"Python Developer","role_demand":"High","offer_ctc_lpa":12,"notice_days_remaining":45},
        {"candidate_id":"C002","candidate_name":"Diya Nair","role":"Data Analyst","role_demand":"Medium","offer_ctc_lpa":8,"notice_days_remaining":28},
        {"candidate_id":"C003","candidate_name":"Rohan Iyer","role":"Backend Engineer","role_demand":"High","offer_ctc_lpa":16,"notice_days_remaining":60},
        {"candidate_id":"C004","candidate_name":"Meera Das","role":"QA Engineer","role_demand":"Low","offer_ctc_lpa":7,"notice_days_remaining":18}
    ])
    now = pd.Timestamp.now().floor("h")
    interactions = pd.DataFrame([
        {"candidate_id":"C001","timestamp":now-pd.Timedelta(days=1),"channel":"Email","message":"Looking forward to joining. Please share onboarding details.","missed_meeting":False},
        {"candidate_id":"C001","timestamp":now,"channel":"WhatsApp","message":"Thanks, received the details.","missed_meeting":False},
        {"candidate_id":"C002","timestamp":now-pd.Timedelta(days=10),"channel":"Email","message":"I have a few questions about the salary and compensation package.","missed_meeting":False},
        {"candidate_id":"C002","timestamp":now-pd.Timedelta(days=2),"channel":"Call","message":"I am not sure about the transition timeline.","missed_meeting":True},
        {"candidate_id":"C003","timestamp":now-pd.Timedelta(days=12),"channel":"Email","message":"I have another offer and need to compare options.","missed_meeting":False},
        {"candidate_id":"C003","timestamp":now-pd.Timedelta(days=1),"channel":"Email","message":"I will get back to you.","missed_meeting":False},
        {"candidate_id":"C004","timestamp":now-pd.Timedelta(days=1),"channel":"Email","message":"Excited to join. Everything is clear.","missed_meeting":False}
    ])
    return candidates, interactions
