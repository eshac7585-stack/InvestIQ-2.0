from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# =========================================================
# INVESTIQ 2.0 - INDIA'S INVESTMENT BEHAVIOUR DASHBOARD
# =========================================================

PURPLE = "#7041C5"
PINK = "#E85C9A"
LAVENDER = "#A78BFA"

PALETTE = [
    PURPLE,
    PINK,
    LAVENDER,
    "#F4A6C8",
    "#8B65CC",
    "#D7B5F0",
    "#B65B9A",
    "#C9B5E8",
]

SEBI_PAGE = (
    "https://www.sebi.gov.in/reports-and-statistics/"
    "research/jan-2026/investor-survey-2025-_99170.html"
)

SEBI_PDF = (
    "https://www.sebi.gov.in/sebi_data/commondocs/"
    "jan-2026/Investor%20Survey%202025%20Main%20Report.pdf"
)

UN_WPP = "https://population.un.org/wpp/"

# UN World Population Prospects 2024:
# Medium-variant projection for 1 July 2026.
INDIA_POPULATION_2026 = 1_476_625_576

# Approximate national household estimates used for context.
INDIA_HOUSEHOLDS_CRORE = 33.72
SECURITIES_HOUSEHOLDS_CRORE = 3.21


# =========================================================
# NAVIGATION
# =========================================================

def navigate_to(title):
    """Navigate through the existing sidebar radio widget."""
    st.session_state.nav_page = title


def safe_count(df, column):
    """Count unique non-empty values if a column exists."""
    if column not in df.columns:
        return 0

    return df[column].dropna().nunique()


# =========================================================
# MAIN DASHBOARD
# =========================================================

def render(ctx):

    df = ctx["df"].copy()

    # -----------------------------------------------------
    # HERO IMAGE
    # -----------------------------------------------------

    banner_path = (
        Path(__file__).resolve().parents[1]
        / "assets"
        / "dashboard_banner.png"
    )

    if banner_path.exists():
        st.image(
            str(banner_path),
            use_container_width=True
        )
    else:
        st.markdown(
            """
            <div class="hero">
                <div class="hero-kicker">
                    INVESTIQ 2.0 · INDIA
                </div>

                <h1>India's Investment Behaviour</h1>

                <p>
                    Discover how India saves, invests and grows.
                    Explore traditional savings and modern
                    investment opportunities.
                </p>

                <div style="
                    margin-top:22px;
                    font-size:12px;
                    font-weight:800;
                    letter-spacing:2px;
                    color:#F8E8FF;">
                    EXPLORE · ANALYZE · PROTECT · INVEST
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.warning(
            "Add dashboard_banner.png inside the assets folder "
            "to display the dashboard image."
        )

    st.caption(
        "India's population figure is a UN projection. "
        "Investment participation figures are household-level "
        "estimates, not individual investor counts."
    )

    st.divider()

    # -----------------------------------------------------
    # INDIA AT A GLANCE
    # -----------------------------------------------------

    st.subheader("India at a glance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "India's population",
        "147.66 crore",
        "2026 UN projection"
    )

    c2.metric(
        "Estimated households",
        "33.72 crore",
        "National household estimate"
    )

    c3.metric(
        "Securities-market participation",
        "9.5%",
        "About 3.21 crore households"
    )

    c4.metric(
        "Fixed deposit ownership",
        "Nearly 1 in 2",
        "SEBI household survey"
    )

    st.caption(
        "Population: UN World Population Prospects 2024, "
        "2026 medium-variant projection. Household and investment "
        "participation figures: SEBI Investor Survey 2025."
    )

    st.divider()

    # -----------------------------------------------------
    # ACTUAL INDIAN INVESTMENT BEHAVIOUR
    # -----------------------------------------------------

    st.subheader(
        "Which investment methods do Indian households use?"
    )

    st.write(
        "Traditional savings products remain widely used in India, "
        "while participation in securities-market products is lower."
    )

    # SEBI describes FD and life-insurance ownership approximately.
    # 50 and 25 are visual reference values, NOT exact survey results.

    participation = pd.DataFrame(
        {
            "Investment method": [
                "Fixed deposits",
                "Life insurance",
                "Mutual funds / ETFs",
                "Stocks / shares",
            ],

            "Households (%)": [
                50.0,
                25.0,
                6.7,
                5.3,
            ],

            "Survey finding": [
                "Nearly half",
                "Close to a quarter",
                "6.7%",
                "5.3%",
            ],

            "Precision": [
                "Approximate visual reference",
                "Approximate visual reference",
                "Reported percentage",
                "Reported percentage",
            ],
        }
    )

    fig_participation = px.bar(
        participation,
        x="Households (%)",
        y="Investment method",
        orientation="h",
        color="Investment method",
        text="Survey finding",
        color_discrete_sequence=[
            PURPLE,
            PINK,
            LAVENDER,
            "#E6A0CA",
        ],
        hover_data={
            "Households (%)": False,
            "Survey finding": True,
            "Precision": True,
        },
    )

    fig_participation.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Survey finding: %{text}"
            "<extra></extra>"
        ),
    )

    fig_participation.update_layout(
        height=390,
        showlegend=False,
        xaxis_title="Household participation (%)",
        yaxis_title="",
        xaxis=dict(
            range=[0, 62],
            ticksuffix="%",
            gridcolor="#E8DFF5",
        ),
        margin=dict(
            t=25,
            b=25,
            l=10,
            r=130,
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="DM Sans",
            color="#292238",
        ),
    )

    st.plotly_chart(
        fig_participation,
        use_container_width=True
    )

    st.caption(
        "Fixed deposits and life insurance are shown using approximate "
        "visual reference values because the survey summary describes "
        "them as 'nearly half' and 'close to a quarter'. "
        "They are not exact percentages."
    )

    st.info(
        "Mutual fund/ETF participation is 6.7%, while direct "
        "stock/share participation is 5.3%. These categories overlap "
        "because one household may invest in both."
    )

    # -----------------------------------------------------
    # MARKET-LINKED INVESTMENT STATISTICS
    # -----------------------------------------------------

    st.markdown(
        "#### Market-linked investment participation"
    )

    m1, m2, m3 = st.columns(3)

    m1.metric(
        "Mutual funds / ETFs",
        "6.7%",
        "About 2.26 crore households*"
    )

    m2.metric(
        "Stocks / shares",
        "5.3%",
        "About 1.79 crore households*"
    )

    m3.metric(
        "Any securities product",
        "9.5%",
        "About 3.21 crore households"
    )

    st.caption(
        "*Approximate household counts calculated by applying "
        "SEBI's participation percentages to the 33.72 crore "
        "household estimate. Categories overlap."
    )

    st.link_button(
        "Read official SEBI Investor Survey 2025",
        SEBI_PAGE
    )

    st.link_button(
        "Open the complete SEBI survey report (PDF)",
        SEBI_PDF
    )

    st.divider()

    # -----------------------------------------------------
    # INVESTIQ WORKBOOK STATISTICS
    # -----------------------------------------------------

    st.subheader(
        "Explore investment options inside InvestIQ"
    )

    categories = safe_count(df, "Category")

    government_records = 0

    if "Government Backed" in df.columns:

        government_records = (
            df["Government Backed"]
            .fillna("")
            .astype(str)
            .str.contains(
                r"\byes\b|government-backed",
                case=False,
                regex=True
            )
            .sum()
        )

    a, b, c = st.columns(3)

    a.metric(
        "Investment options",
        f"{len(df):,}"
    )

    b.metric(
        "Investment categories",
        f"{categories:,}"
    )

    c.metric(
        "Government-backed records",
        f"{government_records:,}"
    )

    st.caption(
        "These numbers describe the original "
        "New_Investment_Dataset.xlsx workbook. "
        "They are not counts of Indian investors."
    )

    left, right = st.columns(2)

    # -----------------------------------------------------
    # CATEGORY PIE CHART
    # -----------------------------------------------------

    with left:

        st.markdown(
            "#### Investment category distribution"
        )

        if "Category" in df.columns:

            category_data = (
                df["Category"]
                .fillna("Not specified")
                .astype(str)
                .value_counts()
                .rename_axis("Category")
                .reset_index(name="Options")
            )

            fig_pie = px.pie(
                category_data,
                names="Category",
                values="Options",
                hole=0.45,
                color_discrete_sequence=PALETTE,
            )

            fig_pie.update_traces(
                textposition="inside",
                textinfo="percent+label",
                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Options: %{value}<br>"
                    "Dataset share: %{percent}"
                    "<extra></extra>"
                ),
            )

            fig_pie.update_layout(
                height=430,
                margin=dict(
                    t=20,
                    b=15,
                    l=5,
                    r=5,
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(
                    family="DM Sans",
                    color="#292238",
                ),
                legend_title_text="Categories",
            )

            st.plotly_chart(
                fig_pie,
                use_container_width=True
            )

            st.caption(
                "This chart represents the distribution of "
                "investment options in the project workbook, "
                "not the popularity of methods among Indians."
            )

        else:
            st.info(
                "The Category column was not found."
            )

    # -----------------------------------------------------
    # RISK DISTRIBUTION
    # -----------------------------------------------------

    with right:

        st.markdown(
            "#### Investment risk distribution"
        )

        if "Risk Level" in df.columns:

            risk_data = (
                df["Risk Level"]
                .fillna("Not specified")
                .value_counts()
                .rename_axis("Risk level")
                .reset_index(name="Options")
            )

            fig_risk = px.bar(
                risk_data,
                x="Options",
                y="Risk level",
                orientation="h",
                color="Risk level",
                text="Options",
                color_discrete_sequence=PALETTE,
            )

            fig_risk.update_layout(
                height=430,
                showlegend=False,
                xaxis_title="Number of workbook options",
                yaxis_title="",
                margin=dict(
                    t=20,
                    b=20,
                    l=5,
                    r=10,
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(
                    family="DM Sans",
                    color="#292238",
                ),
            )

            st.plotly_chart(
                fig_risk,
                use_container_width=True
            )

        else:
            st.info(
                "Risk information is unavailable in the workbook."
            )

    st.divider()

    # -----------------------------------------------------
    # INVESTIQ MODULE NAVIGATION
    # -----------------------------------------------------

    st.subheader(
        "Explore InvestIQ Centres"
    )

    st.write(
        "Continue exploring the platform's investment, "
        "financial awareness and security tools."
    )

    tiles = [
        (
            "Investment Explorer",
            "Explore and compare investment options."
        ),
        (
            "Smart Recommendations",
            "Find suitable options using your goals and risk profile."
        ),
        (
            "Calculators",
            "Calculate SIP, lump sum and financial goals."
        ),
        (
            "Virtual Portfolio",
            "Create and monitor a simulated portfolio."
        ),
        (
            "My Watchlist",
            "Save and track your preferred investments."
        ),
        (
            "RBI Scheme Centre",
            "Explore RBI-linked securities and savings schemes."
        ),
        (
            "Financial Security Centre",
            "Review suspicious URLs, messages and QR destinations."
        ),
        (
            "Official Intelligence",
            "Explore financial announcements from official institutions."
        ),
        (
            "Reports Centre",
            "Generate and access investment reports."
        ),
        (
            "Settings & About",
            "Manage your account and platform information."
        ),
    ]

    for start in range(0, len(tiles), 2):

        cols = st.columns(2)

        for col, (title, description) in zip(
            cols,
            tiles[start:start + 2]
        ):

            with col:

                with st.container(border=True):

                    st.markdown(
                        f"**{title}**"
                    )

                    st.write(description)

                    st.button(
                        f"Open {title}",
                        key=f"dashboard_open_{start}_{title}",
                        use_container_width=True,
                        on_click=navigate_to,
                        args=(title,),
                    )

    # -----------------------------------------------------
    # SOURCES AND DATA TRANSPARENCY
    # -----------------------------------------------------

    st.divider()

    with st.expander(
        "Sources, methodology and data limitations"
    ):

        st.markdown(
            f"""
            **India's population**

            - UN World Population Prospects 2024.
            - 2026 medium-variant projection:
              **1,476,625,576 people**.
            - [United Nations population data]({UN_WPP})

            **Household investment behaviour**

            - SEBI Investor Survey 2025.
            - Estimated Indian household base:
              approximately **33.72 crore**.
            - **9.5%** participate in at least one securities-market
              product, approximately **3.21 crore households**.
            - **6.7%** hold mutual funds/ETFs.
            - **5.3%** hold stocks/shares.
            - Nearly half hold fixed deposits.
            - Close to a quarter invest in life insurance.
            - Around **80%** prioritise capital preservation.
            - [Official SEBI survey]({SEBI_PAGE})
            - [Full survey report]({SEBI_PDF})

            **Project workbook**

            Investment option, category and risk charts are calculated
            from the original `New_Investment_Dataset.xlsx` file.

            **Important definitions**

            - Population counts people; investment participation
              percentages refer to households.
            - A household may own multiple investment products.
            - Participation percentages therefore overlap and do
              not add up to 100%.
            - Fixed deposit and life insurance descriptions are
              approximate, not exact percentages.
            - Workbook records are not investor counts.
            - Survey statistics are not live market data.
            """
        )

        st.caption(
            "InvestIQ 2.0 is an educational platform. "
            "Always check the original source and reporting period "
            "before making financial decisions."
        )