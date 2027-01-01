import streamlit as st
import sqlite3
import pandas as pd
from datetime import date
from io import BytesIO

st.set_page_config(page_title="Transport ERP", layout="wide")

st.markdown("""
<style>
.block-container {padding: 1.5rem 0.5rem !important; max-width: 100% !important;}
div.stButton > button {height: 50px; font-size: 15px; font-weight: bold; width: 100% !important;}
</style>
""", unsafe_allow_html=True)

conn = sqlite3.connect("transport.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    truck_no TEXT, owner TEXT, driver TEXT, driver_phone TEXT)""")

cur.execute("""CREATE TABLE IF NOT EXISTS parties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT, phone TEXT, commission REAL)""")

cur.execute("""CREATE TABLE IF NOT EXISTS trips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trip_date TEXT, invoice TEXT, truck_no TEXT, party TEXT,
    from_place TEXT, to_place TEXT, qty REAL, product TEXT,
    fare REAL, short_liter REAL, short_amount REAL, trip_expense REAL)""")

cur.execute("""CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exp_date TEXT, truck_no TEXT, party TEXT, detail TEXT, amount REAL)""")

cur.execute("""CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pay_date TEXT, party TEXT, detail TEXT, amount REAL)""")
conn.commit()

company = st.sidebar.text_input("Company ka naam", value="Ittehad Enterprises")
st.title(company)
st.sidebar.title("Transport ERP")
menu = st.sidebar.radio("Menu select karen", [
    "Dashboard", "Gariyan", "Parties / Bande",
    "Trip Entry", "Kharche", "Payments", "Ledger / Report"
])

def get_trucks():
    rows = cur.execute("SELECT truck_no FROM vehicles").fetchall()
    return [r[0] for r in rows]

def get_parties():
    rows = cur.execute("SELECT name FROM parties").fetchall()
    return [r[0] for r in rows]

def party_commission(name):
    row = cur.execute("SELECT commission FROM parties WHERE name=?", (name,)).fetchone()
    return row[0] if row else 0

if menu == "Dashboard":
    total_fare = cur.execute("SELECT COALESCE(SUM(fare),0) FROM trips").fetchone()[0]
    total_exp = cur.execute("SELECT COALESCE(SUM(amount),0) FROM expenses").fetchone()[0]
    total_trip_exp = cur.execute("SELECT COALESCE(SUM(trip_expense),0) FROM trips").fetchone()[0]
    total_pay = cur.execute("SELECT COALESCE(SUM(amount),0) FROM payments").fetchone()[0]
    trucks = cur.execute("SELECT COUNT(*) FROM vehicles").fetchone()[0]
    trips = cur.execute("SELECT COUNT(*) FROM trips").fetchone()[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Kul Gariyan", trucks)
    col2.metric("Kul Trips", trips)
    col3.metric("Kul Kiraya", f"Rs {total_fare:,.0f}")

    col1, col2, col3 = st.columns(3)
    col1.metric("Kul Kharche", f"Rs {total_exp + total_trip_exp:,.0f}")
    col2.metric("Bandon Ko Diye", f"Rs {total_pay:,.0f}")
    col3.metric("Baqaya Andaza", f"Rs {total_fare - total_exp - total_trip_exp - total_pay:,.0f}")

    st.subheader("Aakhri Trips")
    df = pd.read_sql_query("SELECT trip_date, invoice, truck_no, party, fare FROM trips ORDER BY id DESC LIMIT 10", conn)
    st.dataframe(df, use_container_width=True)

elif menu == "Gariyan":
    st.subheader("Nayi Gari Shamil Karen")
    truck_no = st.text_input("Gari number", placeholder="TMM-537")
    owner = st.text_input("Malik ka naam")
    driver = st.text_input("Driver ka naam")
    driver_phone = st.text_input("Driver ka mobile")
    if st.button("Gari Save Karen"):
        if truck_no.strip() == "":
            st.warning("Gari number likhen")
        else:
            cur.execute("INSERT INTO vehicles (truck_no, owner, driver, driver_phone) VALUES (?,?,?,?)",
                        (truck_no, owner, driver, driver_phone))
            conn.commit()
            st.success("Gari save ho gayi")
            st.rerun()
    st.subheader("Saari Gariyan")
    df = pd.read_sql_query("SELECT truck_no, owner, driver, driver_phone FROM vehicles", conn)
    st.dataframe(df, use_container_width=True)

elif menu == "Parties / Bande":
    st.subheader("Naya Banda Shamil Karen")
    name = st.text_input("Banda ka naam", placeholder="Peer Khan")
    phone = st.text_input("Mobile number")
    commission = st.number_input("Commission percentage (%)", min_value=0.0,
                                 max_value=100.0, step=0.1, value=12.3)
    if st.button("Banda Save Karen"):
        if name.strip() == "":
            st.warning("Naam likhen")
        else:
            cur.execute("INSERT INTO parties (name, phone, commission) VALUES (?,?,?)",
                        (name, phone, commission))
            conn.commit()
            st.success("Banda save ho gaya")
            st.rerun()
    st.subheader("Saare Bande")
    df = pd.read_sql_query("SELECT name, phone, commission FROM parties", conn)
    st.dataframe(df, use_container_width=True)

elif menu == "Trip Entry":
    st.subheader("Naya Trip")
    trucks = get_trucks()
    parties = get_parties()
    if not trucks or not parties:
        st.warning("Pehle Gariyan aur Parties me gari aur banda shamil karen")
    else:
        trip_date = st.date_input("Tareekh", value=date.today())
        invoice = st.text_input("Invoice number")
        col1, col2 = st.columns(2)
        with col1:
            truck_no = st.selectbox("Gari select karen", trucks)
            from_place = st.text_input("Kahan se", placeholder="NRL")
        with col2:
            party = st.selectbox("Banda select karen", parties)
            to_place = st.text_input("Kahan tak", placeholder="Nishat Power")
        col1, col2 = st.columns(2)
        with col1:
            qty = st.number_input("Quantity", min_value=0.0, step=0.01)
        with col2:
            product = st.text_input("Product", placeholder="FFO")
        fare = st.number_input("Kiraya (rupay)", min_value=0.0, step=1000.0)
        col1, col2, col3 = st.columns(3)
        with col1:
            short_liter = st.number_input("Short liter", min_value=0.0, step=1.0)
        with col2:
            short_amount = st.number_input("Short rakam", min_value=0.0, step=100.0)
        with col3:
            trip_expense = st.number_input("Trip kharcha", min_value=0.0, step=500.0)

        if fare > 0:
            percent = party_commission(party)
            st.write(f"Commission {percent}%: Rs {fare * percent / 100:,.0f}")
            st.write(f"Commission ke baad: Rs {fare - fare * percent / 100:,.0f}")

        if st.button("Trip Save Karen"):
            if fare <= 0:
                st.warning("Kiraya likhen")
            else:
                cur.execute("""INSERT INTO trips
                    (trip_date, invoice, truck_no, party, from_place, to_place,
                     qty, product, fare, short_liter, short_amount, trip_expense)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (trip_date.strftime("%d.%m.%Y"), invoice, truck_no, party,
                     from_place, to_place, qty, product, fare,
                     short_liter, short_amount, trip_expense))
                conn.commit()
                st.success("Trip save ho gaya")
                st.rerun()
    st.subheader("Saare Trips")
    df = pd.read_sql_query("SELECT * FROM trips ORDER BY id DESC", conn)
    st.dataframe(df, use_container_width=True)

elif menu == "Kharche":
    st.subheader("Kharcha Shamil Karen")
    trucks = get_trucks()
    parties = get_parties()
    if not trucks or not parties:
        st.warning("Pehle gari aur banda shamil karen")
    else:
        exp_date = st.date_input("Tareekh", value=date.today())
        col1, col2 = st.columns(2)
        with col1:
            truck_no = st.selectbox("Gari", trucks)
        with col2:
            party = st.selectbox("Banda", parties)
        detail = st.text_input("Tafseel", placeholder="Diesel rakam Hyderabad")
        amount = st.number_input("Rakam", min_value=0.0, step=500.0)
        if st.button("Kharcha Save Karen"):
            if detail.strip() == "" or amount <= 0:
                st.warning("Tafseel aur rakam likhen")
            else:
                cur.execute("INSERT INTO expenses (exp_date, truck_no, party, detail, amount) VALUES (?,?,?,?,?)",
                            (exp_date.strftime("%d.%m.%Y"), truck_no, party, detail, amount))
                conn.commit()
                st.success("Kharcha save ho gaya")
                st.rerun()
    df = pd.read_sql_query("SELECT * FROM expenses ORDER BY id DESC", conn)
    st.dataframe(df, use_container_width=True)

elif menu == "Payments":
    st.subheader("Banda Ko Di Gayi Rakam")
    parties = get_parties()
    if not parties:
        st.warning("Pehle banda shamil karen")
    else:
        pay_date = st.date_input("Tareekh", value=date.today())
        party = st.selectbox("Banda", parties)
        detail = st.text_input("Tafseel", placeholder="Baqaya rakam transfer")
        amount = st.number_input("Rakam", min_value=0.0, step=1000.0)
        if st.button("Payment Save Karen"):
            if amount <= 0:
                st.warning("Rakam likhen")
            else:
                cur.execute("INSERT INTO payments (pay_date, party, detail, amount) VALUES (?,?,?,?)",
                            (pay_date.strftime("%d.%m.%Y"), party, detail, amount))
                conn.commit()
                st.success("Payment save ho gayi")
                st.rerun()
    df = pd.read_sql_query("SELECT * FROM payments ORDER BY id DESC", conn)
    st.dataframe(df, use_container_width=True)

elif menu == "Ledger / Report":
    st.subheader("Banda Ka Hisaab")
    parties = get_parties()
    if not parties:
        st.warning("Pehle banda shamil karen")
    else:
        party = st.selectbox("Banda select karen", parties)
        percent = party_commission(party)
        munshiana = st.number_input("Bill munshiana", min_value=0.0, step=100.0, value=500.0)

        trips_df = pd.read_sql_query("SELECT * FROM trips WHERE party=?", conn, params=(party,))
        exp_df = pd.read_sql_query("SELECT * FROM expenses WHERE party=?", conn, params=(party,))
        pay_df = pd.read_sql_query("SELECT * FROM payments WHERE party=?", conn, params=(party,))

        total_fare = trips_df["fare"].sum() if not trips_df.empty else 0
        commission = total_fare * percent / 100
        trip_exp = trips_df["trip_expense"].sum() if not trips_df.empty else 0
        short_amt = trips_df["short_amount"].sum() if not trips_df.empty else 0
        misc = exp_df["amount"].sum() if not exp_df.empty else 0
        paid = pay_df["amount"].sum() if not pay_df.empty else 0
        baqaya = total_fare - commission - trip_exp - short_amt - misc - munshiana - paid

        st.write(f"**Total kiraya: Rs {total_fare:,.0f}**")
        st.write(f"**Commission {percent}%: Rs {commission:,.0f}**")
        st.write(f"Trip kharcha: Rs {trip_exp:,.0f}")
        st.write(f"Mutafarriq kharcha: Rs {misc:,.0f}")
        st.write(f"Short rakam: Rs {short_amt:,.0f}")
        st.write(f"Bill munshiana: Rs {munshiana:,.0f}")
        st.write(f"Banda ko diye gaye: Rs {paid:,.0f}")

        if baqaya >= 0:
            st.success(f"Banda ko dene hain: Rs {baqaya:,.0f}")
        else:
            st.error(f"Banda se lene hain: Rs {abs(baqaya):,.0f}")

        st.subheader("Trips")
        st.dataframe(trips_df, use_container_width=True)
        st.subheader("Kharche")
        st.dataframe(exp_df, use_container_width=True)
        st.subheader("Payments")
        st.dataframe(pay_df, use_container_width=True)

        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            trips_df.to_excel(writer, sheet_name="Trips", index=False)
            exp_df.to_excel(writer, sheet_name="Kharche", index=False)
            pay_df.to_excel(writer, sheet_name="Payments", index=False)
            summary = pd.DataFrame({
                "Tafseel": ["Total Kiraya", f"Commission {percent}%", "Trip Kharcha",
                            "Mutafarriq Kharcha", "Short Rakam", "Bill Munshiana",
                            "Diye Gaye", "Aakhri Baqaya"],
                "Rakam": [total_fare, commission, trip_exp, misc,
                          short_amt, munshiana, paid, baqaya]
            })
            summary.to_excel(writer, sheet_name="Hisaab", index=False)

        st.download_button(
            label="Excel Report Download Karen",
            data=output.getvalue(),
            file_name=f"{party}_Hisaab.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )