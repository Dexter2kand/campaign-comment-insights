
import streamlit as st
import pandas as pd
import plotly.express as px

from database import get_connection, init_database
from fda_matching import match_reactions

st.set_page_config(
    page_title="Campaign Intelligence",
    page_icon="📊",
    layout="wide"
)

init_database()

COLORS = {
    "positive": "#2DD4BF",
    "neutral": "#94A3B8",
    "negative": "#F87171"
}

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        max-width: 1600px;
    }

    [data-testid="stMetric"] {
        background-color: #151F30;
        border: 1px solid #263449;
        border-radius: 12px;
        padding: 22px;
    }

    [data-testid="stMetricValue"] {
        color: #FB923C;
        font-weight: 700;
    }

    [data-testid="stSidebar"] {
        background-color: #101827;
        border-right: 1px solid #263449;
    }

    h1, h2, h3 {
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


def query(sql):
    conn = get_connection()
    try:
        return pd.read_sql_query(sql, conn)
    finally:
        conn.close()


def metric(sql):
    return int(query(sql).iloc[0, 0])


def style_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#151F30",
        plot_bgcolor="#151F30",
        font_color="#F1F5F9",
        margin=dict(l=25, r=25, t=45, b=25),
        height=360,
        legend_title_text=""
    )
    return fig


# Sidebar

with st.sidebar:

    st.title("🧠 Campaign AI")
    st.caption("CAMPAIGN INTELLIGENCE PLATFORM")

    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Overview",
            "Campaign Analysis",
            "FDA Intelligence",
            "Reaction Matching",
            "Human Review"
        ]
    )

    st.divider()

    st.markdown("**SYSTEM INFORMATION**")

    st.caption("Database: SQLite")
    st.caption("AI Model: Qwen 2.5 3B")
    st.caption("Safety: Hybrid Screening")
    st.caption("Data Source: openFDA")

    st.divider()

    st.caption("Campaign Comment Insights")
    st.caption("Version 0.1.0")


# Current classifications only

df = query("""
    SELECT
        c.comment_id,
        c.post_id,
        c.text,
        p.product_id,
        p.name AS product,
        p.active_ingredient,
        ca.campaign_id,
        ca.name AS campaign,
        cl.topic,
        cl.sentiment,
        cl.side_effect_flag,
        cl.reason
    FROM comments c
    JOIN classifications cl
        ON c.comment_id = cl.comment_id
        AND c.content_hash = cl.content_hash
    LEFT JOIN posts po
        ON c.post_id = po.post_id
    LEFT JOIN campaigns ca
        ON po.campaign_id = ca.campaign_id
    LEFT JOIN products p
        ON ca.product_id = p.product_id
""")


# OVERVIEW

if page == "Overview":

    st.title("Campaign Intelligence")
    st.caption(
        "Pharmaceutical campaign analytics "
        "and adverse event screening"
    )

    st.divider()

    total = metric(
        "SELECT COUNT(*) FROM comments"
    )

    classified = len(df)

    flagged = int(
        df["side_effect_flag"].sum()
    )

    products = metric(
        "SELECT COUNT(*) FROM products"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Comments", total)
    c2.metric("AI Classified", classified)
    c3.metric("Needs Human Review", flagged)
    c4.metric("Products", products)

    st.markdown("### Processing Status")

    progress = classified / total if total else 0

    st.progress(min(progress, 1.0))

    st.caption(
        f"{classified:,} of {total:,} comments classified"
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Sentiment Distribution")

        if not df.empty:

            sentiment = (
                df["sentiment"]
                .value_counts()
                .rename_axis("sentiment")
                .reset_index(name="count")
            )

            fig = px.pie(
                sentiment,
                names="sentiment",
                values="count",
                hole=0.68,
                color="sentiment",
                color_discrete_map=COLORS
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        else:
            st.info("Waiting for classified comments.")

    with right:

        st.subheader("Topic Distribution")

        if not df.empty:

            topics = (
                df["topic"]
                .value_counts()
                .rename_axis("topic")
                .reset_index(name="count")
            )

            fig = px.bar(
                topics,
                x="count",
                y="topic",
                orientation="h",
                color_discrete_sequence=["#38BDF8"]
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        else:
            st.info("Waiting for topic data.")

    st.subheader("Potential Side Effects by Product")

    product_summary = query("""
        SELECT
            p.product_id,
            p.name AS product,
            p.active_ingredient,
            SUM(
                CASE WHEN cl.side_effect_flag = 1
                THEN 1 ELSE 0 END
            ) AS flagged_comments
        FROM products p
        LEFT JOIN campaigns ca
            ON p.product_id = ca.product_id
        LEFT JOIN posts po
            ON ca.campaign_id = po.campaign_id
        LEFT JOIN comments c
            ON po.post_id = c.post_id
        LEFT JOIN classifications cl
            ON c.comment_id = cl.comment_id
            AND c.content_hash = cl.content_hash
        GROUP BY p.product_id,
                 p.name,
                 p.active_ingredient
    """)

    if not product_summary.empty:

        fig = px.bar(
            product_summary,
            x="product",
            y="flagged_comments",
            color_discrete_sequence=["#FB923C"]
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    else:
        st.info("Waiting for product data.")


# CAMPAIGN ANALYSIS

elif page == "Campaign Analysis":

    st.title("Campaign Analysis")
    st.caption("Customer sentiment across campaigns")

    st.divider()

    if not df.empty:

        products = sorted(
            df["product"].dropna().unique()
        )

        selected = st.selectbox(
            "Filter by Product",
            ["All Products"] + products
        )

        filtered = df.copy()

        if selected != "All Products":
            filtered = filtered[
                filtered["product"] == selected
            ]

        summary = (
            filtered
            .groupby([
                "campaign_id",
                "campaign",
                "sentiment"
            ])
            .size()
            .reset_index(name="count")
        )

        summary["campaign_label"] = (
            summary["campaign"].fillna("Unnamed")
            + " (" + summary["campaign_id"] + ")"
        )

        fig = px.bar(
            summary,
            x="campaign_label",
            y="count",
            color="sentiment",
            color_discrete_map=COLORS,
            barmode="stack"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

        st.subheader("Campaign Comments")

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Waiting for campaign data.")


# FDA INTELLIGENCE

elif page == "FDA Intelligence":

    st.title("FDA Intelligence")

    st.caption(
        "Reported reactions from the openFDA database"
    )

    st.info(
        "Reported events do not establish causality "
        "or the probability of adverse reactions."
    )

    products = query("""
        SELECT product_id, name, active_ingredient
        FROM products
    """)

    reactions = query("""
        SELECT *
        FROM fda_reactions
        ORDER BY report_count DESC
    """)

    if not products.empty:

        product_id = st.selectbox(
            "Select Product",
            products["product_id"].tolist(),
            format_func=lambda value: products.loc[
                products["product_id"] == value,
                "name"
            ].iloc[0]
        )

        product = products[
            products["product_id"] == product_id
        ].iloc[0]

        ingredient = product["active_ingredient"]

        flagged = df[
            (df["product_id"] == product_id)
            & (df["side_effect_flag"] == 1)
        ]

        c1, c2 = st.columns(2)

        c1.metric(
            "Flagged Product Comments",
            len(flagged)
        )

        c2.metric(
            "Active Ingredient",
            ingredient or "Unknown"
        )

        filtered = reactions[
            reactions["active_ingredient"]
            .str.casefold()
            == str(ingredient).casefold()
        ]

    elif not reactions.empty:

        st.warning(
            "API test data only. "
            "Product dataset not yet imported."
        )

        ingredient = st.selectbox(
            "Active Ingredient",
            reactions["active_ingredient"].unique()
        )

        filtered = reactions[
            reactions["active_ingredient"] == ingredient
        ]

    else:
        filtered = reactions

    if not filtered.empty:

        fig = px.bar(
            filtered.sort_values("report_count"),
            x="report_count",
            y="reaction",
            orientation="h",
            color_discrete_sequence=["#FB923C"]
        )

        fig = style_chart(fig)
        fig.update_layout(height=500)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No FDA reactions available.")
# REACTION MATCHING

elif page == "Reaction Matching":

    st.title("AI & FDA Reaction Matching")

    st.caption(
        "Comparison of detected adverse reactions "
        "with openFDA reports"
    )

    st.divider()

    matching = pd.DataFrame(match_reactions())

    if not matching.empty:

        matched = matching[
            matching["status"] == "MATCH_FOUND"
        ]

        unmatched = matching[
            matching["status"] == "NO_MATCH_IN_CACHED_DATA"
        ]

        unspecified = matching[
            matching["status"] == "UNSPECIFIED_REACTION"
        ]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Flagged Comments",
            matching["comment_id"].nunique()
        )

        c2.metric("FDA Matches", len(matched))
        c3.metric("Not in Cache", len(unmatched))
        c4.metric("Unspecified", len(unspecified))

        st.divider()

        summary = (
            matching["status"]
            .value_counts()
            .rename_axis("status")
            .reset_index(name="count")
        )

        fig = px.pie(
            summary,
            names="status",
            values="count",
            hole=0.65,
            color="status",
            color_discrete_map={
                "MATCH_FOUND": "#2DD4BF",
                "NO_MATCH_IN_CACHED_DATA": "#FB923C",
                "UNSPECIFIED_REACTION": "#94A3B8",
                "UNKNOWN_PRODUCT": "#F87171"
            }
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

        st.subheader("Reaction Matching Results")

        selected_status = st.selectbox(
            "Filter by Status",
            ["All"] + sorted(
                matching["status"].unique().tolist()
            )
        )

        filtered = matching.copy()

        if selected_status != "All":

            filtered = filtered[
                filtered["status"] == selected_status
            ]

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Export Matching Report",
            data=filtered.to_csv(index=False),
            file_name="fda_matching_report.csv",
            mime="text/csv"
        )

        st.warning(
            "FDA reports do not establish causality. "
            "No cached match does not mean that a reaction "
            "has never been reported. "
            "Human expert review is required."
        )

    else:

        st.info("No flagged reactions available.")

# HUMAN REVIEW

elif page == "Human Review":

    st.title("Human Review Queue")

    st.warning(
        "Potential adverse reactions require "
        "human expert review."
    )

    flagged = df[
        df["side_effect_flag"] == 1
    ].copy()

    c1, c2 = st.columns(2)

    c1.metric(
        "Comments Requiring Review",
        len(flagged)
    )

    c2.metric(
        "Affected Products",
        flagged["product_id"].nunique()
    )

    st.divider()

    search = st.text_input(
        "Search comments",
        placeholder="Search symptoms or keywords..."
    )

    if search:
        flagged = flagged[
            flagged["text"].str.contains(
                search,
                case=False,
                regex=False,
                na=False
            )
        ]

    if not flagged.empty:

        columns = [
            "comment_id",
            "post_id",
            "product",
            "campaign",
            "text",
            "sentiment",
            "reason"
        ]

        st.dataframe(
            flagged[columns],
            use_container_width=True,
            hide_index=True,
            height=450
        )

        st.download_button(
            "Export Review Queue",
            data=flagged[columns].to_csv(index=False),
            file_name="human_review.csv",
            mime="text/csv"
        )

    else:
        st.info("No flagged comments available.")


st.divider()

st.caption(
    "Campaign Comment Insights | "
    "AI-assisted analytics | Human oversight required"
)
