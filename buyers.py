import streamlit as st

from database import get_connection


def add_buyer(data):
    conn = get_connection()
    conn.execute(
        "INSERT INTO buyers (full_name, phone, email, address) VALUES (?, ?, ?, ?)",
        (data["full_name"], data["phone"], data["email"], data["address"]),
    )
    conn.commit()
    conn.close()


def get_buyers():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM buyers ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def get_buyer_history(buyer_id):
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT r.registration_number, r.registration_date, l.land_name, l.district, l.current_market_price, r.total_cost
        FROM registrations r
        JOIN lands l ON l.id = r.land_id
        WHERE r.buyer_id = ?
        ORDER BY r.id DESC
        """,
        (buyer_id,),
    ).fetchall()
    conn.close()
    return rows


def render_buyers():
    st.subheader("Buyer Management")
    with st.form("add_buyer_form"):
        full_name = st.text_input("Full Name")
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        address = st.text_area("Address")
        submitted = st.form_submit_button("Add Buyer")
        if submitted:
            add_buyer({"full_name": full_name, "phone": phone, "email": email, "address": address})
            st.success("Buyer added successfully")
            st.rerun()

    buyers = get_buyers()
    if not buyers:
        st.info("No buyers found")
        return

    buyer_ids = [buyer["id"] for buyer in buyers]
    buyer_names = [buyer["full_name"] for buyer in buyers]
    selected_buyer = st.selectbox("Select buyer to view history", buyer_ids, format_func=lambda x: buyer_names[buyer_ids.index(x)])

    st.write("### Buyer History")
    history = get_buyer_history(selected_buyer)
    if history:
        st.dataframe(
            [
                {
                    "Registration": row["registration_number"],
                    "Date": row["registration_date"],
                    "Land": row["land_name"],
                    "District": row["district"],
                    "Market Price": row["current_market_price"],
                    "Total Cost": row["total_cost"],
                }
                for row in history
            ],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No purchase history available")

    st.write("### Buyers List")
    st.dataframe(
        [
            {
                "ID": buyer["id"],
                "Name": buyer["full_name"],
                "Phone": buyer["phone"],
                "Email": buyer["email"],
                "Address": buyer["address"],
            }
            for buyer in buyers
        ],
        use_container_width=True,
        hide_index=True,
    )
