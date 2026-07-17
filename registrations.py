# cspell:ignore selectbox dataframe rerun subheader streamlit
import streamlit as st
from database import get_connection


def calculate_registration_cost(stamp_duty, registration_fee):
    return stamp_duty + registration_fee


def get_land_options():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, land_name FROM lands ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


def get_buyer_options():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, full_name FROM buyers ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


def get_seller_options():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, full_name FROM sellers ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


def add_registration(data):
    conn = get_connection()

    conn.execute(
        """
        INSERT INTO registrations
        (
            registration_number,
            registration_date,
            land_id,
            buyer_id,
            seller_id,
            stamp_duty,
            registration_fee,
            total_cost
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["registration_number"],
            data["registration_date"],
            data["land_id"],
            data["buyer_id"],
            data["seller_id"],
            data["stamp_duty"],
            data["registration_fee"],
            data["total_cost"]
        )
    )

    conn.commit()
    conn.close()


def get_registrations():
    conn = get_connection()

    rows = conn.execute(
        """
        SELECT
            r.id,
            r.registration_number,
            r.registration_date,
            l.land_name,
            b.full_name AS buyer_name,
            s.full_name AS seller_name,
            r.stamp_duty,
            r.registration_fee,
            r.total_cost
        FROM registrations r
        LEFT JOIN lands l ON l.id = r.land_id
        LEFT JOIN buyers b ON b.id = r.buyer_id
        LEFT JOIN sellers s ON s.id = r.seller_id
        ORDER BY r.id DESC
        """
    ).fetchall()

    conn.close()
    return rows


def render_registrations():

    st.subheader("Registration Module")

    land_rows = get_land_options()
    buyer_rows = get_buyer_options()
    seller_rows = get_seller_options()

    if not land_rows:
        st.warning("Please add Land records first.")
        return

    if not buyer_rows:
        st.warning("Please add Buyer records first.")
        return

    if not seller_rows:
        st.warning("Please add Seller records first.")
        return

    land_lookup = {row["id"]: row["land_name"] for row in land_rows}
    buyer_lookup = {row["id"]: row["full_name"] for row in buyer_rows}
    seller_lookup = {row["id"]: row["full_name"] for row in seller_rows}

    with st.form("registration_form"):

        registration_number = st.text_input(
            "Registration Number"
        )

        registration_date = st.date_input(
            "Registration Date"
        )

        land_id = st.selectbox(
            "Land",
            options=list(land_lookup.keys()),
            format_func=lambda x: land_lookup.get(x, "Unknown Land")
        )

        buyer_id = st.selectbox(
            "Buyer",
            options=list(buyer_lookup.keys()),
            format_func=lambda x: buyer_lookup.get(x, "Unknown Buyer")
        )

        seller_id = st.selectbox(
            "Seller",
            options=list(seller_lookup.keys()),
            format_func=lambda x: seller_lookup.get(x, "Unknown Seller")
        )

        stamp_duty = st.number_input(
            "Stamp Duty",
            min_value=0.0,
            step=1000.0
        )

        registration_fee = st.number_input(
            "Registration Fee",
            min_value=0.0,
            step=1000.0
        )

        total_cost = calculate_registration_cost(
            stamp_duty,
            registration_fee
        )

        st.metric(
            "Registration Cost",
            f"₹{total_cost:,.2f}"
        )

        submitted = st.form_submit_button(
            "Save Registration"
        )

        if submitted:

            add_registration(
                {
                    "registration_number": registration_number,
                    "registration_date": registration_date.strftime("%Y-%m-%d"),
                    "land_id": land_id,
                    "buyer_id": buyer_id,
                    "seller_id": seller_id,
                    "stamp_duty": stamp_duty,
                    "registration_fee": registration_fee,
                    "total_cost": total_cost
                }
            )

            st.success(
                "Registration Saved Successfully"
            )

            st.rerun()

    st.subheader("Registration Records")

    rows = get_registrations()

    if rows:

        data = []

        for row in rows:
            data.append(
                {
                    "ID": row["id"],
                    "Registration Number": row["registration_number"],
                    "Date": row["registration_date"],
                    "Land": row["land_name"],
                    "Buyer": row["buyer_name"],
                    "Seller": row["seller_name"],
                    "Stamp Duty": row["stamp_duty"],
                    "Registration Fee": row["registration_fee"],
                    "Total Cost": row["total_cost"]
                }
            )

        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No Registration Records Found")