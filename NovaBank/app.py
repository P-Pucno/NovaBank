
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
# =========================
# 1. CẤU HÌNH TRANG
# =========================
st.set_page_config(
    page_title="Nova Bank Credit Risk Analytics",
    page_icon="🏦",
    layout="wide"
)

# =========================
# 2. ĐỌC DỮ LIỆU
# =========================
@st.cache_data
def load_data():
    df = pd.read_csv(Path(__file__).parent / "data" / "loan_approval_dataset.csv")
    df.columns = df.columns.str.strip()

    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    return df

df = load_data()

# =========================
# 3. CSS GIAO DIỆN
# =========================
st.markdown("""
<style>
.stApp {
    background-color: #101114;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #191b20;
    border-right: 1px solid #444;
}

.kpi {
    background: linear-gradient(145deg, #292c33, #1b1d22);
    border: 1px solid #50535a;
    border-radius: 13px;
    padding: 20px 10px;
    text-align: center;
    min-height: 110px;
}

.kpi h2 {
    color: white;
    font-size: 25px;
    margin: 0;
}

.kpi p {
    color: #bfc1c7;
    font-size: 13px;
    margin-top: 8px;
}

h1, h2, h3 {
    color: white !important;
}

[data-testid="stMetric"] {
    background-color: #202228;
    padding: 12px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)


# =========================
# 4. ADVANCED SIDEBAR FILTERS
# =========================

st.sidebar.title("🏦 NOVA BANK")
st.sidebar.caption("CREDIT RISK ANALYTICS")
st.sidebar.divider()

st.sidebar.subheader("Data Filters")

# Education
education = st.sidebar.selectbox(
    "Education",
    ["All"] + sorted(df["education"].unique().tolist())
)

# Employment
employment = st.sidebar.selectbox(
    "Employment Type",
    ["All"] + sorted(df["self_employed"].unique().tolist())
)

# Loan Status
status = st.sidebar.selectbox(
    "Loan Status",
    ["All"] + sorted(df["loan_status"].unique().tolist())
)

# Loan Term
loan_term = st.sidebar.selectbox(
    "Loan Term (Years)",
    ["All"] + sorted(df["loan_term"].unique().tolist())
)

st.sidebar.divider()
st.sidebar.subheader("Advanced Filters")

# Income Range
income_min = int(df["income_annum"].min())
income_max = int(df["income_annum"].max())

income_range = st.sidebar.slider(
    "Annual Income",
    min_value=income_min,
    max_value=income_max,
    value=(income_min, income_max),
    step=100000
)

# Loan Amount Range
loan_min = int(df["loan_amount"].min())
loan_max = int(df["loan_amount"].max())

loan_range = st.sidebar.slider(
    "Loan Amount",
    min_value=loan_min,
    max_value=loan_max,
    value=(loan_min, loan_max),
    step=100000
)

# CIBIL Score
cibil_min = int(df["cibil_score"].min())
cibil_max = int(df["cibil_score"].max())

cibil_range = st.sidebar.slider(
    "CIBIL Score",
    min_value=cibil_min,
    max_value=cibil_max,
    value=(cibil_min, cibil_max),
    step=10
)

# Search Loan ID
search_id = st.sidebar.text_input(
    "Search Loan ID",
    placeholder="Enter loan ID..."
)


# =========================
# 5. APPLY ALL FILTERS
# =========================

filtered = df.copy()

# Education Filter
if education != "All":
    filtered = filtered[
        filtered["education"] == education
    ]

# Employment Filter
if employment != "All":
    filtered = filtered[
        filtered["self_employed"] == employment
    ]

# Loan Status Filter
if status != "All":
    filtered = filtered[
        filtered["loan_status"] == status
    ]

# Loan Term Filter
if loan_term != "All":
    filtered = filtered[
        filtered["loan_term"] == loan_term
    ]

# Income Filter
filtered = filtered[
    filtered["income_annum"].between(
        income_range[0],
        income_range[1]
    )
]

# Loan Amount Filter
filtered = filtered[
    filtered["loan_amount"].between(
        loan_range[0],
        loan_range[1]
    )
]

# CIBIL Score Filter
filtered = filtered[
    filtered["cibil_score"].between(
        cibil_range[0],
        cibil_range[1]
    )
]

# Search Loan ID
if search_id.strip():
    filtered = filtered[
        filtered["loan_id"].astype(str).str.contains(
            search_id.strip(),
            case=False,
            regex=False
        )
    ]

# =========================
# 6. TIÊU ĐỀ
# =========================
st.title("NOVA BANK CREDIT RISK ANALYTICS")
st.markdown("### Portfolio Overview")
st.divider()
st.info(
    f"Showing {len(filtered):,} / {len(df):,} loan records"
)
# =========================
# 7. TÍNH TOÁN KPI
# =========================
total_loans = len(filtered)

total_amount = filtered["loan_amount"].sum()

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

approval = (
    (filtered["loan_status"] == "Approved").mean() * 100
    if total_loans > 0 else 0
)

# =========================
# 8. HIỂN THỊ KPI CARDS
# =========================
kpis = [
    ("TOTAL LOANS", f"{total_loans:,}"),
    ("TOTAL LOAN AMOUNT", f"{total_amount:,.0f}"),
    ("AVERAGE LOAN VALUE", f"{avg_loan:,.0f}"),
    ("AVERAGE INCOME", f"{avg_income:,.0f}"),
    ("AVERAGE CIBIL SCORE", f"{avg_cibil:.1f}"),
    ("APPROVAL RATE", f"{approval:.2f}%")
]

cols = st.columns(6)

for col, (name, value) in zip(cols, kpis):
    with col:
        st.markdown(f"""
        <div class="kpi">
            <h2>{value}</h2>
            <p>{name}</p>
        </div>
        """, unsafe_allow_html=True)

st.write("")


# =========================
# 9. DATA VISUALIZATION
# =========================

if filtered.empty:
    st.warning("Không có dữ liệu phù hợp với bộ lọc.")

else:
    color_map = {
        "Approved": "#13a6b5",
        "Rejected": "#f47c32"
    }

    # ROW 1
    col1, col2 = st.columns(2)

    # 1. LOAN APPROVAL DISTRIBUTION
    with col1:
        st.subheader("Loan Approval Distribution")

        status_data = (
            filtered["loan_status"]
            .value_counts()
            .rename_axis("loan_status")
            .reset_index(name="total")
        )

        fig1 = px.pie(
            status_data,
            names="loan_status",
            values="total",
            hole=0.6,
            color="loan_status",
            color_discrete_map=color_map
        )

        fig1.update_traces(
            textinfo="percent+label",
            textfont_size=12
        )

        fig1.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=330,
            legend_title_text=""
        )

        st.plotly_chart(fig1, use_container_width=True)

    # 2. LOANS BY EDUCATION
    with col2:
        st.subheader("Loans by Education")

        education_data = (
            filtered.groupby(
                ["education", "loan_status"]
            ).size().reset_index(name="total")
        )

        fig2 = px.bar(
            education_data,
            x="education",
            y="total",
            color="loan_status",
            barmode="group",
            color_discrete_map=color_map,
            text="total"
        )

        fig2.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=330,
            xaxis_title="Education",
            yaxis_title="Number of Loans",
            legend_title_text=""
        )

        st.plotly_chart(fig2, use_container_width=True)

    # ROW 2
    col3, col4 = st.columns(2)

    # 3. CIBIL SCORE DISTRIBUTION
    with col3:
        st.subheader("CIBIL Score Distribution")

        fig3 = px.histogram(
            filtered,
            x="cibil_score",
            color="loan_status",
            nbins=25,
            barmode="overlay",
            opacity=0.75,
            color_discrete_map=color_map
        )

        fig3.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=330,
            xaxis_title="CIBIL Score",
            yaxis_title="Number of Borrowers",
            legend_title_text=""
        )

        st.plotly_chart(fig3, use_container_width=True)

    # 4. AVERAGE LOAN BY LOAN TERM
    with col4:
        st.subheader("Average Loan by Loan Term")

        term_data = (
            filtered.groupby("loan_term")["loan_amount"]
            .mean()
            .reset_index()
        )

        fig4 = px.bar(
            term_data,
            x="loan_term",
            y="loan_amount",
            color="loan_amount",
            color_continuous_scale="Oranges",
            text_auto=".2s"
        )

        fig4.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=330,
            xaxis_title="Loan Term",
            yaxis_title="Average Loan Amount",
            coloraxis_showscale=False
        )

        st.plotly_chart(fig4, use_container_width=True)

    # ROW 3
    col5, col6 = st.columns(2)

    # 5. INCOME VS LOAN AMOUNT
    with col5:
        st.subheader("Income vs Loan Amount")

        fig5 = px.scatter(
            filtered,
            x="income_annum",
            y="loan_amount",
            color="loan_status",
            color_discrete_map=color_map,
            hover_data=["loan_id", "cibil_score"],
            opacity=0.65
        )

        fig5.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=350,
            xaxis_title="Annual Income",
            yaxis_title="Loan Amount",
            legend_title_text=""
        )

        st.plotly_chart(fig5, use_container_width=True)

    # 6. ASSET VALUE ANALYSIS
    with col6:
        st.subheader("Asset Value Analysis")

        asset_columns = [
            "residential_assets_value",
            "commercial_assets_value",
            "luxury_assets_value",
            "bank_asset_value"
        ]

        asset_data = (
            filtered.groupby("loan_status")[asset_columns]
            .mean()
            .reset_index()
            .melt(
                id_vars="loan_status",
                var_name="asset_type",
                value_name="average_value"
            )
        )

        fig6 = px.bar(
            asset_data,
            x="asset_type",
            y="average_value",
            color="loan_status",
            barmode="group",
            color_discrete_map=color_map
        )

        fig6.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=350,
            xaxis_title="Asset Type",
            yaxis_title="Average Asset Value",
            legend_title_text=""
        )

        st.plotly_chart(fig6, use_container_width=True)

# =========================
# 10. BẢNG DỮ LIỆU
# =========================
st.divider()
st.subheader("Detailed Loan Data")

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

# =========================
# 11. EXPORT FILTERED DATA
# =========================

st.download_button(
    label="📥 Download Filtered Data (CSV)",
    data=filtered.to_csv(
        index=False
    ).encode("utf-8-sig"),
    file_name="nova_bank_filtered_data.csv",
    mime="text/csv"
)

st.caption(
    f"Nova Bank | Displaying {len(filtered):,} loan records"
)
