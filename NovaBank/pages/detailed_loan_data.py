
import streamlit as st
import pandas as pd
from pathlib import Path

# =========================
# 1. PAGE CONFIGURATION
# =========================
st.set_page_config(
    page_title="Detailed Loan Data",
    page_icon="📋",
    layout="wide"
)

# =========================
# 2. LOAD DATA
# =========================
@st.cache_data
def load_data():
    file_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "loan_approval_dataset.csv"
    )

    data = pd.read_csv(file_path)
    data.columns = data.columns.str.strip()

    for col in data.select_dtypes(include="object"):
        data[col] = data[col].str.strip()

    return data

df = load_data()

# =========================
# 3. DARK THEME
# =========================
st.markdown("""
<style>
.stApp {
    background-color: #101114;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #191b20;
}

.kpi-card {
    background: linear-gradient(145deg, #292c33, #1b1d22);
    border: 1px solid #50535a;
    border-radius: 12px;
    padding: 18px;
    text-align: center;
}

.kpi-card h2 {
    color: white;
    margin: 0;
    font-size: 25px;
}

.kpi-card p {
    color: #bfc1c7;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)

# =========================
# 4. PAGE HEADER
# =========================
st.title("NOVA BANK")
st.subheader("Detailed Loan Data")

st.caption(
    "Loan database management and detailed borrower records"
)

st.divider()

# =========================
# 5. SIDEBAR FILTERS
# =========================
st.sidebar.title("NOVA BANK")
st.sidebar.caption("DETAILED LOAN DATA")
st.sidebar.divider()

st.sidebar.subheader("Loan Filters")

status = st.sidebar.selectbox(
    "Loan Status",
    ["All"] + sorted(df["loan_status"].unique().tolist())
)

education = st.sidebar.selectbox(
    "Education",
    ["All"] + sorted(df["education"].unique().tolist())
)

employment = st.sidebar.selectbox(
    "Employment Type",
    ["All"] + sorted(df["self_employed"].unique().tolist())
)

loan_term = st.sidebar.selectbox(
    "Loan Term",
    ["All"] + sorted(df["loan_term"].unique().tolist())
)

st.sidebar.divider()

# =========================
# 6. SEARCH
# =========================
st.subheader("Search Loan")

search_id = st.text_input(
    "Enter Loan ID",
    placeholder="Search by Loan ID..."
)

# =========================
# 7. FILTER DATA
# =========================
filtered = df.copy()

if status != "All":
    filtered = filtered[
        filtered["loan_status"] == status
    ]

if education != "All":
    filtered = filtered[
        filtered["education"] == education
    ]

if employment != "All":
    filtered = filtered[
        filtered["self_employed"] == employment
    ]

if loan_term != "All":
    filtered = filtered[
        filtered["loan_term"] == loan_term
    ]

if search_id.strip():
    filtered = filtered[
        filtered["loan_id"].astype(str).str.contains(
            search_id.strip(),
            regex=False
        )
    ]

# =========================
# 8. SUMMARY KPI
# =========================
total_loans = len(filtered)

avg_loan = (
    filtered["loan_amount"].mean()
    if total_loans > 0 else 0
)

avg_income = (
    filtered["income_annum"].mean()
    if total_loans > 0 else 0
)

avg_cibil = (
    filtered["cibil_score"].mean()
    if total_loans > 0 else 0
)

kpis = [
    ("TOTAL LOANS", f"{total_loans:,}"),
    ("AVG LOAN AMOUNT", f"{avg_loan:,.0f}"),
    ("AVG ANNUAL INCOME", f"{avg_income:,.0f}"),
    ("AVG CIBIL SCORE", f"{avg_cibil:.1f}")
]

cols = st.columns(4)

for col, (label, value) in zip(cols, kpis):
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <h2>{value}</h2>
            <p>{label}</p>
        </div>
        """, unsafe_allow_html=True)

st.write("")

# =========================
# 9. SORT DATA
# =========================
st.subheader("Loan Records")

col1, col2 = st.columns(2)

with col1:
    sort_column = st.selectbox(
        "Sort By",
        [
            "loan_id",
            "loan_amount",
            "income_annum",
            "cibil_score",
            "loan_term"
        ]
    )

with col2:
    sort_order = st.selectbox(
        "Sort Order",
        ["Ascending", "Descending"]
    )

filtered = filtered.sort_values(
    by=sort_column,
    ascending=(sort_order == "Ascending")
)

# =========================
# 10. PAGINATION
# =========================
page_size = st.selectbox(
    "Records per page",
    [10, 20, 50, 100],
    index=1
)

total_records = len(filtered)

total_pages = max(
    1,
    (total_records + page_size - 1) // page_size
)

page_number = st.number_input(
    "Page",
    min_value=1,
    max_value=total_pages,
    value=1,
    step=1
)

start = (page_number - 1) * page_size
end = start + page_size

page_data = filtered.iloc[start:end]

# =========================
# 11. DISPLAY TABLE
# =========================
st.dataframe(
    page_data,
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Showing {start + 1 if total_records else 0}"
    f" - {min(end, total_records)} of "
    f"{total_records:,} records"
)

# =========================
# 12. LOAN DETAILS
# =========================
st.divider()

st.subheader("Loan Details")

if not filtered.empty:

    selected_id = st.selectbox(
        "Select Loan ID",
        filtered["loan_id"].tolist()
    )

    loan = filtered[
        filtered["loan_id"] == selected_id
    ].iloc[0]

    st.markdown("### Borrower Information")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Loan ID",
        int(loan["loan_id"])
    )

    col2.metric(
        "Education",
        loan["education"]
    )

    col3.metric(
        "Employment",
        loan["self_employed"]
    )

    st.markdown("### Financial Information")

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Annual Income",
        f"{loan['income_annum']:,}"
    )

    col5.metric(
        "Loan Amount",
        f"{loan['loan_amount']:,}"
    )

    col6.metric(
        "CIBIL Score",
        int(loan["cibil_score"])
    )

    st.markdown("### Asset Information")

    col7, col8, col9, col10 = st.columns(4)

    col7.metric(
        "Residential Assets",
        f"{loan['residential_assets_value']:,}"
    )

    col8.metric(
        "Commercial Assets",
        f"{loan['commercial_assets_value']:,}"
    )

    col9.metric(
        "Luxury Assets",
        f"{loan['luxury_assets_value']:,}"
    )

    col10.metric(
        "Bank Assets",
        f"{loan['bank_asset_value']:,}"
    )

    st.markdown("### Loan Status")

    if loan["loan_status"] == "Approved":
        st.success("Loan Approved")
    else:
        st.error("Loan Rejected")

else:
    st.warning("No loan records found.")

# =========================
# 13. EXPORT CSV
# =========================
st.divider()

st.subheader("Export Loan Data")

st.download_button(
    label="Download Loan Data (CSV)",
    data=filtered.to_csv(
        index=False
    ).encode("utf-8-sig"),
    file_name="nova_bank_loan_data.csv",
    mime="text/csv"
)

st.caption(
    "Nova Bank Credit Risk Analytics"
)
