import streamlit as st

from database import initialize_database
from models import seed_sample_data
from lands import render_lands
from buyers import render_buyers
from sellers import render_sellers
from registrations import render_registrations
from investments import render_investments
from prediction import render_prediction
from reports import render_dashboard_overview


st.set_page_config(page_title="Land Investment Analytics Dashboard", page_icon="🏡", layout="wide")

initialize_database()
seed_sample_data()

st.title("🏡 Land Investment Analytics Dashboard")
st.caption("Professional land investment intelligence with portfolio analytics, management workflows, and AI-powered predictions.")

render_dashboard_overview()

tabs = st.tabs(["Lands", "Buyers", "Sellers", "Registrations", "Investments", "AI Predictions"])

with tabs[0]:
    render_lands()

with tabs[1]:
    render_buyers()

with tabs[2]:
    render_sellers()

with tabs[3]:
    render_registrations()

with tabs[4]:
    render_investments()

with tabs[5]:
    render_prediction()
