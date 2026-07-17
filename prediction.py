import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

from database import get_connection


def get_training_data():
    conn = get_connection()
    rows = conn.execute("SELECT purchase_price, current_market_price FROM lands").fetchall()
    conn.close()
    df = pd.DataFrame(rows, columns=["purchase_price", "current_market_price"])
    return df


def train_model():
    df = get_training_data()
    X = df[["purchase_price"]]
    y = df["current_market_price"]
    model = LinearRegression()
    model.fit(X, y)
    score = r2_score(y, model.predict(X))
    return model, score


def predict_future_prices(purchase_price):
    model, score = train_model()
    future_years = [1, 3, 5]
    predictions = []
    for years in future_years:
        predicted = model.predict([[purchase_price]])[0] * (1 + 0.08 * years)
        predictions.append((years, round(float(predicted), 2)))
    return predictions, score


def get_area_ranking():
    conn = get_connection()
    rows = conn.execute(
        "SELECT district, AVG(current_market_price) as avg_price, COUNT(*) as land_count FROM lands GROUP BY district ORDER BY avg_price DESC"
    ).fetchall()
    conn.close()
    return [{"District": row["district"], "Avg Market Price": round(row["avg_price"], 2), "Land Count": row["land_count"]} for row in rows]


def render_prediction():
    st.subheader("AI Prediction Module")
    st.write("Predict future price trends using a simple regression model trained on historical land values.")

    purchase_price = st.number_input("Enter purchase price for a land parcel", min_value=0.0, step=100000.0)
    if st.button("Generate Prediction"):
        predictions, score = predict_future_prices(purchase_price)
        st.success(f"Model accuracy score: {score:.2f}")
        prediction_df = pd.DataFrame(predictions, columns=["Years", "Projected Price"])
        st.plotly_chart(go.Figure([go.Scatter(x=prediction_df["Years"], y=prediction_df["Projected Price"], mode="lines+markers")]).update_layout(title="Future Price Projection", xaxis_title="Years", yaxis_title="Projected Price"), use_container_width=True)
        for years, value in predictions:
            st.metric(f"{years} Year Projection", f"₹{value:,.2f}")

    st.write("### Top Investment Areas")
    area_df = pd.DataFrame(get_area_ranking())
    if not area_df.empty:
        st.plotly_chart(px.bar(area_df, x="District", y="Avg Market Price", color="District", title="Top Investment Areas"), use_container_width=True)

    st.write("### District Growth Analysis")
    conn = get_connection()
    rows = conn.execute("SELECT district, COUNT(*) as count FROM lands GROUP BY district ORDER BY count DESC").fetchall()
    conn.close()
    growth_df = pd.DataFrame([{"District": row["district"], "Land Count": row["count"]} for row in rows])
    if not growth_df.empty:
        st.plotly_chart(px.bar(growth_df, x="District", y="Land Count", title="District Growth Analysis"), use_container_width=True)
    st.dataframe(growth_df, use_container_width=True, hide_index=True)
