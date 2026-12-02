import streamlit as st
import pandas as pd
import plotly.express as px
from agent import score_candidate, manager_email
from sample_data import load_sample_data

st.set_page_config(page_title="HireGuard AI", page_icon="🛡️", layout="wide")
st.title("🛡️ HireGuard AI")
st.caption("Post-offer candidate engagement and flight-risk decision support")
st.info("Demo uses synthetic candidate data. Risk scores are heuristic indicators, not validated probabilities. Human review is required; no hiring or employment decision is automated.")

sample_candidates, sample_logs = load_sample_data()
with st.sidebar:
    st.header("Data")
    uploaded = st.file_uploader("Upload candidates CSV (optional)", type=["csv"])
    if uploaded:
        candidates = pd.read_csv(uploaded)
        required = {"candidate_id","candidate_name","role","role_demand","offer_ctc_lpa","notice_days_remaining"}
        missing = required - set(candidates.columns)
        if missing:
            st.error("Missing required columns: " + ", ".join(sorted(missing)))
            st.stop()
        if candidates["candidate_id"].duplicated().any():
            st.error("Duplicate candidate_id values found. Please correct the file.")
            st.stop()
    else:
        candidates = sample_candidates

results = []
for _, c in candidates.iterrows():
    logs = sample_logs[sample_logs.candidate_id == c.candidate_id]
    result = score_candidate(c.to_dict(), logs)
    results.append({"candidate_id":c.candidate_id,"candidate_name":c.candidate_name,"role":c.role,"risk_score":result["risk_score"],"risk_level":result["risk_level"],"counter_offer_probability":result["counter_offer_probability"]})
risk_df = pd.DataFrame(results)
a,b,c,d = st.columns(4)
a.metric("Candidates", len(risk_df))
b.metric("High risk", int((risk_df.risk_level=="High").sum()))
c.metric("Medium risk", int((risk_df.risk_level=="Medium").sum()))
d.metric("Low risk", int((risk_df.risk_level=="Low").sum()))
st.subheader("Candidate risk overview")
st.dataframe(risk_df, use_container_width=True, hide_index=True)
left,right = st.columns(2)
with left:
    st.plotly_chart(px.histogram(risk_df, x="risk_level", color="risk_level", title="Risk level distribution"), use_container_width=True)
with right:
    st.plotly_chart(px.bar(risk_df, x="candidate_name", y="counter_offer_probability", title="Illustrative counter-offer probability (%)"), use_container_width=True)
st.subheader("Candidate deep dive")
selected = st.selectbox("Select candidate", candidates.candidate_id.tolist(), format_func=lambda x: candidates.loc[candidates.candidate_id==x,"candidate_name"].iloc[0])
row = candidates[candidates.candidate_id==selected].iloc[0]
logs = sample_logs[sample_logs.candidate_id==selected].sort_values("timestamp")
result = score_candidate(row.to_dict(), logs)
x,y,z = st.columns(3)
x.metric("Risk score", "N/A" if result["risk_score"] is None else f'{result["risk_score"]}/100')
y.metric("Risk category", result["risk_level"])
z.metric("Counter-offer estimate", "N/A" if result["counter_offer_probability"] is None else f'{result["counter_offer_probability"]}%')
st.markdown("**Detected triggers**")
for item in result["triggers"]: st.write("• " + item)
st.markdown("**Suggested retention actions**")
for item in result["actions"]: st.write("• " + item)
st.markdown("**Interaction history**")
st.dataframe(logs, use_container_width=True, hide_index=True)
st.markdown("**Manager email draft — review before sending**")
st.text_area("Draft", manager_email(row.to_dict(), result), height=260)
st.caption("Counter-offer estimate is a simple scenario heuristic based on notice duration, role demand and competing-offer signals; it is not a trained predictive model.")
