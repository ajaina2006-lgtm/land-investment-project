import streamlit as st

from database import get_connection


def add_seller(data):
    conn = get_connection()
    conn.execute(
        "INSERT INTO sellers (full_name, phone, email, address) VALUES (?, ?, ?, ?)",
        (data["full_name"], data["phone"], data["email"], data["address"]),
    )
    conn.commit()
    conn.close()


def get_sellers():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM sellers ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def get_sold_land_details(seller_id):
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT r.registration_number, r.registration_date, l.land_name, l.district, l.current_market_price, r.total_cost
        FROM registrations r
        JOIN lands l ON l.id = r.land_id
        WHERE r.seller_id = ?
        ORDER BY r.id DESC
        """,
        (seller_id,),
    ).fetchall()
    conn.close()
    return rows


def render_sellers():
    st.subheader("Seller Management")
    with st.form("add_seller_form"):
        full_name = st.text_input("Full Name")
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        address = st.text_area("Address")
        submitted = st.form_submit_button("Add Seller")
        if submitted:
            add_seller({"full_name": full_name, "phone": phone, "email": email, "address": address})
            st.success("Seller added successfully")
            st.rerun()

    sellers = get_sellers()
    if not sellers:
        st.info("No sellers found")
        return

    seller_ids = [seller["id"] for seller in sellers]
    seller_names = [seller["full_name"] for seller in sellers]
    selected_seller = st.selectbox("Select seller to view sold land details", seller_ids, format_func=lambda x: seller_names[seller_ids.index(x)])

    st.write("### Sold Land Details")
    sold_lands = get_sold_land_details(selected_seller)
    if sold_lands:
        st.dataframe(
            [
                {
                    "Registration": row["registration_number"],
                    "Date": row["registration_date"],
                    "Land": row["land_name"],
                    "District": row["district"],
                    "Current Value": row["current_market_price"],
                    "Total Cost": row["total_cost"],
                }
                for row in sold_lands
            ],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No sold land details available")

    st.write("### Sellers List")
    st.dataframe(
        [
            {
                "ID": seller["id"],
                "Name": seller["full_name"],
                "Phone": seller["phone"],
                "Email": seller["email"],
                "Address": seller["address"],
            }
            for seller in sellers
        ],
        use_container_width=True,
        hide_index=True,
    )
