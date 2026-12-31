import streamlit as st
from datetime import date

st.set_page_config(page_title="Dukaan_Bill", layout="centered")

st.markdown("""
<style>
.block-container {padding: 2rem 0.5rem !important; max-width: 100% !important;}
h1 {font-size: 26px !important; text-align: center;}
div[data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 0.3rem !important;
    width: 100% !important;
}
div[data-testid="column"], div[data-testid="stColumn"] {
    width: 0 !important;
    min-width: 0 !important;
    flex: 1 1 0 !important;
}
div.stButton > button {
    height: 55px;
    font-size: 16px;
    font-weight: bold;
    padding: 0 !important;
    width: 100% !important;
    min-width: 0 !important;
}
</style>
""", unsafe_allow_html=True)

if "items" not in st.session_state:
    st.session_state.items = []

shop_name = st.text_input("Dukaan ka naam", value="Ahmed Kiryana Store")
st.title(shop_name)
st.write("Tareekh:", date.today().strftime("%d-%m-%Y"))

st.subheader("Cheez bill me dalen")

item_name = st.text_input("Cheez ka naam", placeholder="Masalan: Cheeni")
col1, col2 = st.columns(2)
with col1:
    price = st.number_input("Qeemat (1 cheez ki)", min_value=0.0, step=10.0)
with col2:
    qty = st.number_input("Tadaad", min_value=1.0, step=1.0, value=1.0)

cost = st.number_input("Khareed qeemat (munafa ginne ke liye, na ho to 0 rehne dein)", min_value=0.0, step=10.0)

if st.button("Bill Me Add Karen"):
    if item_name.strip() == "":
        st.warning("Pehle cheez ka naam likhen")
    elif price <= 0:
        st.warning("Qeemat likhen")
    else:
        st.session_state.items.append({
            "name": item_name,
            "price": price,
            "qty": qty,
            "cost": cost,
            "total": price * qty,
            "profit": (price - cost) * qty if cost > 0 else 0
        })
        st.success(item_name + " bill me shamil ho gayi")

st.subheader("Bill")

if len(st.session_state.items) == 0:
    st.info("Abhi bill khali hai. Upar se cheez add karen.")
else:
    grand_total = 0
    total_profit = 0
    bill_lines = []

    for i, item in enumerate(st.session_state.items, start=1):
        grand_total += item["total"]
        total_profit += item["profit"]
        line = f"{i}. {item['name']}  x{item['qty']:.0f}  =  Rs {item['total']:.0f}"
        bill_lines.append(line)
        st.write(line)

    st.write("---")
    discount = st.number_input("Discount (rupay)", min_value=0.0, step=10.0)
    final_total = grand_total - discount

    st.write(f"**Total: Rs {grand_total:.0f}**")
    if discount > 0:
        st.write(f"**Discount: Rs {discount:.0f}**")
    st.write(f"**Dene hain: Rs {final_total:.0f}**")

    if total_profit > 0:
        st.write(f"Is bill par munafa: Rs {total_profit:.0f}")

    received = st.number_input("Customer ne diye (rupay)", min_value=0.0, step=50.0)
    if received > 0:
        balance = received - final_total
        if balance >= 0:
            st.success(f"Wapas karne hain: Rs {balance:.0f}")
        else:
            st.error(f"Abhi aur lene hain: Rs {abs(balance):.0f}")

    st.write("---")
    bill_text = shop_name + "\n"
    bill_text += "Tareekh: " + date.today().strftime("%d-%m-%Y") + "\n"
    bill_text += "\n".join(bill_lines)
    bill_text += f"\nTotal: Rs {grand_total:.0f}"
    if discount > 0:
        bill_text += f"\nDiscount: Rs {discount:.0f}"
    bill_text += f"\nDene hain: Rs {final_total:.0f}"
    bill_text += "\nShukriya!"

    st.text_area("Ye bill copy karke WhatsApp par bhejen", value=bill_text, height=180)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Aakhri Cheez Hatayen"):
            st.session_state.items.pop()
            st.rerun()
    with col2:
        if st.button("Naya Bill"):
            st.session_state.items = []
            st.rerun()