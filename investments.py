import streamlit as st

from database import get_connection


def get_investment_rows():
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT i.id, l.land_name, l.district, i.purchase_price, i.current_market_price, i.profit, i.roi_percent
        FROM investments i
        JOIN lands l ON l.id = i.land_id
        ORDER BY i.id DESC
        """
    ).fetchall()
    conn.close()
    return rows


def render_investments():
    st.subheader("Investment Analytics")
    st.write("Compare purchase price, current value, profit and ROI for land holdings.")
    rows = get_investment_rows()
    st.dataframe(
        [
            {
                "ID": row["id"],
                "Land": row["land_name"],
                "District": row["district"],
                "Purchase": row["purchase_price"],
                "Current Market": row["current_market_price"],
                "Profit": row["profit"],
                "ROI": row["roi_percent"],
            }
            for row in rows
        ],
        use_container_width=True,
        hide_index=True,
    )
