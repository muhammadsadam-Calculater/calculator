import streamlit as st

import math

st.title("Sadam Calculator")

st.markdown("""
<style>
.block-container {padding: 1rem 0.5rem !important; max-width: 100% !important;}
h1 {font-size: 28px !important; text-align: center;}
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
    height: 60px;
    font-size: 16px;
    font-weight: bold;
    padding: 0 !important;
    width: 100% !important;
    min-width: 0 !important;
}
</style>
""", unsafe_allow_html=True)


if "display" not in st.session_state:
    st.session_state.display = ""

st.text_input("Display", st.session_state.display, disabled=True)

if "history" not in st.session_state:
    st.session_state.history = []
if "history_index" not in st.session_state:
    st.session_state.history_index = -1

if "total" not in st.session_state:
    st.session_state.total = 0
if "new_entry" not in st.session_state:
    st.session_state.new_entry = True

def press(btn):
    if st.session_state.new_entry:
        st.session_state.display = btn
        st.session_state.new_entry = False
    else:
        st.session_state.display += btn


def format_result(value):
    value = round(float(value), 3)
    if value == int(value):
        return str(int(value))
    return str(value)

def clear():
    st.session_state.display = ""
    st.session_state.total = 0
    st.session_state.new_entry = True

def calculate():
    try:
        expression = st.session_state.display
        result = format_result(eval(expression))
        st.session_state.display = result
        entry = expression + "=" + result
        st.session_state.history.append(entry)
        st.session_state.history_index = len(st.session_state.history) - 1
    except:
        st.session_state.display = "Error"


def backspace():
    st.session_state.display = st.session_state.display[:-1]

def square_root():
    try:
        st.session_state.display = format_result(math.sqrt(float(st.session_state.display)))
    except:
        st.session_state.display = "Error"
def percentage():

    try:
        st.session_state.display = format_result(float(st.session_state.display) / 100)
    except:
        st.session_state.display = "Error"

def go_back():
    if st.session_state.history and st.session_state.history_index > 0:
        st.session_state.history_index -= 1
        st.session_state.display = st.session_state.history[st.session_state.history_index]

def go_forward():
    if st.session_state.history and st.session_state.history_index < len(st.session_state.history) - 1:
        st.session_state.history_index += 1
        st.session_state.display = st.session_state.history[st.session_state.history_index]

def operator(op):
    try:
        value = float(st.session_state.display)
    except:
        value = 0
    if op == "+":
        st.session_state.total += value
    elif op == "-":
        st.session_state.total -= value
    elif op == "*":
        st.session_state.total *= value
    elif op == "/":
        if value != 0:
            st.session_state.total /= value
    entry = op + format_result(value) + "   Total=" + format_result(st.session_state.total)
    st.session_state.history.append(entry)
    st.session_state.history_index = len(st.session_state.history) - 1
    st.session_state.display = format_result(st.session_state.total)
    st.session_state.new_entry = True

buttons = [
    ["AC", "C", "Del", "%", "Sqrt"],
    ["7", "8", "9", "/", "*"],
    ["4", "5", "6", "+", "-"],
    ["1", "2", "3", ".", "="],
    ["0", "00", "000", "BACK", "FORWARD"],
]

for row in buttons:
    cols = st.columns(5)
    for col, btn in zip(cols, row):

        if btn in ["C", "AC"]:
            col.button(btn, on_click=clear, use_container_width=True)
        elif btn == "Del":
            col.button(btn, on_click=backspace, use_container_width=True)
        elif btn == "Sqrt":
            col.button(btn, on_click=square_root, use_container_width=True)
        elif btn == "%":
            col.button(btn, on_click=percentage, use_container_width=True)
        elif btn == "BACK":
            col.button(btn, on_click=go_back, use_container_width=True)
        elif btn == "FORWARD":
            col.button(btn, on_click=go_forward, use_container_width=True)

        elif btn == "=":
            col.button(btn, on_click=calculate, use_container_width=True)

        elif btn in ["+", "-", "*", "/"]:
            col.button(btn, on_click=operator, args=(btn,), use_container_width=True)


        else:
            col.button(btn, on_click=press, args=(btn,), use_container_width=True)