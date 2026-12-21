
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
from difflib import SequenceMatcher
import os
import uuid

# PAGE SETTINGS
st.set_page_config(
    page_title="Lost & Found Smart Helper",
    page_icon="🔎",
    layout="wide"
)

# DATABASE CONNECTION
conn = sqlite3.connect(
    "lost_found.db",
    check_same_thread=False
)

cursor = conn.cursor()

# CREATE TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    status TEXT,
    name TEXT,
    category TEXT,
    location TEXT,
    description TEXT,
    contact TEXT,
    date TEXT
)
""")

conn.commit()

# PHOTO UPLOAD FOLDER
os.makedirs("uploads", exist_ok=True)

# ADD PHOTO COLUMN IF NOT EXISTS
columns = [
    row[1] for row in cursor.execute(
        "PRAGMA table_info(items)"
    ).fetchall()
]

if "image_path" not in columns:
    cursor.execute(
        "ALTER TABLE items ADD COLUMN image_path TEXT"
    )
    conn.commit()

# CUSTOM CSS
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#10172a,#202b46);
}
h1,h2,h3,p,label {
    color: white !important;
}
div[data-testid="stMetric"] {
    background: #263653;
    padding: 18px;
    border-radius: 14px;
}
</style>
""", unsafe_allow_html=True)

# TITLE
st.title("🔎 Lost & Found Smart Helper")
st.caption("Helping people find their lost belongings.")

# LOAD DATA
df = pd.read_sql_query(
    "SELECT * FROM items ORDER BY id DESC",
    conn
)

# DASHBOARD KPI
c1, c2, c3 = st.columns(3)

c1.metric("Total Reports", len(df))
c2.metric("Lost Items", len(df[df["status"] == "Lost"]))
c3.metric("Found Items", len(df[df["status"] == "Found"]))

st.divider()

# SIDEBAR MENU
menu = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "📝 Report Item",
        "🔍 Search Items",
        "🤝 Smart Matches"
    ]
)

# HOME PAGE
if menu == "🏠 Home":

    st.header("Welcome to Lost & Found!")
    st.write("Helping people reunite with their belongings.")

    a, b, c = st.columns(3)

    a.info("📝 Report lost or found items")
    b.info("🔍 Search reported belongings")
    c.info("🤝 Find possible matches")

# REPORT ITEM PAGE
elif menu == "📝 Report Item":

    st.header("📝 Submit Your Report")

    with st.form("report_form"):

        status = st.selectbox(
            "Report Type",
            ["Lost", "Found"]
        )

        name = st.text_input("Item Name")

        category = st.selectbox(
            "Category",
            [
                "Mobile", "Wallet", "ID Card",
                "Keys", "Bag", "Laptop", "Other"
            ]
        )

        location = st.text_input("Location")

        description = st.text_area("Description")

        uploaded_photo = st.file_uploader(
            "📸 Upload Item Photo",
            type=["jpg", "jpeg", "png"],
            help="Upload a clear photo of your lost or found item"
        )

        contact = st.text_input("Contact Information")

        submit = st.form_submit_button("Submit Report")

        if submit:

            if name and location and description and contact:

                # SAVE PHOTO
                photo_path = None

                if uploaded_photo is not None:

                    photo_extension = os.path.splitext(
                        uploaded_photo.name
                    )[1]

                    photo_name = str(uuid.uuid4()) + photo_extension

                    photo_path = os.path.join(
                        "uploads",
                        photo_name
                    )

                    with open(photo_path, "wb") as file:
                        file.write(uploaded_photo.getbuffer())

                # SAVE REPORT IN DATABASE
                cursor.execute("""
                INSERT INTO items
                (status, name, category, location,
                 description, contact, date, image_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    status,
                    name,
                    category,
                    location,
                    description,
                    contact,
                    datetime.now().strftime("%d-%m-%Y"),
                    photo_path
                ))

                conn.commit()

                st.success("Report saved successfully!")

                st.rerun()

            else:
                st.error("Please fill all fields.")

# SEARCH ITEMS PAGE
elif menu == "🔍 Search Items":

    st.header("🔍 Search Reports")

    search = st.text_input("Search item name")

    category = st.selectbox(
        "Category",
        [
            "All", "Mobile", "Wallet", "ID Card",
            "Keys", "Bag", "Laptop", "Other"
        ]
    )

    results = df.copy()

    if search:
        results = results[
            results["name"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if category != "All":
        results = results[
            results["category"] == category
        ]

    if not results.empty:

        for _, item in results.iterrows():

            with st.container(border=True):

                st.subheader("📦 " + str(item["name"]))

                st.write("Status:", item["status"])
                st.write("Category:", item["category"])
                st.write("Location:", item["location"])
                st.write("Description:", item["description"])
                st.write("Date:", item["date"])

                # SHOW ITEM PHOTO
                image_path = item.get("image_path")

                if pd.notna(image_path) and image_path:
                    if os.path.exists(image_path):
                        st.image(
                            image_path,
                            caption="Item Photo",
                            width=250
                        )

    else:
        st.info("No matching items found.")

# SMART MATCHES PAGE
elif menu == "🤝 Smart Matches":

    st.header("🤝 Smart Matching System")

    lost_items = df[df["status"] == "Lost"]
    found_items = df[df["status"] == "Found"]

    matches = []

    for _, lost_item in lost_items.iterrows():

        for _, found_item in found_items.iterrows():

            if lost_item["category"] == found_item["category"]:

                name_score = SequenceMatcher(
                    None,
                    str(lost_item["name"]).lower(),
                    str(found_item["name"]).lower()
                ).ratio()

                location_score = SequenceMatcher(
                    None,
                    str(lost_item["location"]).lower(),
                    str(found_item["location"]).lower()
                ).ratio()

                score = (
                    name_score * 0.8 +
                    location_score * 0.2
                )

                if score >= 0.45:
                    matches.append(
                        (lost_item, found_item, score)
                    )

    if matches:

        matches.sort(
            key=lambda x: x[2],
            reverse=True
        )

        for lost_item, found_item, score in matches:

            with st.container(border=True):

                st.subheader("✨ Possible Match!")

                col1, col2 = st.columns(2)

                with col1:

                    st.success("🔴 LOST")

                    st.write("Item:", lost_item["name"])
                    st.write("Location:", lost_item["location"])

                    if pd.notna(lost_item.get("image_path")):
                        path = lost_item["image_path"]

                        if path and os.path.exists(path):
                            st.image(path, width=200)

                with col2:

                    st.success("🟢 FOUND")

                    st.write("Item:", found_item["name"])
                    st.write("Location:", found_item["location"])

                    if pd.notna(found_item.get("image_path")):
                        path = found_item["image_path"]

                        if path and os.path.exists(path):
                            st.image(path, width=200)

                st.progress(float(score))

                st.write(
                    f"Similarity: {score * 100:.1f}%"
                )

    else:
        st.info("No possible matches found yet.")

# FOOTER
st.divider()

st.caption(
    "Lost & Found Smart Helper | Python Project"
)
