
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =========================
# 1. PAGE CONFIGURATION
# =========================
st.set_page_config(
    page_title="Borrower Risk Profiles",
    page_icon="👤",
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
    min-height: 105px;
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
# 4. SIDEBAR FILTERS
# =========================
st.sidebar.title("NOVA BANK")
st.sidebar.caption("BORROWER RISK PROFILES")
st.sidebar.divider()

st.sidebar.subheader("Borrower Filters")

education = st.sidebar.selectbox(
    "Education",
    ["All"] + sorted(df["education"].unique().tolist())
)

employment = st.sidebar.selectbox(
    "Employment Type",
    ["All"] + sorted(df["self_employed"].unique().tolist())
)

status = st.sidebar.selectbox(
    "Loan Status",
    ["All"] + sorted(df["loan_status"].unique().tolist())
)

cibil_range = st.sidebar.slider(
    "CIBIL Score",
    int(df["cibil_score"].min()),
    int(df["cibil_score"].max()),
    (
        int(df["cibil_score"].min()),
        int(df["cibil_score"].max())
    )
)

income_range = st.sidebar.slider(
    "Annual Income",
    int(df["income_annum"].min()),
    int(df["income_annum"].max()),
    (
        int(df["income_annum"].min()),
        int(df["income_annum"].max())
    )
)

# =========================
# 5. FILTER DATA
# =========================
filtered = df.copy()

if education != "All":
    filtered = filtered[
        filtered["education"] == education
    ]

if employment != "All":
    filtered = filtered[
        filtered["self_employed"] == employment
    ]

if status != "All":
    filtered = filtered[
        filtered["loan_status"] == status
    ]

filtered = filtered[
    filtered["cibil_score"].between(
        cibil_range[0], cibil_range[1]
    )
]

filtered = filtered[
    filtered["income_annum"].between(
        income_range[0], income_range[1]
    )
]

# =========================
# 6. PAGE HEADER
# =========================
st.title("NOVA BANK")
st.subheader("Borrower Risk Profiles")

st.caption(
    "Borrower financial characteristics "
    "and loan approval analysis"
)

st.divider()

if filtered.empty:
    st.warning("No borrower records match the selected filters.")
    st.stop()

# =========================
# 7. BORROWER KPI
# =========================
total_borrowers = len(filtered)

avg_income = filtered["income_annum"].mean()

avg_cibil = filtered["cibil_score"].mean()

avg_dependents = filtered["no_of_dependents"].mean()

total_assets = (
    filtered["residential_assets_value"]
    + filtered["commercial_assets_value"]
    + filtered["luxury_assets_value"]
    + filtered["bank_asset_value"]
)

avg_assets = total_assets.mean()

avg_loan_income = (
    filtered["loan_amount"] / 
    filtered["income_annum"].replace(0, float("nan"))
).mean() * 100

kpis = [
    ("TOTAL BORROWERS", f"{total_borrowers:,}"),
    ("AVG ANNUAL INCOME", f"{avg_income:,.0f}"),
    ("AVG CIBIL SCORE", f"{avg_cibil:.1f}"),
    ("AVG DEPENDENTS", f"{avg_dependents:.2f}"),
    ("AVG TOTAL ASSETS", f"{avg_assets:,.0f}"),
    ("AVG LOAN / INCOME", f"{avg_loan_income:.1f}%")
]

cols = st.columns(6)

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
# 8. CREDIT SCORE ANALYSIS
# =========================
col1, col2 = st.columns(2)

color_map = {
    "Approved": "#13a6b5",
    "Rejected": "#f47c32"
}

with col1:
    st.subheader("CIBIL Score Distribution")

    fig1 = px.histogram(
        filtered,
        x="cibil_score",
        color="loan_status",
        nbins=25,
        barmode="overlay",
        opacity=0.75,
        color_discrete_map=color_map
    )

    fig1.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        height=350,
        legend_title_text=""
    )

    st.plotly_chart(fig1, use_container_width=True)

# =========================
# 9. INCOME ANALYSIS
# =========================
with col2:
    st.subheader("Income by Loan Status")

    fig2 = px.box(
        filtered,
        x="loan_status",
        y="income_annum",
        color="loan_status",
        color_discrete_map=color_map,
        points="outliers"
    )

    fig2.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        height=350,
        legend_title_text=""
    )

    st.plotly_chart(fig2, use_container_width=True)

# =========================
# 10. ASSET ANALYSIS
# =========================
col3, col4 = st.columns(2)

with col3:
    st.subheader("Borrower Asset Composition")

    asset_columns = {
        "Residential Assets": "residential_assets_value",
        "Commercial Assets": "commercial_assets_value",
        "Luxury Assets": "luxury_assets_value",
        "Bank Assets": "bank_asset_value"
    }

    asset_data = pd.DataFrame({
        "Asset Type": list(asset_columns.keys()),
        "Average Value": [
            filtered[column].mean()
            for column in asset_columns.values()
        ]
    })

    fig3 = px.bar(
        asset_data,
        x="Asset Type",
        y="Average Value",
        color="Average Value",
        color_continuous_scale="Oranges",
        text_auto=".2s"
    )

    fig3.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        height=350,
        coloraxis_showscale=False
    )

    st.plotly_chart(fig3, use_container_width=True)

# =========================
# 11. DEPENDENTS ANALYSIS
# =========================
with col4:
    st.subheader("Dependents by Loan Status")

    dependents_data = (
        filtered.groupby(
            ["no_of_dependents", "loan_status"]
        ).size().reset_index(name="total")
    )

    fig4 = px.bar(
        dependents_data,
        x="no_of_dependents",
        y="total",
        color="loan_status",
        barmode="group",
        color_discrete_map=color_map
    )

    fig4.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        height=350,
        xaxis_title="Number of Dependents",
        yaxis_title="Number of Borrowers",
        legend_title_text=""
    )

    st.plotly_chart(fig4, use_container_width=True)

# =========================
# 12. BORROWER DETAILS
# =========================
st.divider()

st.subheader("Borrower Profile Details")

display_columns = [
    "loan_id",
    "no_of_dependents",
    "education",
    "self_employed",
    "income_annum",
    "loan_amount",
    "cibil_score",
    "loan_status"
]

st.dataframe(
    filtered[display_columns],
    use_container_width=True,
    hide_index=True
)

# =========================
# 13. EXPORT DATA
# =========================
st.download_button(
    "Download Borrower Data",
    data=filtered.to_csv(
        index=False
    ).encode("utf-8-sig"),
    file_name="borrower_profiles.csv",
    mime="text/csv"
)

st.caption(
    f"Nova Bank | {len(filtered):,} borrower records"
)
