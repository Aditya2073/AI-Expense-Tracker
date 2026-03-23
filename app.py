import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import json
import time
from datetime import datetime

# ─── Page Config ─────────────────────────────────────────────
st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💳",
    layout="wide",
)

# ─── CSV Helpers ─────────────────────────────────────────────
CSV_FILE = "expenses.csv"
COLUMNS = ["Date", "Expense", "Amount", "Category"]
CATEGORIES = ["Food", "Rent", "Entertainment", "Utilities", "Transport", "Shopping", "Health", "Education", "Other"]

# shadcn-inspired monochromatic/subtle color palette
CATEGORY_COLORS = {
    "Food": "#f43f5e",        # rose-500
    "Rent": "#3b82f6",        # blue-500
    "Entertainment": "#8b5cf6", # violet-500
    "Utilities": "#f59e0b",   # amber-500
    "Transport": "#10b981",   # emerald-500
    "Shopping": "#ec4899",    # pink-500
    "Health": "#14b8a6",      # teal-500
    "Education": "#6366f1",   # indigo-500
    "Other": "#71717a",       # zinc-500
}

CATEGORY_KEYWORDS = {
    "Food": ["grocery", "groceries", "food", "restaurant", "lunch", "dinner", "breakfast",
             "coffee", "cafe", "pizza", "burger", "snack", "swiggy", "zomato", "meal",
             "chicken", "fish", "fruit", "vegetable", "milk", "bread", "rice", "biryani",
             "tea", "juice", "ice cream", "bakery", "canteen", "mess", "tiffin", "dosa"],
    "Rent": ["rent", "house rent", "apartment", "flat", "lease", "housing", "pg",
             "hostel", "accommodation", "room rent", "maintenance"],
    "Entertainment": ["movie", "netflix", "spotify", "game", "gaming", "concert", "party",
                      "club", "outing", "trip", "vacation", "holiday", "hotstar", "prime",
                      "youtube premium", "subscription", "theatre", "amusement", "park"],
    "Utilities": ["electricity", "electric", "water", "gas", "internet", "wifi", "phone",
                  "mobile", "recharge", "bill", "broadband", "jio", "airtel", "postpaid",
                  "prepaid", "dth", "cable"],
    "Transport": ["uber", "ola", "cab", "taxi", "bus", "train", "metro", "fuel", "petrol",
                  "diesel", "parking", "toll", "auto", "rickshaw", "flight", "airline",
                  "rapido", "commute", "travel"],
    "Shopping": ["amazon", "flipkart", "myntra", "clothes", "shoes", "fashion", "shirt",
                 "jeans", "watch", "gadget", "electronics", "laptop", "phone", "headphone",
                 "furniture", "decor", "appliance", "gift"],
    "Health": ["medicine", "doctor", "hospital", "pharmacy", "medical", "health", "gym",
               "fitness", "yoga", "supplement", "vitamin", "dental", "eye", "insurance",
               "checkup", "test", "lab", "consultation"],
    "Education": ["book", "course", "udemy", "coursera", "tuition", "class", "school",
                  "college", "university", "exam", "fee", "stationery", "notebook",
                  "tutorial", "coaching", "certification"],
}


def suggest_category(expense_name: str) -> str:
    name_lower = expense_name.lower().strip()
    best_match = "Other"
    best_score = 0
    for cat, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in name_lower:
                score = len(kw)
                if score > best_score:
                    best_score = score
                    best_match = cat
    return best_match


def load_data() -> pd.DataFrame:
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE)
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
        return df
    return pd.DataFrame(columns=COLUMNS)


def save_entry(expense: str, amount: float, category: str):
    df = load_data()
    new_row = pd.DataFrame(
        [
            {
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Expense": expense,
                "Amount": round(amount, 2),
                "Category": category,
            }
        ]
    )
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(CSV_FILE, index=False)


# ─── Gemini AI Helpers ───────────────────────────────────────
def get_gemini_client():
    api_key = st.session_state.get("gemini_api_key", "").strip()
    if not api_key:
        return None
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        return client
    except Exception:
        return None


def ai_analyze_spending(df: pd.DataFrame) -> str:
    client = get_gemini_client()
    if not client:
        return None

    total = df["Amount"].sum()
    cat_totals = df.groupby("Category")["Amount"].sum().sort_values(ascending=False)
    cat_summary = "\n".join([f"  - {cat}: ₹{amt:,.2f} ({amt/total*100:.1f}%)" for cat, amt in cat_totals.items()])
    recent = df.sort_values("Date", ascending=False).head(5)
    recent_str = "\n".join([f"  - {r['Expense']} (₹{r['Amount']:,.2f}, {r['Category']})" for _, r in recent.iterrows()])

    prompt = f"""You are a smart personal finance advisor. Analyze the user's expense data and provide actionable insights.

EXPENSE SUMMARY:
- Total Spending: ₹{total:,.2f}
- Number of entries: {len(df)}
- Category breakdown:
{cat_summary}

- Recent expenses:
{recent_str}

Provide a concise analysis formatting EXACTLY like this (use markdown):
**Key Pattern**: [One main spending pattern]  
**Watch Out**: [One area where they might be overspending]  
**Right Move**: [One good thing they are doing]  
**Smart Tip**: [One actionable money-saving suggestion]

Keep it extremely concise (under 80 words total), professional but direct. Use ₹."""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
            )
            return response.text
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                if attempt < 2:
                    time.sleep(15)
                    continue
                return "⏳ Rate limit reached. Please wait a minute and try again."
            return f"Error: {err_str}"


def ai_chat_query(df: pd.DataFrame, user_question: str) -> str:
    client = get_gemini_client()
    if not client:
        return "Please connect your API key first."

    total = df["Amount"].sum()
    cat_totals = df.groupby("Category")["Amount"].sum().sort_values(ascending=False)
    cat_summary = "\n".join([f"  - {cat}: ₹{amt:,.2f}" for cat, amt in cat_totals.items()])
    all_expenses = df.to_csv(index=False)

    prompt = f"""You are a helpful financial assistant answering questions about the user's expense data.

DATA:
{all_expenses}

SUMMARY:
Total: ₹{total:,.2f}
Categories: {cat_summary}

USER QUESTION: {user_question}

Rules:
- Answer ONLY based on the provided data. Do not make up numbers.
- Be concise, direct, and helpful. Use ₹.
- No emojis. Professional tone."""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=prompt,
            )
            return response.text
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
                if attempt < 2:
                    time.sleep(15)
                    continue
                return "⏳ Rate limit reached. Please wait a minute and try again."
            return f"Error: {err_str}"


# Theme is set via .streamlit/config.toml (light mode forced there)

# ─── Custom CSS (shadcn/ui style) ────────────────────────────
st.markdown(
    """
<style>
/* ---------- Google Font (Inter for UI) ---------- */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body {
    font-family: 'Inter', sans-serif;
    color: #09090b;
}

/* Safely apply Inter to common text elements */
p, label, input, button, select, textarea,
div[data-testid="stMarkdownContainer"],
div[data-testid="stMetric"],
div[data-testid="stChatMessage"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #ffffff;
}

/* ---------- Typography ---------- */
h1 {
    font-size: 1.875rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.025em;
    color: #09090b !important;
    margin-bottom: 0.25rem !important;
    padding-bottom: 0 !important;
}

h2, h3 {
    font-size: 1.25rem !important;
    font-weight: 600 !important;
    letter-spacing: -0.025em;
    color: #09090b !important;
}

h4 {
    font-size: 1rem !important;
    font-weight: 600 !important;
    color: #09090b !important;
}

p, span, div {
    color: #27272a;
}

.text-muted {
    color: #71717a !important;
    font-size: 0.875rem;
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background-color: #fafafa !important;
    border-right: 1px solid #e4e4e7 !important;
}

section[data-testid="stSidebar"] * {
    color: #09090b;
}

section[data-testid="stSidebar"] hr {
    border-color: #e4e4e7 !important;
    margin: 1.5rem 0;
}

/* ---------- Metric Cards ---------- */
div[data-testid="stMetric"] {
    background-color: #ffffff;
    border: 1px solid #e4e4e7;
    border-radius: 0.5rem;
    padding: 1rem 1.25rem;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}

div[data-testid="stMetric"] label {
    color: #71717a !important;
    font-weight: 500;
    font-size: 0.875rem !important;
    text-transform: none;
    letter-spacing: 0;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #09090b !important;
    font-weight: 700;
    font-size: 1.5rem !important;
    letter-spacing: -0.025em;
}

/* ---------- ALL Inputs, Selects, Number Inputs ---------- */
/* Text inputs */
.stTextInput > div > div > input {
    background-color: #ffffff !important;
    border: 1px solid #e4e4e7 !important;
    border-radius: 0.375rem !important;
    color: #09090b !important;
    font-size: 0.875rem !important;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05) !important;
}

/* Number inputs — target the whole container and inner input */
.stNumberInput > div > div {
    background-color: #ffffff !important;
    border-radius: 0.375rem !important;
}
.stNumberInput > div > div > input {
    background-color: #ffffff !important;
    color: #09090b !important;
    border: 1px solid #e4e4e7 !important;
    font-size: 0.875rem !important;
}
.stNumberInput button {
    background-color: #f4f4f5 !important;
    color: #09090b !important;
    border: 1px solid #e4e4e7 !important;
}
.stNumberInput button:hover {
    background-color: #e4e4e7 !important;
}

/* Selectbox — the visible trigger */
.stSelectbox > div > div {
    background-color: #ffffff !important;
    border: 1px solid #e4e4e7 !important;
    border-radius: 0.375rem !important;
    color: #09090b !important;
    font-size: 0.875rem !important;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05) !important;
}

/* Selectbox dropdown popup (BaseWeb listbox) */
[data-baseweb="popover"] {
    background-color: #ffffff !important;
    border: 1px solid #e4e4e7 !important;
    border-radius: 0.375rem !important;
    box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1) !important;
}

[data-baseweb="popover"] li,
[data-baseweb="menu"] li,
[role="option"] {
    background-color: #ffffff !important;
    color: #09090b !important;
    font-size: 0.875rem !important;
}

[data-baseweb="popover"] li:hover,
[data-baseweb="menu"] li:hover,
[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background-color: #f4f4f5 !important;
    color: #09090b !important;
}

/* Focus rings */
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus,
.stSelectbox > div > div:focus-within {
    border-color: #18181b !important;
    box-shadow: 0 0 0 1px #18181b !important;
}

/* Chat input */
.stChatInput > div {
    background-color: #ffffff !important;
    border: 1px solid #e4e4e7 !important;
    border-radius: 0.5rem !important;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05) !important;
}

/* ---------- Buttons ---------- */
.stButton > button {
    background-color: #18181b !important;
    color: #fafafa !important;
    border: none !important;
    border-radius: 0.375rem !important;
    padding: 0.5rem 1rem !important;
    font-weight: 500 !important;
    font-size: 0.875rem !important;
    transition: background-color 0.15s ease !important;
    width: 100%;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}

.stButton > button:hover {
    background-color: #27272a !important;
}

button[kind="secondary"] {
    background-color: #ffffff !important;
    color: #18181b !important;
    border: 1px solid #e4e4e7 !important;
}
button[kind="secondary"]:hover {
    background-color: #f4f4f5 !important;
}

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    border-bottom: 1px solid #e4e4e7;
    margin-bottom: 1rem;
}

.stTabs [data-baseweb="tab"] {
    background-color: transparent !important;
    border-radius: 0;
    color: #71717a;
    font-weight: 500;
    font-size: 0.875rem;
    padding: 0.5rem 1rem;
    border-bottom: 2px solid transparent;
}

.stTabs [aria-selected="true"] {
    color: #09090b !important;
    border-bottom: 2px solid #18181b !important;
}

/* ---------- Dataframe / Table ---------- */
div[data-testid="stDataFrame"] {
    border: 1px solid #e4e4e7;
    border-radius: 0.5rem;
    overflow: hidden;
}

/* Force the glide data grid (Streamlit's table) to use light colors */
div[data-testid="stDataFrame"] canvas + div,
div[data-testid="stDataFrame"] [class*="glideDataEditor"] {
    background-color: #ffffff !important;
}

/* ---------- Custom AI Cards ---------- */
.ai-insight-card {
    background-color: #ffffff;
    border: 1px solid #e4e4e7;
    border-radius: 0.5rem;
    padding: 1.25rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}

.ai-insight-card h3 {
    margin-top: 0.25rem;
    margin-bottom: 0.25rem;
    font-size: 1.25rem !important;
}

.ai-badge {
    display: inline-block;
    background-color: #f4f4f5;
    color: #09090b;
    font-size: 0.75rem;
    font-weight: 500;
    padding: 0.125rem 0.5rem;
    border-radius: 9999px;
    border: 1px solid #e4e4e7;
    margin-bottom: 0.5rem;
}

/* ---------- Chat Messages ---------- */
div[data-testid="stChatMessage"] {
    background-color: transparent !important;
    border: none;
    padding: 1rem 0;
    border-bottom: 1px solid #f4f4f5;
}

div[data-testid="stChatMessage"] p {
    color: #09090b;
    font-size: 0.875rem;
}

/* ---------- Divider ---------- */
hr {
    border-color: #e4e4e7 !important;
    margin: 2rem 0;
}

/* ---------- Charts ---------- */
div[data-testid="stPlotlyChart"] {
    background-color: #ffffff;
    border: 1px solid #e4e4e7;
    border-radius: 0.5rem;
    padding: 1rem;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}

/* ---------- Header / Footer ---------- */
header[data-testid="stHeader"] {
    background: transparent !important;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* ---------- Sidebar Toggle Icon Fix ---------- */
/* Hide the raw ligature text and show a CSS-only chevron */
[data-testid="collapsedControl"] button span {
    font-size: 0 !important;
    color: transparent !important;
}
[data-testid="collapsedControl"] button span::after {
    content: '»';
    font-size: 1.25rem;
    color: #000000;
    font-family: 'Inter', sans-serif;
    font-weight: 700;
}

/* Sidebar close button (inside sidebar) */
button[data-testid="stSidebarCollapseButton"] span {
    font-size: 0 !important;
    color: transparent !important;
}
button[data-testid="stSidebarCollapseButton"] span::after {
    content: '«';
    font-size: 1.25rem;
    color: #000000;
    font-family: 'Inter', sans-serif;
    font-weight: 700;
}

</style>
""",
    unsafe_allow_html=True,
)

# ─── Session state init ──────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "gemini_api_key" not in st.session_state:
    st.session_state.gemini_api_key = ""

# ─── Sidebar ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Expense Tracker")
    st.markdown("<p class='text-muted'>Manage your finances</p>", unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("#### New Expense")
    expense_name = st.text_input("Title", placeholder="e.g. Groceries", label_visibility="collapsed")
    
    # Auto-suggest
    suggested = "Other"
    if expense_name.strip():
        suggested = suggest_category(expense_name)
        if suggested != "Other":
            st.markdown(f'<span class="ai-badge">↳ Suggests: {suggested}</span>', unsafe_allow_html=True)
    
    amount = st.number_input("Amount (₹)", min_value=0.01, step=1.0, format="%.2f")
    category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(suggested if suggested in CATEGORIES else "Other"))

    st.markdown("")
    if st.button("Add Expense"):
        if expense_name.strip():
            save_entry(expense_name.strip(), amount, category)
            st.success("Entry saved")
            # Clear inputs logic would go here if st allowed easy clearing
        else:
            st.error("Title is required")

    st.markdown("---")
    st.markdown("#### AI Features")
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="Enter API Key",
        label_visibility="collapsed"
    )
    if api_key:
        st.session_state.gemini_api_key = api_key

    ai_connected = bool(st.session_state.get("gemini_api_key", "").strip())
    if ai_connected:
        st.markdown('<span class="ai-badge">✓ AI Connected</span>', unsafe_allow_html=True)
    else:
        st.markdown("<p style='font-size:0.75rem;color:#71717a;'>Key required for insights & chat</p>", unsafe_allow_html=True)


# ─── Main Dashboard ─────────────────────────────────────────
st.markdown("<h1>Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p class='text-muted' style='margin-top:-0.5rem; margin-bottom: 2rem;'>Overview of your spending.</p>", unsafe_allow_html=True)

df = load_data()

if df.empty:
    st.markdown(
        """
        <div class="ai-insight-card" style="text-align: center; padding: 3rem;">
            <p style="font-size: 1rem; color: #71717a;">No data available.</p>
            <p style="font-size: 0.875rem; color: #a1a1aa;">Add your first expense from the sidebar.</p>
        </div>
        """,
        unsafe_allow_html=True
    )
else:
    # ── Metrics ──────────────────────────────────────────────
    total = df["Amount"].sum()
    count = len(df)
    avg = total / count if count else 0
    top_cat = df.groupby("Category")["Amount"].sum().idxmax()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Spend", f"₹{total:,.2f}")
    c2.metric("Transactions", f"{count}")
    c3.metric("Avg / Entry", f"₹{avg:,.2f}")
    c4.metric("Top Category", top_cat)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────
    tab1, tab2, tab3 = st.tabs(["Overview", "AI Insights", "AI Chat"])

    # ── TAB 1: Overview ───────────────────────────────────────
    with tab1:
        st.markdown("<br>", unsafe_allow_html=True)
        left, right = st.columns([1.5, 1], gap="large")

        with left:
            st.markdown("<h4>Recent Transactions</h4>", unsafe_allow_html=True)
            st.dataframe(
                df.sort_values("Date", ascending=False).reset_index(drop=True),
                use_container_width=True,
                height=350,
            )

        with right:
            st.markdown("<h4>Distribution</h4>", unsafe_allow_html=True)
            cat_totals = df.groupby("Category")["Amount"].sum().reset_index()
            # Sort by amount for cleaner donut
            cat_totals = cat_totals.sort_values("Amount", ascending=False)
            
            fig = px.pie(
                cat_totals,
                values="Amount",
                names="Category",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                hole=0.6,
            )
            fig.update_traces(
                textposition="inside",
                textinfo="none", # cleaner look
                hovertemplate="<b>%{label}</b><br>₹%{value:,.2f} (%{percent})<extra></extra>",
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter, sans-serif", color="#09090b", size=12),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
                margin=dict(t=10, b=10, l=10, r=10),
                height=350,
            )
            st.plotly_chart(fig, use_container_width=True)

        if len(df) > 1:
            st.markdown("<br><h4>Spending Trend</h4>", unsafe_allow_html=True)
            df_trend = df.copy()
            df_trend["Day"] = pd.to_datetime(df_trend["Date"]).dt.date
            daily = df_trend.groupby("Day")["Amount"].sum().reset_index()

            fig_bar = px.bar(
                daily,
                x="Day",
                y="Amount",
            )
            fig_bar.update_traces(marker_color="#18181b") # zinc-900 bar
            fig_bar.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter, sans-serif", color="#71717a", size=12),
                xaxis=dict(title="", showgrid=False, zeroline=False),
                yaxis=dict(title="", showgrid=True, gridcolor="#f4f4f5", zeroline=False),
                margin=dict(t=10, b=10, l=10, r=10),
                height=250,
            )
            st.plotly_chart(fig_bar, use_container_width=True)

    # ── TAB 2: AI Insights ────────────────────────────────────
    with tab2:
        st.markdown("<br>", unsafe_allow_html=True)
        if not ai_connected:
            st.markdown(
                """
                <div class="ai-insight-card">
                    <h4>AI Integration Required</h4>
                    <p class="text-muted">Enter your API key in the sidebar to generate personalized insights.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            if st.button("Generate Analysis"):
                with st.spinner("Analyzing..."):
                    analysis = ai_analyze_spending(df)
                    if analysis:
                        st.session_state["last_analysis"] = analysis

            if "last_analysis" in st.session_state:
                st.markdown(
                    f"""<div class="ai-insight-card">
                        <span class="ai-badge">Analysis Complete</span>
                        <div style="font-size: 0.875rem; line-height: 1.6; margin-top: 1rem;">
                            {st.session_state['last_analysis']}
                        </div>
                    </div>""",
                    unsafe_allow_html=True,
                )

            # Quick stats row (shadcn style)
            col1, col2 = st.columns(2)
            with col1:
                biggest = df.loc[df["Amount"].idxmax()]
                st.markdown(
                    f"""<div class="ai-insight-card">
                        <span class="ai-badge">Highest Transaction</span>
                        <h3 style="margin: 0.5rem 0 0.25rem;">{biggest['Expense']}</h3>
                        <p class="text-muted">₹{biggest['Amount']:,.2f} • {biggest['Category']}</p>
                    </div>""",
                    unsafe_allow_html=True,
                )
            with col2:
                top = df.groupby("Category")["Amount"].sum().sort_values(ascending=False)
                top_name = top.index[0]
                top_pct = top.iloc[0] / total * 100
                st.markdown(
                    f"""<div class="ai-insight-card">
                        <span class="ai-badge">Primary Category</span>
                        <h3 style="margin: 0.5rem 0 0.25rem;">{top_name}</h3>
                        <p class="text-muted">₹{top.iloc[0]:,.2f} • {top_pct:.1f}% of total</p>
                    </div>""",
                    unsafe_allow_html=True,
                )

    # ── TAB 3: AI Chat ────────────────────────────────────────
    with tab3:
        st.markdown("<br>", unsafe_allow_html=True)
        if not ai_connected:
            st.markdown(
                """
                <div class="ai-insight-card">
                    <h4>AI Chat Required</h4>
                    <p class="text-muted">Enter your API key in the sidebar to chat with your data.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            # Display chat
            for msg in st.session_state.chat_history:
                avatar = "user" if msg["role"] == "user" else "assistant"
                with st.chat_message(msg["role"], avatar=avatar):
                    st.markdown(msg["content"])

            if user_q := st.chat_input("Ask about your finances..."):
                st.session_state.chat_history.append({"role": "user", "content": user_q})
                with st.chat_message("user", avatar="user"):
                    st.markdown(user_q)

                with st.chat_message("assistant", avatar="assistant"):
                    with st.spinner("..."):
                        response = ai_chat_query(df, user_q)
                        st.markdown(response)
                        st.session_state.chat_history.append({"role": "assistant", "content": response})
