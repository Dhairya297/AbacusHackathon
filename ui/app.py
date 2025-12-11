import streamlit as st
import requests
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from PIL import Image
import pandas as pd
import os, datetime

API_URL = "http://localhost:8000/query"

# PAGE CONFIG
st.set_page_config(
    page_title="Claims Intelligence Assistant",
    layout="wide"
)

# GLOBAL CSS
st.markdown("""
<style>
.chat-bubble {
    padding: 14px 20px;
    border-radius: 18px;
    max-width: 80%;
    margin: 10px 0;
    font-size: 15px;
    line-height: 1.45;
}

/* User bubble */
.user-bubble {
    background-color: #DCF8C6;
    margin-left: auto;
    color: #111;
}

/* Bot bubble */
.bot-bubble {
    background-color: #eef0fa !important;
    margin-right: auto;
    color: #222;
    border: 1px solid #d5d8e3;
}

/* Sidebar avatar row */
.user-profile {
    display:flex; align-items:center; gap:10px;
    padding:8px;
}

.user-icon {
    background:#005EFF; color:white;
    width:36px; height:36px;
    border-radius:50%;
    display:flex; align-items:center;
    justify-content:center;
    font-size:14px;
    font-weight:bold;
}
</style>
""", unsafe_allow_html=True)

# SESSION STATE
if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_response" not in st.session_state:
    st.session_state.last_response = None


# SIDEBAR
logo_path = os.path.join(os.path.dirname(__file__), "assets/abacus_logo.png")

if os.path.exists(logo_path):
    logo = Image.open(logo_path)
    st.sidebar.image(logo, width=180)

st.sidebar.markdown("<hr>", unsafe_allow_html=True)

if st.sidebar.button("New Chat", use_container_width=True):
    st.session_state.messages = []
    st.session_state.last_response = None
    st.rerun()

st.sidebar.markdown("## Chats")

dummy_history = [
    "Denied claims analysis",
    "Cardiology claim issues",
    "Fraud detection overview",
    "Orthopedics denial report",
    "Top denial reasons"
]

for h in dummy_history:
    st.sidebar.button(h, key=f"hist_{h}", use_container_width=True)

st.sidebar.markdown("<hr>", unsafe_allow_html=True)

st.sidebar.markdown("""
<div class="user-profile">
    <div class="user-icon">U1</div>
    <div>
        <strong>User 1</strong><br>
        <span style="font-size:12px; color:#bbb;">Online</span>
    </div>
</div>
""", unsafe_allow_html=True)


# EXPORT PDF
if st.session_state.last_response:
    if st.button("Export PDF Report", key="pdf_btn"):
        def export_pdf(data):
            filename = f"report_{datetime.datetime.now().strftime('%H%M%S')}.pdf"
            file_path = os.path.abspath(filename)

            c = canvas.Canvas(file_path, pagesize=A4)
            width, height = A4
            y = height - 40

            def write(text):
                nonlocal y
                if y < 50:
                    c.showPage(); y = height - 40
                c.drawString(30, y, text)
                y -= 14

            c.setFont("Helvetica-Bold", 14)
            write("Claims Intelligence Report\n")

            c.setFont("Helvetica", 10)
            write("INSIGHT:")
            for l in data["insight"].split("\n"):
                write(l)

            write("\nSQL USED:")
            write(data["generated_sql"])

            write("\nSQL RESULTS:")
            write(str(data["sql_rows"]))

            c.save()
            return file_path

        pdf = export_pdf(st.session_state.last_response)
        with open(pdf, "rb") as f:
            st.download_button("Download PDF", f, file_name=os.path.basename(pdf))


# MAIN UI
st.title("Claims Intelligence Assistant")

st.markdown("### Quick Insights")

quick_cols = st.columns(3)
quick_queries = [
    "Show denied claims by disease",
    "Why are cardiology claims denied?",
    "Count claims by speciality",
    "Show hypertension claims trend",
    "Top denial reasons",
    "High-value denied claims"
]

for i, q in enumerate(quick_queries):
    if quick_cols[i % 3].button(q):
        st.session_state.query_input = q
        st.session_state.trigger_query = True


# DISPLAY CHAT HISTORY
for m in st.session_state.messages:
    css = "user-bubble" if m["role"] == "user" else "bot-bubble"
    st.markdown(f'<div class="chat-bubble {css}">{m["content"]}</div>', unsafe_allow_html=True)


# HANDLE INPUT
query = st.chat_input("Ask a question...")

if query or st.session_state.get("trigger_query"):
    if not query:
        query = st.session_state.get("query_input")
    st.session_state.trigger_query = False

    st.session_state.messages.append({"role": "user", "content": query})

    with st.spinner("Analyzing claims..."):
        resp = requests.post(API_URL, json={"query": query})

        if resp.status_code == 200:
            data = resp.json()
            st.session_state.last_response = data

            sql_df = pd.DataFrame(data["sql_rows"])

            insight_html = f"""
            <strong>Insight</strong><br>
            {data['insight']}
            """
            st.session_state.messages.append({"role": "assistant", "content": insight_html})

            # Show SQL query properly formatted OUTSIDE the bubble
            st.session_state.last_response_sql = data['generated_sql']
            st.session_state.last_response_table = data['sql_rows']

    st.rerun()


# SHOW SQL TABLE + CHART
if st.session_state.last_response:

    # ---- FORMAT SQL TABLE ----
    # Show SQL Query
    if "last_response_sql" in st.session_state:
        st.subheader("SQL Used")
        st.code(st.session_state.last_response_sql, language="sql")

    # Show SQL Results Table
    if "last_response_table" in st.session_state:
        st.subheader("SQL Results")
        df = pd.DataFrame(st.session_state.last_response_table)
        st.dataframe(df, use_container_width=True, hide_index=True)


    # ---- SHOW CHART ----
    chart_path = st.session_state.last_response.get("chart_path")

    if chart_path:
        abs_path = os.path.abspath(chart_path)

        if os.path.exists(abs_path):
            st.subheader("Data Visualization")

            with open(abs_path, "rb") as img_file:
                st.image(img_file.read(), caption="Chart", width="stretch")
        else:
            st.error(f"Chart file NOT FOUND at: {abs_path}")
    else:
        st.warning("No chart generated for this query.")
