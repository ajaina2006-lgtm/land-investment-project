import streamlit as st

from database import get_connection


def get_lands(search_text=""):
    conn = get_connection()
    if search_text:
        query = """
            SELECT * FROM lands
            WHERE land_name LIKE ? OR district LIKE ? OR status LIKE ?
            ORDER BY id DESC
        """
        like = f"%{search_text}%"
        rows = conn.execute(query, (like, like, like)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM lands ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def sync_investment(land_id, purchase_price, current_market_price):
    conn = get_connection()
    profit = current_market_price - purchase_price
    roi = (profit / purchase_price * 100) if purchase_price else 0.0
    existing = conn.execute("SELECT id FROM investments WHERE land_id = ?", (land_id,)).fetchone()
    if existing:
        conn.execute(
            "UPDATE investments SET purchase_price=?, current_market_price=?, profit=?, roi_percent=? WHERE land_id=?",
            (purchase_price, current_market_price, profit, roi, land_id),
        )
    else:
        conn.execute(
            "INSERT INTO investments (land_id, purchase_price, current_market_price, profit, roi_percent) VALUES (?, ?, ?, ?, ?)",
            (land_id, purchase_price, current_market_price, profit, roi),
        )
    conn.commit()
    conn.close()


def add_land(data):
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO lands (land_name, district, area_sqft, purchase_price, current_market_price, status, description)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["land_name"],
            data["district"],
            data["area_sqft"],
            data["purchase_price"],
            data["current_market_price"],
            data["status"],
            data["description"],
        ),
    )
    conn.commit()
    conn.close()
    sync_investment(cursor.lastrowid, data["purchase_price"], data["current_market_price"])


def update_land(land_id, data):
    conn = get_connection()
    conn.execute(
        """
        UPDATE lands
        SET land_name=?, district=?, area_sqft=?, purchase_price=?, current_market_price=?, status=?, description=?
        WHERE id=?
        """,
        (
            data["land_name"],
            data["district"],
            data["area_sqft"],
            data["purchase_price"],
            data["current_market_price"],
            data["status"],
            data["description"],
            land_id,
        ),
    )
    conn.commit()
    conn.close()
    sync_investment(land_id, data["purchase_price"], data["current_market_price"])


def delete_land(land_id):
    conn = get_connection()
    conn.execute("DELETE FROM investments WHERE land_id=?", (land_id,))
    conn.execute("DELETE FROM lands WHERE id=?", (land_id,))
    conn.commit()
    conn.close()


def render_lands():
    st.subheader("Land Management")
    st.write("Track all land parcels, update their market values, and monitor status.")

    with st.expander("Add Land Details", expanded=True):
        with st.form("add_land_form"):
            col1, col2 = st.columns(2)
            with col1:
                land_name = st.text_input("Land Name")
                district = st.text_input("District")
                area_sqft = st.number_input("Area (sqft)", min_value=0.0, step=100.0)
            with col2:
                purchase_price = st.number_input("Purchase Price", min_value=0.0, step=100000.0)
                current_market_price = st.number_input("Current Market Price", min_value=0.0, step=100000.0)
                status = st.selectbox("Status", ["Available", "Sold", "Pending"])
            description = st.text_area("Description")
            submitted = st.form_submit_button("Save Land")
            if submitted:
                add_land(
                    {
                        "land_name": land_name,
                        "district": district,
                        "area_sqft": area_sqft,
                        "purchase_price": purchase_price,
                        "current_market_price": current_market_price,
                        "status": status,
                        "description": description,
                    }
                )
                st.success("Land added successfully")
                st.rerun()

    search_text = st.text_input("Search land records")
    rows = get_lands(search_text)

    st.dataframe(
        [
            {
                "ID": row["id"],
                "Land": row["land_name"],
                "District": row["district"],
                "Area": row["area_sqft"],
                "Purchase": row["purchase_price"],
                "Market": row["current_market_price"],
                "Status": row["status"],
            }
            for row in rows
        ],
        use_container_width=True,
        hide_index=True,
    )

    if rows:
        selected = st.selectbox("Edit or delete a land record", [row["id"] for row in rows], format_func=lambda x: next(row["land_name"] for row in rows if row["id"] == x))
        land_row = next(row for row in rows if row["id"] == selected)
        with st.expander("Edit Land Details"):
            with st.form("edit_land_form"):
                col1, col2 = st.columns(2)
                with col1:
                    land_name = st.text_input("Land Name", value=land_row["land_name"])
                    district = st.text_input("District", value=land_row["district"])
                    area_sqft = st.number_input("Area (sqft)", min_value=0.0, step=100.0, value=float(land_row["area_sqft"]))
                with col2:
                    purchase_price = st.number_input("Purchase Price", min_value=0.0, step=100000.0, value=float(land_row["purchase_price"]))
                    current_market_price = st.number_input("Current Market Price", min_value=0.0, step=100000.0, value=float(land_row["current_market_price"]))
                    status = st.selectbox("Status", ["Available", "Sold", "Pending"], index=["Available", "Sold", "Pending"].index(land_row["status"]))
                description = st.text_area("Description", value=land_row["description"] or "")
                submitted = st.form_submit_button("Update Land")
                if submitted:
                    update_land(
                        selected,
                        {
                            "land_name": land_name,
                            "district": district,
                            "area_sqft": area_sqft,
                            "purchase_price": purchase_price,
                            "current_market_price": current_market_price,
                            "status": status,
                            "description": description,
                        },
                    )
                    st.success("Land updated successfully")
                    st.rerun()

        if st.button("Delete Selected Land"):
            delete_land(selected)
            st.success("Land deleted")
            st.rerun()
