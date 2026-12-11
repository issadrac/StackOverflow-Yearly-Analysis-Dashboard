from pathlib import Path
from html import escape

import numpy as np
import pandas as pd
import streamlit as st
import altair as alt


CHART_PALETTE = [
    "#4F8FB5", "#C96B5E", "#5EA878", "#9475A9", "#C2922E",
    "#5A7FA4", "#4E9C88", "#A96F91", "#9B8A4C", "#4A82A8",
    "#B8795E", "#5B9A70", "#8969A0", "#B58727", "#5C86A3",
    "#A65F6D", "#4D9364", "#805F99", "#A98532", "#5680A0",
]


@alt.theme.register("dashboard_light", enable=True)
def dashboard_light_theme() -> alt.theme.ThemeConfig:
    return alt.theme.ThemeConfig({
        "config": {
            "background": "transparent",
            "view": {
                "fill": "transparent",
                "stroke": "transparent",
            },
            "range": {
                "category": CHART_PALETTE,
            },
            "axis": {
                "labelColor": "#425466",
                "titleColor": "#203047",
                "gridColor": "#dbe4ee",
                "domainColor": "#b9c7d6",
                "tickColor": "#b9c7d6",
            },
            "legend": {
                "labelColor": "#425466",
                "titleColor": "#203047",
                "orient": "right",
                "labelLimit": 300,
                "offset": 0,
            },
            "title": {
                "color": "#203047",
            },
        }
    })


st.set_page_config(
    page_title="Stack Overflow YoY Analysis",
    page_icon="📊",
    layout="wide",
)


st.markdown(
    """
    <style>
        :root {
            --dashboard-ink: var(--st-text-color, var(--text-color, #203047));
            --dashboard-muted: var(--st-text-color, var(--text-color, #334155));
            --dashboard-border: var(--st-border-color, #dbe4ee);
            --dashboard-surface: var(
                --st-secondary-background-color,
                var(--secondary-background-color, #fbfcfe)
            );
            --dashboard-accent: var(--st-primary-color, var(--primary-color, #6f9db8));
        }

        [data-testid="stSidebar"] {
            background-color: var(--dashboard-surface) !important;
            border-right: 1px solid var(--dashboard-border);
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3 {
            color: var(--dashboard-ink);
            letter-spacing: -0.02em;
        }

        p, label {
            color: var(--dashboard-muted);
        }

        [data-testid="stMarkdownContainer"] p {
            font-size: 1.2rem;
            line-height: 1.6;
            width: 60%;
            max-width: 60%;
        }

        .research-questions {
            font-size: 1.35rem;
            line-height: 1.7;
        }

        [data-testid="stMarkdownContainer"] p.numeric-explanation {
            width: auto;
            max-width: none;
        }

        [data-testid="stMarkdownContainer"] p.model-explanation {
            width: 100%;
            max-width: none;
        }

        div[data-testid="element-container"]:has(p.model-explanation),
        div[data-testid="element-container"]:has(p.model-explanation) [data-testid="stMarkdownContainer"] {
            width: 100% !important;
            max-width: none !important;
        }

        [data-testid="stMarkdownContainer"] p.attitude-footer {
            width: 100%;
            max-width: none;
        }

        [data-testid="stMetric"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stMetric"] p {
            width: auto;
            max-width: none;
        }

        [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stFormSubmitButton"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stFormSubmitButton"] button {
            width: auto;
            max-width: none;
        }

        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        [data-testid="stSelectbox"] p,
        [data-testid="stMultiSelect"] p,
        [data-testid="stRadio"] p,
        [data-testid="stSlider"] p,
        [data-testid="stNumberInput"] p,
        [data-testid="stTextInput"] p,
        [data-testid="stTextArea"] p {
            width: auto;
            max-width: none;
        }

        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p {
            font-size: 0.8rem;
            line-height: 1.4;
        }

        [data-testid="stToggle"] label,
        [data-testid="stToggle"] label p,
        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] label p {
            color: #334155 !important;
            font-size: 0.8rem;
            line-height: 1.4;
            width: auto;
            max-width: none;
        }

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p {
            color: #334155 !important;
            opacity: 0.95;
            font-weight: 400;
        }

        [data-testid="stMetric"] {
            background: var(--dashboard-surface);
            border: 1px solid var(--dashboard-border);
            border-radius: 0.8rem;
            padding: 1rem 1.1rem;
            width: min(100%, 280px);
            margin: 0 auto 0 0;
            box-shadow: 0 5px 18px rgba(42, 66, 94, 0.07);
        }

        [data-testid="stMetricValue"] {
            color: var(--dashboard-ink);
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 0.35rem;
            border-bottom: 1px solid var(--dashboard-border);
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 0.55rem 0.55rem 0 0;
            color: var(--dashboard-muted);
            padding: 0.65rem 1rem;
        }

        .stTabs [aria-selected="true"] {
            color: var(--dashboard-accent);
            background: color-mix(in srgb, var(--dashboard-accent) 15%, var(--dashboard-surface));
        }

        .tab-index {
            position: fixed;
            top: 16rem;
            left: auto;
            right: 5rem;
            width: 9.5rem;
            z-index: 999;
            display: flex;
            flex-direction: column;
            align-items: stretch;
            gap: 0.35rem;
            margin: 0;
            padding: 0.5rem 0.65rem;
            background: color-mix(in srgb, var(--dashboard-surface) 94%, transparent);
            border: 1px solid var(--dashboard-border);
            border-radius: 0.7rem;
            box-shadow: 0 4px 14px rgba(42, 66, 94, 0.08);
            backdrop-filter: blur(8px);
        }

        .tab-index-label {
            margin-right: 0;
            margin-bottom: 0.15rem;
            color: var(--dashboard-muted);
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }

        .tab-index a {
            display: inline-block;
            width: 100%;
            padding: 0.3rem 0.55rem;
            color: var(--dashboard-muted) !important;
            border: 1px solid var(--dashboard-border);
            border-radius: 0.45rem;
            font-size: 0.82rem;
            line-height: 1.2;
            text-decoration: none !important;
            white-space: nowrap;
        }

        .tab-index a:hover {
            color: var(--dashboard-accent) !important;
            border-color: var(--dashboard-accent);
            background: color-mix(in srgb, var(--dashboard-accent) 12%, transparent);
        }

        .tab-anchor {
            height: 0;
            scroll-margin-top: 4rem;
        }

        .stTabs [data-baseweb="tab-panel"],
        .stTabs [role="tabpanel"],
        .stTabs [data-testid="stTabPanel"] {
            box-sizing: border-box;
            padding-left: 0 !important;
            padding-right: 11.75rem !important;
        }

        @media (max-width: 900px) {
            .tab-index {
                position: sticky;
                top: 0.5rem;
                left: auto;
                right: auto;
                width: 100%;
                flex-direction: row;
                flex-wrap: wrap;
            }

            .tab-index-label {
                margin-right: 0.25rem;
                margin-bottom: 0;
            }

            .tab-index a {
                width: auto;
            }

            .stTabs [data-baseweb="tab-panel"],
            .stTabs [role="tabpanel"],
            .stTabs [data-testid="stTabPanel"] {
                padding-left: 0 !important;
                padding-right: 0 !important;
            }
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid var(--dashboard-border);
            border-radius: 0.7rem;
            overflow: hidden;
            box-shadow: 0 4px 14px rgba(42, 66, 94, 0.05);
        }

        div[data-testid="stVegaLiteChart"],
        div[data-testid="stArrowVegaLiteChart"] {
            background: #fbfcfe;
            border: 1px solid var(--dashboard-border);
            border-radius: 1rem;
            padding: 0.75rem;
            box-sizing: border-box;
            width: 100% !important;
            max-width: 100% !important;
            overflow: visible;
            box-shadow: 0 5px 18px rgba(42, 66, 94, 0.06);
        }

        div[data-testid="stVegaLiteChart"] .vega-embed,
        div[data-testid="stArrowVegaLiteChart"] .vega-embed,
        div[data-testid="stVegaLiteChart"] .vega-embed > svg,
        div[data-testid="stArrowVegaLiteChart"] .vega-embed > svg {
            width: calc(100% - 24px) !important;
            max-width: calc(100% - 24px) !important;
        }


        div[data-testid="stVegaLiteChart"] .vega-embed,
        div[data-testid="stArrowVegaLiteChart"] .vega-embed {
            overflow: hidden !important;
        }

        div[data-testid="stVegaLiteChart"] svg,
        div[data-testid="stArrowVegaLiteChart"] svg {
            display: block;
            width: calc(100% - 24px) !important;
            max-width: calc(100% - 24px) !important;
        }

        [data-testid="column"] div[data-testid="stVegaLiteChart"],
        [data-testid="column"] div[data-testid="stArrowVegaLiteChart"] {
            border-radius: 0;
            border: 0;
            background: transparent;
            padding: 0;
            box-shadow: none;
            overflow: visible;
            position: relative;
            width: 100% !important;
            max-width: 100% !important;
        }

        [data-testid="stHorizontalBlock"]:has(div[data-testid="stVegaLiteChart"]),
        [data-testid="stHorizontalBlock"]:has(div[data-testid="stArrowVegaLiteChart"]) {
            background: #fbfcfe;
            border: 1px solid var(--dashboard-border);
            border-radius: 1rem;
            padding: 0.75rem;
            box-sizing: border-box;
            width: 100% !important;
            max-width: 100% !important;
            overflow: visible;
            box-shadow: 0 5px 18px rgba(42, 66, 94, 0.06);
        }

        [data-testid="stHorizontalBlock"]:has(div[data-testid="stVegaLiteChart"]) div[data-testid="stVegaLiteChart"],
        [data-testid="stHorizontalBlock"]:has(div[data-testid="stArrowVegaLiteChart"]) div[data-testid="stArrowVegaLiteChart"],
        [data-testid="stHorizontalBlock"]:has(div[data-testid="stVegaLiteChart"]) [data-testid="stElementContainer"],
        [data-testid="stHorizontalBlock"]:has(div[data-testid="stArrowVegaLiteChart"]) [data-testid="stElementContainer"] {
            border: 0 !important;
            border-radius: 0 !important;
            box-shadow: none !important;
        }

        [data-testid="stHorizontalBlock"] [data-testid="column"] {
            border-left: 0 !important;
            border-right: 0 !important;
        }

        div[data-testid="element-container"]:has(.attitude-layout-marker)
        + div[data-testid="element-container"] [data-testid="stHorizontalBlock"] {
            background: transparent;
            border: 0;
            padding: 0;
            box-shadow: none;
        }

        div[data-testid="element-container"]:has(.attitude-layout-marker)
        + div[data-testid="element-container"] [data-testid="stHorizontalBlock"] [data-testid="stVegaLiteChart"] {
            background: #fbfcfe;
            border: 1px solid var(--dashboard-border) !important;
            border-radius: 1rem !important;
            padding: 0.75rem !important;
            box-shadow: 0 5px 18px rgba(42, 66, 94, 0.06) !important;
        }

        .stButton > button,
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div {
            border-color: var(--dashboard-border);
            border-radius: 0.55rem;
        }

        .stButton > button {
            min-width: 7rem;
            white-space: nowrap;
        }

        .stAlert {
            border-radius: 0.7rem;
        }

    </style>
    """,
    unsafe_allow_html=True,
)


def tab_index(tab_name, items):
    links = "".join(
        f'<a href="#{anchor}">{escape(label)}</a>'
        for label, anchor in items
    )
    st.markdown(
        f'<nav class="tab-index"><span class="tab-index-label">On {escape(tab_name)}</span>{links}</nav>',
        unsafe_allow_html=True,
    )


def tab_anchor(anchor):
    st.markdown(f'<div id="{anchor}" class="tab-anchor"></div>', unsafe_allow_html=True)


PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "data" / "survey" / "combined_2019_2026.csv"
RESULTS_DIR = PROJECT_DIR / "data" / "models" / "ai"
SIMPLE_DIR = PROJECT_DIR / "data" / "simple"
COMPENSATION_RESULT = PROJECT_DIR / "data" / "summaries" / "FinalCompensationDataFrame.csv"
COMPENSATION_MODEL_RESULT = (
    PROJECT_DIR
    / "data"
    / "models"
    / "compensation"
    / "compensation_model_coefficients.csv"
)
LANGUAGE_RESULT = PROJECT_DIR / "data" / "summaries" / "All_Language_Percents_DF.csv"
LANGUAGE_USE_BY_X_DIR = PROJECT_DIR / "data" / "language_use_by_X"

VARIABLE_INFO = {
    "Year": ("Survey year of the response.", False),
    "Age": ("Respondent age group.", False),
    "Country": ("Country where the respondent lives.", False),
    "EdLevel": ("Highest level of formal education completed.", False),
    "OrgSize": ("Approximate size of the respondent's organization.", False),
    "YearsCodePro": ("Number of years the respondent has coded professionally.", False),
    "WorkExp": ("Total years of professional work experience.", False),
    "Industry": ("Industry in which the respondent works.", True),
    "DevType": ("Developer role or roles selected by the respondent.", True),
    "ConvertedCompYearly": ("Annual compensation converted to a common currency.", False),
    "LanguageHaveWorkedWith": ("Programming languages the respondent has worked with.", True),
    "LanguageWantToWorkWith": ("Programming languages the respondent wants to work with.", True),
    "AISelect": ("Whether, or which types of, AI tools the respondent selected.", True),
    "AISent": ("Respondent's sentiment toward AI tools.", False),
    "AIAcc": ("Respondent's assessment of AI accuracy.", False),
    "AIComplex": ("Respondent's assessment of AI complexity.", False),
}
SENTIMENT_MAP = {
    "Not sure": "Unsure",
    "Neutral": "Indifferent",
    "Somewhat favorable": "Favorable",
    "Somewhat unfavorable": "Unfavorable",
}
SENTIMENT_ORDER = [
    "Very favorable",
    "Favorable",
    "Indifferent",
    "Unfavorable",
    "Very unfavorable",
    "Unsure",
]
LIKERT_COLORS = ["#B64B58", "#D66A45", "#D0D3D6", "#5D9BC0", "#2F729E"]
LIKERT_COLORS_WITH_UNSURE = ["#B64B58", "#D66A45", "#D0D3D6", "#5D9BC0", "#2F729E", "#707070"]
ATTITUDE_COLORS_WITH_UNSURE = ["#3E9A5C", "#72B985", "#D7AE27", "#D7793F", "#C04A59", "#707070"]
MISSING_LABEL = "N/A"
COUNTRY_ORDER = [
    "United States of America",
    "India",
    "Germany",
    "United Kingdom",
    "Canada",
    "France",
    "Brazil",
    "Poland",
    "Australia",
    "Netherlands",
    "Russian Federation",
    "Spain",
    "Italy",
    "Sweden",
    "Switzerland",
    "Turkey",
    "Pakistan",
    "Ukraine",
    "China",
]
EXCLUDED_LANGUAGE_CATEGORIES = {
    "Bash/Shell/PowerShell",
    "Bash/Shell",
    "Bash/Shell (all shells)",
    "PowerShell",
}
ATTITUDE_RESULT_FILES = {
    "AI sentiment": {
        "Age": ("AISent_by_Age_attitudes.csv", SENTIMENT_ORDER),
        "Education level": ("AISent_by_EdLevel_attitudes.csv", SENTIMENT_ORDER),
    },
    "AI accuracy": {
        "Age": ("AIAcc_by_Age_attitudes.csv", [
            "Highly trust",
            "Somewhat trust",
            "Neither trust nor distrust",
            "Somewhat distrust",
            "Highly distrust",
        ]),
        "Education level": ("AIAcc_by_EdLevel_attitudes.csv", [
            "Highly trust",
            "Somewhat trust",
            "Neither trust nor distrust",
            "Somewhat distrust",
            "Highly distrust",
        ]),
    },
    "AI complexity": {
        "Age": ("AIComplex_by_Age_attitudes.csv", [
            "Very well at handling complex tasks",
            "Good, but not great at handling complex tasks",
            "Neither good or bad at handling complex tasks",
            "Bad at handling complex tasks",
            "Very poor at handling complex tasks",
            "I don't use AI tools for complex tasks / I don't know",
        ]),
        "Education level": ("AIComplex_by_EdLevel_attitudes.csv", [
            "Very well at handling complex tasks",
            "Good, but not great at handling complex tasks",
            "Neither good or bad at handling complex tasks",
            "Bad at handling complex tasks",
            "Very poor at handling complex tasks",
            "I don't use AI tools for complex tasks / I don't know",
        ]),
    },
}
ATTITUDE_COLUMN_INFO = {
    "AI sentiment": ("AISent", SENTIMENT_ORDER),
    "AI accuracy": ("AIAcc", ATTITUDE_RESULT_FILES["AI accuracy"]["Age"][1]),
    "AI complexity": ("AIComplex", ATTITUDE_RESULT_FILES["AI complexity"]["Age"][1]),
}


@st.cache_data(show_spinner="Loading Stack Overflow survey data…")
def load_csv(path: str) -> pd.DataFrame:
    """Load the survey once per file path and normalize the year column."""
    frame = pd.read_csv(path, low_memory=False)
    if "Year" in frame.columns:
        frame["Year"] = pd.to_numeric(frame["Year"], errors="coerce").astype("Int64")
    return frame


@st.cache_data(show_spinner=False)
def load_optional_csv(path: str, modified_time: float | None = None) -> pd.DataFrame:
    """Load one of the project's saved analysis outputs when it exists."""
    return pd.read_csv(path, low_memory=False)


def load_simple_csv(path: Path) -> pd.DataFrame:
    """Load a Simple result and refresh it when the file is regenerated."""
    return load_optional_csv(str(path), path.stat().st_mtime)


LANGUAGE_USE_COMPARISON_LABELS = {
    "Age": "Age",
    "AIAcc": "AI accuracy",
    "AIComplex": "AI complexity",
    "AISelect": "AI use",
    "AISent": "AI sentiment",
    "DevType": "Developer type",
    "EdLevel": "Education level",
    "LanguageHaveWorkedWith": "Programming language",
    "OrgSize": "Organization size",
}


def load_language_use_by_x() -> dict[str, pd.DataFrame]:
    """Load language-by-comparison matrices prepared for the heatmap."""
    if not LANGUAGE_USE_BY_X_DIR.exists():
        return {}

    results = {}
    for path in sorted(LANGUAGE_USE_BY_X_DIR.glob("language_use_by_*.csv")):
        comparison = path.stem.removeprefix("language_use_by_")
        frame = load_simple_csv(path).copy()
        if frame.empty:
            continue
        year_column = "Year" if "Year" in frame.columns else None
        group_candidates = [column for column in frame.columns if column != year_column]
        if not group_candidates:
            continue
        group_column = group_candidates[0]
        frame = frame.rename(columns={group_column: "Group"})
        if year_column is not None:
            frame["Year"] = pd.to_numeric(frame["Year"], errors="coerce")
        frame["Group"] = frame["Group"].fillna(MISSING_LABEL).astype(str).str.strip()
        frame = frame.loc[:, ~frame.columns.duplicated()]
        id_columns = ["Group"] + (["Year"] if year_column is not None else [])
        language_columns = [column for column in frame.columns if column not in id_columns]
        for column in language_columns:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
        long_frame = frame.melt(
            id_vars=id_columns,
            value_vars=language_columns,
            var_name="Language",
            value_name="Percentage",
        ).dropna(subset=["Percentage"])
        if not long_frame.empty:
            results[comparison] = long_frame
    return results


def build_cross_attitude_frame(
    frame: pd.DataFrame,
    attitude_measure: str,
    comparison_measure: str,
) -> pd.DataFrame:
    """Build yearly attitude percentages grouped by another AI-attitude response."""
    attitude_column, attitude_order = ATTITUDE_COLUMN_INFO[attitude_measure]
    comparison_column, comparison_order = ATTITUDE_COLUMN_INFO[comparison_measure]
    columns = ["Year", attitude_column, comparison_column]
    if any(column not in frame.columns for column in columns):
        return pd.DataFrame(columns=["Year", "Group", "Attitude", "Percentage"])

    working = frame[columns].dropna().copy()
    if attitude_column == "AISent":
        working[attitude_column] = working[attitude_column].astype(str).replace(SENTIMENT_MAP)
    else:
        working[attitude_column] = working[attitude_column].astype(str).str.strip()
    if comparison_column == "AISent":
        working[comparison_column] = working[comparison_column].astype(str).replace(SENTIMENT_MAP)
    else:
        working[comparison_column] = working[comparison_column].astype(str).str.strip()

    working = working[
        working[attitude_column].isin(attitude_order)
        & working[comparison_column].isin(comparison_order)
    ]
    counts = (
        working.groupby(["Year", comparison_column, attitude_column])
        .size()
        .rename("Respondents")
        .reset_index()
    )
    if counts.empty:
        return pd.DataFrame(columns=["Year", "Group", "Attitude", "Percentage"])

    totals = counts.groupby(["Year", comparison_column])["Respondents"].transform("sum")
    counts["Percentage"] = counts["Respondents"].div(totals).mul(100)
    return counts.rename(
        columns={comparison_column: "Group", attitude_column: "Attitude"}
    )[["Year", "Group", "Attitude", "Percentage"]]


def clean_label(value: object) -> str:
    return str(value).replace("_", " ").strip()


def categorize_ai_response(value: object) -> object:
    """Mirror ai_analysis.py's make_ai_select categorization for display only."""
    if pd.isna(value):
        return pd.NA
    text = str(value).strip()
    if text.startswith(("No,", "I don")):
        return "Does not use AI"
    if text.startswith("Yes"):
        return "Uses AI"
    return pd.NA


def categorize_ai_response_all_years(value: object) -> object:
    """Categorize the descriptive trend, including the 2026 multi-select format."""
    if pd.isna(value):
        return pd.NA
    text = str(value).strip().lower()
    if not text or text in {"na", "nan"}:
        return pd.NA
    if text.startswith("no,"):
        return "Does not use AI"
    no_ai_phrases = ("i don't use ai tools", "i don’t use ai tools")
    if any(phrase in text for phrase in no_ai_phrases):
        remaining = text
        for phrase in no_ai_phrases:
            remaining = remaining.replace(phrase, "")
        if not remaining.strip(" ;,\t"):
            return "Does not use AI"
    return "Uses AI"


def value_counts(frame: pd.DataFrame, column: str, limit: int = 10) -> pd.DataFrame:
    counts = (
        frame[column]
        .fillna(MISSING_LABEL)
        .astype(str)
        .value_counts()
        .rename_axis(clean_label(column))
        .reset_index(name="Respondents")
    )
    label_column = clean_label(column)
    regular = counts[counts[label_column] != MISSING_LABEL].head(limit)
    missing = counts[counts[label_column] == MISSING_LABEL]
    counts = pd.concat([regular, missing], ignore_index=True)
    return counts


def category_sort_values(frame: pd.DataFrame, column: str) -> list[str]:
    """Return category labels with N/A forced to the bottom."""
    values = frame[column].astype(str).tolist()
    return [value for value in values if value != MISSING_LABEL] + (
        [MISSING_LABEL] if MISSING_LABEL in values else []
    )


def yearly_category_counts(
    frame: pd.DataFrame,
    category_column: str,
    limit: int = 10,
    multi_select: bool = False,
    include_na: bool = False,
    top_per_year: bool = False,
) -> tuple[pd.DataFrame, list[str]]:
    """Count categories by year, keeping the most common categories in a stable order."""
    working = frame[["Year", category_column]].copy()
    working = working.dropna(subset=["Year"])
    if multi_select:
        working[category_column] = working[category_column].fillna("").astype(str).str.split(";")
        working = working.explode(category_column)
    working[category_column] = working[category_column].fillna(MISSING_LABEL).astype(str).str.strip()
    if multi_select:
        working.loc[working[category_column].eq(""), category_column] = MISSING_LABEL
    if not include_na:
        working = working[working[category_column] != MISSING_LABEL]
    yearly_totals = working.groupby("Year").size()
    counts = (
        working.groupby(["Year", category_column], dropna=False)
        .size()
        .reset_index(name="Respondents")
    )
    counts["Percent"] = counts["Respondents"].div(counts["Year"].map(yearly_totals)).mul(100)
    if top_per_year:
        counts = (
            counts.sort_values(["Year", "Respondents"], ascending=[True, False])
            .groupby("Year", group_keys=False)
            .head(limit)
        )
        category_order = []
    else:
        totals = working[category_column].value_counts()
        regular_categories = totals[totals.index != MISSING_LABEL].head(limit).index.tolist()
        category_order = regular_categories + ([MISSING_LABEL] if MISSING_LABEL in totals.index else [])
        counts = counts[counts[category_column].isin(category_order)]
    return counts, category_order


def load_simple_chart_data(
    result: pd.DataFrame,
    category_column: str,
    limit: int = 10,
    include_na: bool = False,
) -> pd.DataFrame:
    """Prepare a precomputed Simple result for the yearly chart layout."""
    frame = result.copy()
    frame["Year"] = pd.to_numeric(frame["Year"], errors="coerce")
    frame[category_column] = frame[category_column].fillna(MISSING_LABEL).astype(str).str.strip()
    frame.loc[frame[category_column].eq(""), category_column] = MISSING_LABEL
    if not include_na:
        frame = frame[frame[category_column] != MISSING_LABEL].copy()

    frame["Respondents"] = pd.to_numeric(frame["Count"], errors="coerce").fillna(0)
    percentage_column = "Percentage" if include_na else "Percentage_No_NA"
    frame["Percent"] = pd.to_numeric(frame[percentage_column], errors="coerce").fillna(0)
    frame = (
        frame.sort_values(["Year", "Respondents"], ascending=[True, False])
        .groupby("Year", group_keys=False)
        .head(limit)
    )
    return frame[["Year", category_column, "Respondents", "Percent"]]


def wilson_interval(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """Return a 95% Wilson interval for a proportion, on the 0–100 scale."""
    if total <= 0:
        return 0.0, 0.0
    p = successes / total
    denominator = 1 + z**2 / total
    center = (p + z**2 / (2 * total)) / denominator
    margin = z * ((p * (1 - p) / total + z**2 / (4 * total**2)) ** 0.5) / denominator
    return max(0.0, (center - margin) * 100), min(100.0, (center + margin) * 100)


def proportion_summary(frame: pd.DataFrame, group_column: str, flag_column: str) -> pd.DataFrame:
    """Summarize a Boolean indicator with a confidence interval for charting."""
    rows = []
    for group, group_frame in frame.groupby(group_column, dropna=False):
        total = len(group_frame)
        successes = int(group_frame[flag_column].sum())
        low, high = wilson_interval(successes, total)
        rows.append({
            group_column: group,
            "Percent": successes / total * 100 if total else 0,
            "CI low": low,
            "CI high": high,
            "Respondents": total,
        })
    return pd.DataFrame(rows).sort_values(group_column)


def likert_stacked_chart(
    frame: pd.DataFrame,
    category_order: list[str],
    title: str,
    show_legend: bool = True,
) -> alt.Chart:
    """Create a 100% horizontal stacked bar chart for ordered responses."""
    chart = (
        alt.Chart(frame)
        .mark_bar()
        .encode(
            y=alt.Y("Year:O", title=None),
            x=alt.X("Percentage:Q", title="Share of responses (%)", scale=alt.Scale(domain=[0, 100])),
            color=alt.Color(
                "Attitude:N",
                scale=alt.Scale(domain=category_order, range=ATTITUDE_COLORS_WITH_UNSURE[:len(category_order)]),
                sort=category_order,
                title=None,
                legend=None,
            ),
            order=alt.Order("_order:Q"),
            tooltip=[
                alt.Tooltip("Year:O", title="Year"),
                alt.Tooltip("Attitude:N", title="Response"),
                alt.Tooltip("Percentage:Q", title="Share", format=".1f"),
            ],
        )
        .properties(title=title, height=max(300, 48 * frame["Year"].nunique()))
    )
    return chart


def dashed_point_chart(frame: pd.DataFrame, x_title: str, y_title: str) -> alt.Chart:
    """Create the dashboard's consistent dashed-line chart with point markers."""
    chart_frame = frame.reset_index()
    x_column = chart_frame.columns[0]
    value_columns = chart_frame.columns[1:].tolist()
    series_legend = None if len(value_columns) == 1 else alt.Legend(title=None)
    return (
        alt.Chart(chart_frame)
        .transform_fold(value_columns, as_=["Series", "Value"])
        .mark_line(
            strokeDash=[6, 4],
            point=alt.OverlayMarkDef(filled=True, size=70),
        )
        .encode(
            x=alt.X(
                x_column,
                type="ordinal",
                title=x_title,
                axis=alt.Axis(labelAngle=0),
            ),
            y=alt.Y("Value:Q", title=y_title),
            color=alt.Color("Series:N", title=None, legend=series_legend),
            tooltip=[
                alt.Tooltip(x_column, title=x_title),
                alt.Tooltip("Series:N", title="Measure"),
                alt.Tooltip("Value:Q", title=y_title, format=",.2f"),
            ],
        )
        .properties(height=350)
    )


def yearly_attitude_distribution_chart(
    frame: pd.DataFrame,
    value_column: str,
    category_order: list[str],
    title: str,
    toggle_key: str,
    footer: str | None = None,
    not_asked_year: int | None = None,
) -> None:
    """Display an ordered attitude distribution by year as a horizontal stacked chart."""
    if value_column not in frame.columns or "Year" not in frame.columns:
        return

    st.subheader(title)
    st.caption(
        "AI users only; non-users were not asked this question.",
        help="Due to the limitations of the Stack Overflow survey, this is only among "
             "respondents that selected that they used AI."
    )
    #if not_asked_year is not None:
     #   st.caption(f"Was not asked in year {not_asked_year}")
    show_raw_counts = st.toggle(
        f"Show raw {title.lower()} respondent counts",
        value=False,
        key=toggle_key,
        help="By default, each year's responses are shown as percentages.",
    )
    counts = (
        frame.dropna(subset=["Year", value_column])
        .assign(Attitude=lambda data: data[value_column].astype(str))
        .groupby(["Year", "Attitude"])
        .size()
        .rename("Respondents")
        .reset_index()
    )
    counts = counts[counts["Attitude"].isin(category_order)].copy()
    if counts.empty:
        return
    counts["Percent"] = (
        counts["Respondents"]
        .div(counts.groupby("Year")["Respondents"].transform("sum"))
        .mul(100)
    )
    counts["Attitude"] = pd.Categorical(
        counts["Attitude"],
        categories=category_order,
        ordered=True,
    )
    measure = "Respondents" if show_raw_counts else "Percent"
    measure_title = "Respondents" if show_raw_counts else "Share of responses (%)"
    chart = (
        alt.Chart(counts.sort_values(["Year", "Attitude"]))
        .mark_bar()
        .encode(
            y=alt.Y("Year:O", title="Survey year", sort="ascending"),
            x=alt.X(
                f"{measure}:Q",
                title=measure_title,
                scale=alt.Scale(domain=[0, 100]) if not show_raw_counts else alt.Scale(zero=True),
                stack="zero",
            ),
            color=alt.Color(
                "Attitude:N",
                scale=alt.Scale(
                    domain=category_order,
                    range=ATTITUDE_COLORS_WITH_UNSURE[:len(category_order)],
                ),
                sort=category_order,
                legend=alt.Legend(
                    title="Response",
                    orient="top",
                    direction="horizontal",
                    columns=3,
                    labelLimit=180,
                    symbolSize=90,
                ),
            ),
            tooltip=[
                alt.Tooltip("Year:O", title="Year"),
                alt.Tooltip("Attitude:N", title="Response"),
                alt.Tooltip(
                    f"{measure}:Q",
                    title=measure_title,
                    format=".1f" if not show_raw_counts else ",",
                ),
            ],
        )
        .properties(height=350)
    )
    st.altair_chart(chart, width="stretch")
    if footer:
        st.markdown(
            f'<p class="attitude-footer">{escape(footer.replace(chr(10), " "))}</p>',
            unsafe_allow_html=True,
        )


def variable_details(frame: pd.DataFrame, column: str) -> tuple[str, str]:
    """Return a plain-language meaning and selections/free-response label."""
    meaning, is_multi_select = VARIABLE_INFO.get(
        column,
        ("Survey variable from the Stack Overflow developer survey.", False),
    )
    if is_multi_select:
        values = (
            frame[column]
            .dropna()
            .astype(str)
            .str.split(";")
            .explode()
            .str.strip()
        )
        selections = sorted(value for value in values.unique() if value and value.lower() != "nan")
        return meaning, "; ".join(selections) if selections else "No selections available"
    if pd.api.types.is_numeric_dtype(frame[column]):
        return meaning, "Free response"
    selections = sorted(frame[column].dropna().astype(str).unique().tolist())
    if len(selections) > 50:
        return meaning, "Free response"
    return meaning, "; ".join(selections) if selections else "No selections available"


st.title("How developers are changing")
st.caption("A narrative exploration of work, tools, compensation, and AI in the Stack Overflow developer survey.")


if DATA_FILE.exists():
    data = load_csv(str(DATA_FILE))
    source_label = DATA_FILE.name
else:
    data = pd.DataFrame()
    source_label = "No CSV selected"

compensation_result = load_optional_csv(str(COMPENSATION_RESULT)) if COMPENSATION_RESULT.exists() else pd.DataFrame()
compensation_model_result = (
    load_optional_csv(str(COMPENSATION_MODEL_RESULT))
    if COMPENSATION_MODEL_RESULT.exists()
    else pd.DataFrame()
)
language_result = load_optional_csv(str(LANGUAGE_RESULT)) if LANGUAGE_RESULT.exists() else pd.DataFrame()
ai_adoption_result = (
    load_optional_csv(str(RESULTS_DIR / "adoption_logistic_odds_ratios.csv"))
    if (RESULTS_DIR / "adoption_logistic_odds_ratios.csv").exists()
    else pd.DataFrame()
)
ai_association_result = (
    load_optional_csv(str(RESULTS_DIR / "adoption_cramers_v.csv"))
    if (RESULTS_DIR / "adoption_cramers_v.csv").exists()
    else pd.DataFrame()
)
ai_sentiment_result = (
    load_optional_csv(str(RESULTS_DIR / "sentiment_spearman.csv"))
    if (RESULTS_DIR / "sentiment_spearman.csv").exists()
    else pd.DataFrame()
)
ai_sentiment_model_result = (
    load_optional_csv(str(RESULTS_DIR / "sentiment_ordinal_logistic.csv"))
    if (RESULTS_DIR / "sentiment_ordinal_logistic.csv").exists()
    else pd.DataFrame()
)
compensation_vif_result = (
    load_optional_csv(str(PROJECT_DIR / "data" / "summaries" / "term_vif_results.csv"))
    if (PROJECT_DIR / "data" / "summaries" / "term_vif_results.csv").exists()
    else pd.DataFrame()
)
attitude_results = {
    label: {
        comparison: load_optional_csv(str(PROJECT_DIR / "data" / "attitudes" / filename))
        if (PROJECT_DIR / "data" / "attitudes" / filename).exists()
        else pd.DataFrame()
        for comparison, (filename, _) in comparisons.items()
    }
    for label, comparisons in ATTITUDE_RESULT_FILES.items()
}
simple_devtype_result = (
    load_simple_csv(SIMPLE_DIR / "simple_DevType.csv")
    if (SIMPLE_DIR / "simple_DevType.csv").exists()
    else pd.DataFrame()
)
simple_country_result = (
    load_simple_csv(SIMPLE_DIR / "simple_Country.csv")
    if (SIMPLE_DIR / "simple_Country.csv").exists()
    else pd.DataFrame()
)
simple_language_result = (
    load_simple_csv(SIMPLE_DIR / "simple_LanguageHaveWorkedWith.csv")
    if (SIMPLE_DIR / "simple_LanguageHaveWorkedWith.csv").exists()
    else pd.DataFrame()
)
language_use_by_x_results = load_language_use_by_x()

role_color_values = set()
for role_source in (data, simple_devtype_result):
    if "DevType" in role_source.columns:
        role_color_values.update(
            role_source["DevType"]
            .dropna()
            .astype(str)
            .str.split(";")
            .explode()
            .str.strip()
            .loc[lambda values: values.ne("")]
            .tolist()
        )
ROLE_COLOR_ORDER = sorted(role_color_values)


main_tab, compensation_tab, language_tab, ai_tab, graph_tab, about_tab = st.tabs([
    "Main Page",
    "Compensation",
    "Programming Language Adoption",
    "AI",
    "Create Graph",
    "About",
])


with main_tab:
    tab_index("Main Page", [
        ("Overview", "main-overview"),
        ("Roles by year", "main-respondents"),
        ("Location by year", "main-workplaces"),
    ])
    tab_anchor("main-overview")
    st.header("What is changing in software development?")
    st.markdown(
        """
        Software development is not changing in just one direction. Compensation,
        language choices, professional experience, and attitudes toward AI are
        moving at different speeds. This dashboard helps you follow those changes
        across survey years and ask better follow-up questions.
        """
    )
    st.markdown(
        """
        <ul class="research-questions">
            <li><strong>Are developers adopting AI, or merely experimenting with it?</strong></li>
            <li><strong>Which languages are becoming more common across the survey years?</strong></li>
            <li><strong>How do compensation and career experience differ by role?</strong></li>
            <li><strong>Do recognizable groups of respondents emerge from the answers?</strong></li>
        </ul>
        """,
        unsafe_allow_html=True,
    )

    if data.empty:
        st.warning("No survey data is available yet. Select a CSV from the sidebar to begin.")
    else:
        year_values = sorted(data["Year"].dropna().unique().tolist()) if "Year" in data else []
        metric_columns = st.columns([1.2, 1.2, 1.2, 6.4])
        metric_1, metric_2, metric_3 = metric_columns[:3]
        metric_1.metric("Survey responses", f"{len(data):,}")
        metric_2.metric("Survey years", f"{len(year_values):,}")
        metric_3.metric("Available fields", f"{len(data.columns):,}")

        if "Year" in data.columns:
            yearly = data["Year"].value_counts().sort_index().rename("Respondents")
            tab_anchor("main-evidence")
            st.subheader("First, understand the evidence")
            st.caption("The number of responses changes by year, so comparisons should be read as survey patterns—not a perfectly balanced panel.")
            st.altair_chart(
                dashed_point_chart(yearly, "Survey year", "Respondents").configure_legend(disable=True),
                width='stretch',
            )
            st.write(
                "From 2019 through 2023, the number of respondents fluctuated but remained relatively "
                "even, ranging from about 64,000 to 89,000 responses per year. Though, after 2023, at "
                "its respondent count peak, there has been a clear sharp almost linear decline of the number of respondents "
                "for the stack overflow survey. This decline coincides with the period of when AI and "
                "large language models became much more prominent, but the correlation alone cannot establish "
                "that the rise of AI caused the reduction in stack overflow participation."
            )

        show_raw_counts = st.toggle(
            "Show raw respondent counts",
            value=False,
            help="By default, bars show each category's percentage of that year's responses.",
        )
        include_na = st.toggle(
            "Include N/A responses",
            value=False,
            help="When enabled, N/A responses appear as a category and are included in the percentage denominator.",
        )
        chart_measure = "Respondents" if show_raw_counts else "Percent"
        chart_measure_title = "Respondents" if show_raw_counts else "Share of responses (%)"
        st.caption(
            "Percentages are calculated within each survey year after excluding N/A responses by default."
        )

        if not simple_devtype_result.empty:
            tab_anchor("main-respondents")
            st.subheader("Who answered the survey by year?")
            role_counts = load_simple_chart_data(
                simple_devtype_result,
                "DevType",
                include_na=include_na,
            )
            role_years = sorted(role_counts["Year"].unique().tolist())
            for row_start in range(0, len(role_years), 4):
                year_row = role_years[row_start:row_start + 4]
                row_role_counts = role_counts[role_counts["Year"].isin(year_row)]
                role_y_max = float(row_role_counts[chart_measure].max()) * 1.1 if not row_role_counts.empty else 1
                chart_columns = st.columns(4, gap=None)
                for chart_index, (chart_column, year) in enumerate(zip(chart_columns, year_row)):
                    year_roles = role_counts[role_counts["Year"] == year]
                    show_y_axis = chart_index == 0
                    role_chart = (
                        alt.Chart(year_roles)
                        .mark_bar()
                        .encode(
                            x=alt.X(
                                "DevType:N",
                                sort="-y",
                                title=None,
                                axis=alt.Axis(
                                    labelAngle=-60,
                                    labelLimit=400,
                                    labelOverlap=False,
                                    labelFontSize=12,
                                ),
                            ),
                            y=alt.Y(
                                f"{chart_measure}:Q",
                                title=chart_measure_title if show_y_axis else None,
                                scale=alt.Scale(domain=[0, role_y_max]),
                                axis=alt.Axis(
                                    labels=show_y_axis,
                                    ticks=show_y_axis,
                                    domain=show_y_axis,
                                ),
                            ),
                            color=alt.Color(
                                "DevType:N",
                                scale=alt.Scale(domain=ROLE_COLOR_ORDER, range=CHART_PALETTE),
                                legend=None,
                            ),
                            tooltip=[
                                "Year:O",
                                "DevType:N",
                                alt.Tooltip(
                                    f"{chart_measure}:Q",
                                    title=chart_measure_title,
                                    format=".1f" if not show_raw_counts else ",",
                                ),
                            ],
                        )
                        .properties(
                            title=alt.TitleParams(text=str(year), fontSize=16, anchor="middle", offset=12),
                            width="container",
                            height=600,
                            padding={"left": 8, "right": 8, "top": 8},
                        )
                    )
                    with chart_column:
                        st.altair_chart(role_chart, width='stretch')
            st.write(
                "Developer type is a multi-select question for the years of 2019-2022, so its category "
                "percentages can add up to more than 100%. For this reason, the chart is scaled to two "
                "different observed regions to keep as many groups as comparable as possible. "
                "Each year is not 100% perfectly comparable to one another since there are different amount "
                "of categorical selections for each year. The later a year is, the more categorical "
                "selections there are which results in percentages to be more spread out than previous years."
            )
        else:
            st.warning("Simple/simple_DevType.csv was not found, so this chart cannot be displayed.")

        if not simple_country_result.empty:
            tab_anchor("main-workplaces")
            st.subheader("Where were they working by year?")
            st.caption("Consider some caution when comparing because the number of respondents vary by year.")
            country_counts = load_simple_chart_data(
                simple_country_result,
                "Country",
                limit=1000,
                include_na=include_na,
            )
            allowed_countries = set(COUNTRY_ORDER)
            if include_na:
                allowed_countries.add(MISSING_LABEL)
            country_counts = country_counts[country_counts["Country"].isin(allowed_countries)]
            present_countries = set(country_counts["Country"].dropna().unique())
            country_order = [country for country in COUNTRY_ORDER if country in present_countries]
            if MISSING_LABEL in country_counts["Country"].values:
                country_order.append(MISSING_LABEL)
            st.altair_chart(
                alt.Chart(country_counts).mark_bar().encode(
                    x=alt.X("Year:O", title="Survey year"),
                    xOffset=alt.XOffset("Country:N", sort=country_order, title=None),
                    y=alt.Y(f"{chart_measure}:Q", title=chart_measure_title, scale=alt.Scale(zero=True)),
                    color=alt.Color("Country:N", sort=country_order, title="Country"),
                    tooltip=["Year:O", "Country:N", alt.Tooltip(f"{chart_measure}:Q", title=chart_measure_title, format=".1f" if not show_raw_counts else ",")],
                ).properties(height=420),
                width='stretch',
            )
            st.write(
                "The United States is the largest respondent group in every survey year, generally "
                "accounting for about 1/5 to 1/4 of responses. India, Germany, and the "
                "United Kingdom consistently follow, while Canada, France, Brazil, and Poland make up "
                "smaller but recurring groups. These results describe the geographic composition of the "
                "developers that responded to the stack overflow survey sample. The global distribution of developers is likely different to these results. "
            )
        else:
            st.warning("Simple/simple_Country.csv was not found, so this chart cannot be displayed.")

    st.caption(f"Data source: {source_label}")


with compensation_tab:
    tab_index("Compensation", [
        ("Overview", "comp-overview"),
        ("By developer type", "comp-role"),
        ("Model effects", "comp-model"),
    ])
    tab_anchor("comp-overview")
    st.subheader("Compensation")
    st.write("Explore annual compensation across survey years and developer groups.")

    if data.empty:
        st.info("Load a CSV from the sidebar to view compensation findings.")
    elif not {"ConvertedCompYearly", "ConvertedCompYearlyInflation"}.intersection(data.columns):
        st.warning("This dataset does not include a supported yearly compensation field.")
    else:
        us_only = st.checkbox(
            "Only include United States compensation data",
            value=True,
            help="Applies to the compensation summaries and developer-type table below.",
        )
        do_not_account_for_inflation = st.checkbox(
            "Do not account for inflation",
            value=False,
            help="Use ConvertedCompYearly instead of inflation-adjusted compensation values.",
        )
        compensation_column = (
            "ConvertedCompYearly"
            if do_not_account_for_inflation
            else "ConvertedCompYearlyInflation"
        )
        if compensation_column not in data.columns:
            fallback_column = "ConvertedCompYearly" if "ConvertedCompYearly" in data.columns else "ConvertedCompYearlyInflation"
            st.warning(
                f"{compensation_column} is not available; using {fallback_column} instead."
            )
            compensation_column = fallback_column
        compensation = data.copy()
        if us_only and "Country" in compensation.columns:
            compensation = compensation[compensation["Country"] == "United States of America"].copy()
        compensation["Compensation"] = pd.to_numeric(
            compensation[compensation_column], errors="coerce"
        )
        compensation = compensation[compensation["Compensation"] > 0]

        metric_columns = st.columns([1.2, 1.2, 1.2, 6.4])
        metric_1, metric_2, metric_3 = metric_columns[:3]
        metric_1.metric("Reported salaries", f"{len(compensation):,}")
        metric_2.metric("Median annual compensation", f"${compensation['Compensation'].median():,.0f}")

        if "Year" in compensation.columns:
            yearly_compensation = (
                compensation.groupby("Year")["Compensation"]
                .median()
                .rename("Median compensation")
                .reset_index()
            )
            tab_anchor("comp-year")
            st.subheader("Median compensation by year")
            st.altair_chart(
                dashed_point_chart(
                    yearly_compensation.set_index("Year"),
                    "Survey year",
                    "Median compensation ($)",
                ),
                width='stretch',
            )
            compensation_basis = (
                "These figures account for inflation, making the year-to-year comparison more meaningful."
                if not do_not_account_for_inflation
                else "These figures are nominal and do not account for inflation, so year-to-year comparisons should be interpreted cautiously."
            )
            st.write(
                f"{compensation_basis} Overall, median annual compensation remains strong and relatively "
                "consistent across the survey years. Though when scaled median compesation generally "
                "increases up until 2022 and then there is a slight downtrend ever since."
            )

        if "DevType" in compensation.columns and "Year" in compensation.columns:
            role_compensation = compensation[["Year", "DevType", "Compensation"]].copy()
            role_compensation["DevType"] = role_compensation["DevType"].fillna("").str.split(";")
            role_compensation = role_compensation.explode("DevType")
            role_compensation["DevType"] = role_compensation["DevType"].str.strip()
            role_compensation = role_compensation[role_compensation["DevType"].ne("")]
            role_compensation = (
                role_compensation
                .groupby(["Year", "DevType"])["Compensation"]
                .agg(Respondents="size", Median="median")
                .reset_index()
            )
            tab_anchor("comp-role")
            st.subheader("Median compensation by developer type")
            st.caption(
                "Developer types are multi-select for 2019-2022. A respondent who selected multiple roles "
                "is counted in each selected role. Each chart shows the top 10 developer types "
                "for that survey year, with at least 10 respondents per role."
            )
            if role_compensation.empty:
                st.warning("There are not enough compensation responses to chart developer types by year.")
            else:
                role_compensation = role_compensation[
                    role_compensation["Respondents"] >= 10
                ].copy()
                role_compensation["Year rank"] = role_compensation.groupby("Year")["Median"].rank(
                    method="first",
                    ascending=False,
                )
                role_compensation = role_compensation[role_compensation["Year rank"] <= 10].copy()
                role_y_max = float(role_compensation["Median"].max()) * 1.1
                role_years = sorted(role_compensation["Year"].unique().tolist())
                for row_start in range(0, len(role_years), 4):
                    year_row = role_years[row_start:row_start + 4]
                    chart_columns = st.columns(4, gap=None)
                    for chart_index, (chart_column, year) in enumerate(zip(chart_columns, year_row)):
                        year_roles = role_compensation[role_compensation["Year"] == year]
                        role_chart = (
                            alt.Chart(year_roles)
                            .mark_bar()
                            .encode(
                                x=alt.X(
                                    "DevType:N",
                                    sort=alt.SortField(field="Median", order="descending"),
                                    title=None,
                                    axis=alt.Axis(
                                        labelAngle=-60,
                                        labelLimit=180,
                                        labelOverlap=False,
                                        labelFontSize=11,
                                    ),
                                ),
                                y=alt.Y(
                                    "Median:Q",
                                    title="Median compensation ($)" if chart_index == 0 else None,
                                    scale=alt.Scale(domain=[0, role_y_max]),
                                    axis=alt.Axis(
                                        labels=chart_index == 0,
                                        ticks=chart_index == 0,
                                        domain=chart_index == 0,
                                    ),
                                ),
                                color=alt.Color(
                                    "DevType:N",
                                    scale=alt.Scale(domain=ROLE_COLOR_ORDER, range=CHART_PALETTE),
                                    legend=None,
                                ),
                                tooltip=[
                                    alt.Tooltip("Year:O", title="Survey year"),
                                    alt.Tooltip("DevType:N", title="Developer type"),
                                    alt.Tooltip("Median:Q", title="Median compensation", format="$,.0f"),
                                    alt.Tooltip("Respondents:Q", title="Respondents", format=",")
                                ],
                            )
                            .properties(
                                title=alt.TitleParams(
                                    text=str(year),
                                    fontSize=16,
                                    anchor="middle",
                                    offset=12,
                                ),
                                width="container",
                                height=500,
                                padding={"left": 8, "right": 8, "top": 8},
                            )
                        )
                        with chart_column:
                            st.altair_chart(role_chart, width='stretch')

        if not compensation_model_result.empty and {"term", "coefficient"}.issubset(
            compensation_model_result.columns
        ):
            model_terms = compensation_model_result.copy()
            model_terms["term"] = model_terms["term"].astype(str)
            model_terms["coefficient"] = pd.to_numeric(
                model_terms["coefficient"], errors="coerce"
            )
            model_terms = model_terms.dropna(subset=["coefficient"])
            model_terms[["variable", "Group"]] = model_terms["term"].str.extract(
                r"^C\(([^)]+)\)\[T\.(.*)\]$"
            )
            base_terms = model_terms[model_terms["variable"].notna()].copy()
            interaction_terms = model_terms.copy()
            interaction_terms[["interaction_variable", "interaction_group"]] = (
                interaction_terms["term"].str.extract(
                    r"^Year:C\(([^)]+)\)\[T\.(.*)\]$"
                )
            )
            interaction_terms = interaction_terms.dropna(
                subset=["interaction_variable", "interaction_group"]
            )
            variable_options = sorted(base_terms["variable"].unique().tolist())
            
            if variable_options:
                tab_anchor("comp-model")
                st.subheader("Model-estimated compensation effects")
                #formula_column, selector_column = st.columns([1.25, 1])
                st.write("OLS model formula:")
                st.latex(
                        r"""\begin{aligned}
                        ConvertedCompYearlyInflation {}&= Age + DevType + Edlevel \\& + WorkExp + OrgSize \\& + AISelect + Year
                                                     \\&+ Year \times Age + Year \times DevType \\& + Year \times Edlevel + Year \times WorkExp
                                                     \\&+ Year \times OrgSize + Year \times AISelect
                        \end{aligned}"""
                    )
                    
                selected_model_variable = st.radio(
                        "   \nModel variable to visualize",
                        variable_options,
                        format_func=clean_label,
                        horizontal=True,
                        key="model_variable_to_visualize",
                    )
                role_coefficients = base_terms[
                    base_terms["variable"] == selected_model_variable
                ].copy()
                if selected_model_variable in compensation_result.columns:
                    observed_groups = set(
                        compensation_result[selected_model_variable]
                        .dropna()
                        .astype(str)
                        .str.strip()
                        .loc[lambda values: values.ne("")]
                        .unique()
                    )
                    modeled_groups = set(role_coefficients["Group"].astype(str))
                    reference_groups = sorted(observed_groups - modeled_groups)
                    if reference_groups:
                        role_coefficients = pd.concat(
                            [
                                role_coefficients,
                                pd.DataFrame(
                                    {
                                        "Group": [reference_groups[0]],
                                        "coefficient": 0.0,
                                    }
                                ),
                            ],
                            ignore_index=True,
                        )
                selected_interactions = interaction_terms[
                    interaction_terms["interaction_variable"] == selected_model_variable
                ]
                model_start_year = 2023
                model_year_options = sorted(
                    compensation_result["Year"].dropna().astype(int).unique().tolist()
                    if "Year" in compensation_result.columns
                    else data["Year"].dropna().astype(int).unique().tolist()
                )
                interaction_lookup = selected_interactions.set_index("interaction_group")["coefficient"]
                effects_by_year = {}
                for model_year in model_year_options:
                    role_effects = role_coefficients[["Group", "coefficient"]].copy()
                    year_offset = model_year - model_start_year
                    role_effects["model_coefficient"] = role_effects.apply(
                        lambda row: row["coefficient"]
                        + year_offset * interaction_lookup.get(row["Group"], 0),
                        axis=1,
                    )
                    role_effects["Estimated effect"] = (
                        np.expm1(role_effects["model_coefficient"]) * 100
                    )
                    effects_by_year[model_year] = role_effects.sort_values("Estimated effect")

                all_effects = pd.concat(effects_by_year.values(), ignore_index=True)
                order_by_group = st.toggle(
                    "Order groups by name",
                    value=False,
                    key="compensation_order_by_group_desc_default",
                )
                if order_by_group:
                    available_groups = set(all_effects["Group"].unique().tolist())
                    preferred_group_order = {
                        "EdLevel": [
                            "Primary/elementary school",
                            "Secondary school",
                            "Some college",
                            "Associate degree",
                            "Bachelor's degree",
                            "Master's degree",
                            "Professional degree",
                            "Other",
                        ],
                        "OrgSize": [
                            "Just me - I am a freelancer, sole proprietor, etc.",
                            "2-9 employees",
                            "Less than 20 employees",
                            "20 to 99 employees",
                            "100 to 499 employees",
                            "500 to 999 employees",
                            "1,000 to 4,999 employees",
                            "5,000 to 9,999 employees",
                            "10,000 or more employees",
                            "I don’t know",
                            "NA",
                        ],
                        "Age": [
                            "Under 18 years old",
                            "18-24 years old",
                            "25-34 years old",
                            "35-44 years old",
                            "45-54 years old",
                            "55-64 years old",
                            "65 years or older",
                            "Prefer not to say",
                            "NA",
                        ],
                    }.get(selected_model_variable, [])
                    group_order = [
                        group for group in preferred_group_order if group in available_groups
                    ] + sorted(
                        available_groups.difference(preferred_group_order),
                        key=str.casefold,
                    )
                else:
                    group_order = None
                observed_min = float(all_effects["Estimated effect"].min())
                observed_max = float(all_effects["Estimated effect"].max())
                observed_span = max(observed_max - observed_min, 1.0)
                effect_domain = [
                    min(0.0, observed_min) - observed_span * 0.05,
                    max(0.0, observed_max) + observed_span * 0.05,
                ]

                st.markdown(
                    f"#### Model-estimated compensation effect by {clean_label(selected_model_variable)}"
                )
                st.caption(
                    "Bars show the estimated percentage difference from the model's reference "
                    "group in each model year. Positive values indicate higher "
                    "estimated compensation; negative values indicate lower estimated compensation."
                )
                chart_columns = st.columns(2, gap="large")
                for chart_index, model_year in enumerate(model_year_options):
                    chart_column = chart_columns[chart_index % 2]
                    role_effects = effects_by_year[model_year].copy()
                    if order_by_group:
                        group_rank = {
                            group: index for index, group in enumerate(group_order)
                        }
                        role_effects["_plot_order"] = role_effects["Group"].map(group_rank)
                    else:
                        role_effects["_plot_order"] = role_effects[
                            "Estimated effect"
                        ].rank(method="first", ascending=False)
                    ordered_groups = (
                        role_effects.sort_values("_plot_order", kind="stable")["Group"]
                        .tolist()
                    )
                    role_effects["Group"] = pd.Categorical(
                        role_effects["Group"],
                        categories=ordered_groups,
                        ordered=True,
                    )
                    role_effects = role_effects.sort_values(
                        "_plot_order", kind="stable"
                    )
                    effect_bars = (
                        alt.Chart(role_effects)
                        .mark_bar()
                        .encode(
                            y=alt.Y(
                                "Group:O",
                                sort=ordered_groups,
                                title=None,
                                axis=alt.Axis(labelLimit=260),
                            ),
                            x=alt.X(
                                "Estimated effect:Q",
                                title="Difference (%)",
                                scale=alt.Scale(domain=effect_domain, nice=False),
                                axis=alt.Axis(format="+.0f"),
                            ),
                            color=alt.condition(
                                alt.datum["Estimated effect"] >= 0,
                                alt.value("#D4771F"),
                                alt.value("#3F7197"),
                            ),
                            tooltip=[
                                alt.Tooltip("Group:N"),
                                alt.Tooltip("Estimated effect:Q", title="Effect", format="+.1f"),
                                alt.Tooltip("model_coefficient:Q", title="Model coefficient", format="+.3f"),
                            ],
                        )
                    )
                    effect_rule = alt.Chart(pd.DataFrame({"zero": [0]})).mark_rule(
                        color="#203047"
                    ).encode(x="zero:Q")
                    positive_labels = (
                        alt.Chart(role_effects[role_effects["Estimated effect"] >= 0])
                        .mark_text(align="left", dx=4)
                        .encode(
                            y=alt.Y("Group:O", sort=ordered_groups),
                            x=alt.X("Estimated effect:Q"),
                            text=alt.Text("Estimated effect:Q", format="+.0f"),
                        )
                    )
                    negative_labels = (
                        alt.Chart(role_effects[role_effects["Estimated effect"] < 0])
                        .mark_text(align="right", dx=-4)
                        .encode(
                            y=alt.Y("Group:O", sort=ordered_groups),
                            x=alt.X("Estimated effect:Q"),
                            text=alt.Text("Estimated effect:Q", format="+.0f"),
                        )
                    )
                    with chart_column:
                        st.altair_chart(
                            (effect_bars + effect_rule + positive_labels + negative_labels)
                            .properties(title=str(model_year), height=max(350, 28 * len(role_effects))),
                            width='stretch',
                        )

                model_variable_explanations = {
                    "Age": (
                        "Age shows one of the clearest changes across years. Relative to the reference "
                        "age group, the estimated effects for developers aged 25–34 and 35–44 increase "
                        "from about +27% and +25% in 2023 to +47% and +56% in 2026. The 65-and-over "
                        "group remains lower than the reference, although its gap narrows from about "
                        "−30% to −17%, so year appears relevant to the age-related pattern."
                    ),
                    "DevType": (
                        "Developer type is comparatively stable across the modeled years: the role effects "
                        "do not materially change from 2023 through 2026. Senior executives and engineering "
                        "managers have the largest positive associations, while students are below the "
                        "reference role. Because the model includes no meaningful year interaction for these "
                        "role effects, year does not appear relevant to the role pattern here."
                    ),
                    "EdLevel": (
                        "Education effects change noticeably across the years. The professional-degree "
                        "group remains among the highest, but its estimated effect declines from about +52% "
                        "in 2023 to +36% in 2026. Several other groups also move toward or below the "
                        "reference, including the Other category, which falls from a positive association "
                        "to about −16% by 2026. This suggests year is relevant to the education pattern. "
                        "This also suggests that with each year, since the variation between each model "
                        "assocation absolute value decreases, the actaul degree you hold is becoming less important. "
                        "Although these are modeled associations rather than actual causal effects."
                    ),
                    "OrgSize": (
                        "Organization size also shows a changing year pattern. The largest organizations "
                        "increase from roughly +11% relative to the reference in 2023 to +17% in 2026, "
                        "while freelancers move from about −23% to −39%. Smaller organizations remain "
                        "below the reference overall, so year appears relevant to the size-related pattern, "
                        "but the chart does not establish that organization size itself causes the difference."
                    ),
                }
                st.write(model_variable_explanations.get(selected_model_variable, ""))

                numeric_terms = model_terms[
                    model_terms["term"].isin(["WorkExp", "Year", "Year:WorkExp"])
                ].copy()
                if not numeric_terms.empty:
                    numeric_terms["Approx. percent effect"] = (
                        np.expm1(numeric_terms["coefficient"]) * 100
                    )
                    st.subheader("Non-categorical model variables")
                    st.caption(
                        "Work experience and survey year are modeled as numeric variables. "
                        "Work experience is centered around its sample mean, and survey year "
                        "is centered at 2023. These are model associations, not causal estimates."
                    )
                    numeric_terms_by_term = numeric_terms.set_index("term")
                    numeric_sections = [
                        ("Year", "Year"),
                        ("WorkExp", "Work experience"),
                        ("Year:WorkExp", "Interaction effect (Year X WorkExp)"),
                    ]
                    section_columns = st.columns(3)
                    for section_column, (term, title) in zip(
                        section_columns, numeric_sections
                    ):
                        with section_column:
                            st.markdown(f"#### {title}")
                            if term not in numeric_terms_by_term.index:
                                st.write("This term is not available in the model results.")
                                continue
                            term_row = numeric_terms_by_term.loc[term]
                            percent_effect = float(term_row["Approx. percent effect"])
                            st.markdown(
                                f"**Percent:** {percent_effect:+.1f}%"
                            )
                            if term == "Year":
                                explanation = (
                                    f"The Year estimate is {percent_effect:+.1f}%. Holding the other model terms "
                                    f"constant, one additional survey year is associated with approximately "
                                    f"{abs(percent_effect):.1f}% {'higher' if percent_effect >= 0 else 'lower'} modeled compensation "
                                    "at average centered work experience. This is not that surprising given that there has been a slight downtrend in median compensation by year. This downtrend beginning at 2023 which is what the model begins in"
                                )
                            elif term == "WorkExp":
                                explanation = (
                                    f"The WorkExp estimate is {percent_effect:+.1f}%."
                                    f"One additional year of work experience is associated with approximately "
                                    f"{abs(percent_effect):.1f}% {'higher' if percent_effect >= 0 else 'lower'} modeled compensation."
                                )
                            else:
                                if abs(percent_effect) < 0.05:
                                    explanation = (
                                        "The interaction effect is approximately 0.0%, indicating no meaningful "
                                        "evidence that the work-experience association changes across survey years. "
                                        "In other words, though there is a slight downtrend for year, it is clearly not due to WorkExp. "
                                        "Just correlation does not equal causation, but causation should expect some sort of correlation."
                                    )
                                else:
                                    direction = "strengthens" if percent_effect > 0 else "weakens"
                                    explanation = (
                                        f"The {percent_effect:+.1f}% interaction indicates that the modeled "
                                        f"association between work experience and compensation {direction} as the survey year increases. "
                                    )
                            st.markdown(
                                f'<p class="numeric-explanation">{escape(explanation)}</p>',
                                unsafe_allow_html=True,
                            )


with language_tab:
    tab_index("Programming Language Adoption", [
        ("Overview", "lang-overview"),
        ("Custom by year", "lang-adoption"),
        ("Model effects", "lang-model"),
        ("By comparison group", "lang-comparison"),
    ])
    tab_anchor("lang-overview")
    st.subheader("Programming Language Adoption")
    st.write("See which programming languages developers reported working with.")

    if data.empty:
        st.info("Load a CSV from the sidebar to view language adoption.")
    elif "LanguageHaveWorkedWith" not in data.columns:
        st.warning("This dataset does not include the LanguageHaveWorkedWith field.")
    else:
        language_data = data[[column for column in ["Year", "LanguageHaveWorkedWith"] if column in data.columns]].copy()
        language_data["LanguageHaveWorkedWith"] = language_data["LanguageHaveWorkedWith"].fillna("")
        language_data["Language"] = language_data["LanguageHaveWorkedWith"].str.split(";")
        language_data = language_data.explode("Language")
        language_data["Language"] = language_data["Language"].str.strip()
        language_data = language_data[language_data["Language"].ne("")]
        language_data = language_data[
            ~language_data["Language"].isin(EXCLUDED_LANGUAGE_CATEGORIES)
        ]

        if not simple_language_result.empty:
            st.subheader("Which languages were developers using by year?")
            language_show_raw_counts = st.toggle(
                "Show raw language counts",
                value=False,
                key="language_show_raw_counts",
                help="By default, each chart shows the percentage of that year's respondents who selected the language.",
            )
            language_counts = load_simple_chart_data(
                simple_language_result,
                "LanguageHaveWorkedWith",
                limit=1000,
                include_na=False,
            )
            language_counts = language_counts[
                ~language_counts["LanguageHaveWorkedWith"].isin(EXCLUDED_LANGUAGE_CATEGORIES)
            ].copy()
            language_counts = (
                language_counts
                .sort_values(["Year", "Respondents"], ascending=[True, False])
                .groupby("Year", group_keys=False)
                .head(10)
            )
            language_measure = "Respondents" if language_show_raw_counts else "Percent"
            language_measure_title = "Respondents" if language_show_raw_counts else "Share of responses (%)"
            language_years = sorted(language_counts["Year"].unique().tolist())
            language_color_order = sorted(language_counts["LanguageHaveWorkedWith"].dropna().unique().tolist())

            for row_start in range(0, len(language_years), 4):
                year_row = language_years[row_start:row_start + 4]
                row_language_counts = language_counts[language_counts["Year"].isin(year_row)]
                language_y_max = float(row_language_counts[language_measure].max()) * 1.1 if not row_language_counts.empty else 1
                chart_columns = st.columns(4, gap=None)
                for chart_index, (chart_column, year) in enumerate(zip(chart_columns, year_row)):
                    year_languages = language_counts[language_counts["Year"] == year]
                    language_chart = (
                        alt.Chart(year_languages)
                        .mark_bar()
                        .encode(
                            x=alt.X(
                                "LanguageHaveWorkedWith:N",
                                sort="-y",
                                title=None,
                                axis=alt.Axis(
                                    labelAngle=-60,
                                    labelLimit=400,
                                    labelOverlap=False,
                                    labelFontSize=12,
                                ),
                            ),
                            y=alt.Y(
                                f"{language_measure}:Q",
                                title=language_measure_title if chart_index == 0 else None,
                                scale=alt.Scale(domain=[0, language_y_max]),
                                axis=alt.Axis(
                                    labels=chart_index == 0,
                                    ticks=chart_index == 0,
                                    domain=chart_index == 0,
                                ),
                            ),
                            color=alt.Color(
                                "LanguageHaveWorkedWith:N",
                                scale=alt.Scale(domain=language_color_order, range=CHART_PALETTE),
                                legend=None,
                            ),
                            tooltip=[
                                "Year:O",
                                alt.Tooltip("LanguageHaveWorkedWith:N", title="Language"),
                                alt.Tooltip(
                                    f"{language_measure}:Q",
                                    title=language_measure_title,
                                    format=".1f" if not language_show_raw_counts else ",",
                                ),
                            ],
                        )
                        .properties(
                            title=alt.TitleParams(text=str(year), fontSize=16, anchor="middle", offset=12),
                            width="container",
                            height=600,
                            padding={"left": 8, "right": 8, "top": 8},
                        )
                    )
                    with chart_column:
                        st.altair_chart(language_chart, width='stretch')
        else:
            st.warning("Simple/simple_LanguageHaveWorkedWith.csv was not found, so the yearly language chart cannot be displayed.")

        if not simple_language_result.empty:
            simple_language_compare = simple_language_result.copy()
            simple_language_compare["Year"] = pd.to_numeric(
                simple_language_compare["Year"], errors="coerce"
            )
            simple_language_compare["LanguageHaveWorkedWith"] = (
                simple_language_compare["LanguageHaveWorkedWith"]
                .fillna(MISSING_LABEL)
                .astype(str)
                .str.strip()
            )
            simple_language_compare = simple_language_compare[
                ~simple_language_compare["LanguageHaveWorkedWith"].isin(
                    EXCLUDED_LANGUAGE_CATEGORIES | {MISSING_LABEL}
                )
            ]
            top_languages = (
                simple_language_compare.groupby("LanguageHaveWorkedWith")["Count"]
                .sum()
                .nlargest(20)
                .rename("Developers")
            )
            default_compare_languages = [
                language
                for language in ["JavaScript", "HTML/CSS", "Python", "Java", "C++", "C"]
                if language in top_languages.index
            ]
            tab_anchor("lang-adoption")
            selected_languages = st.multiselect(
                "Compare languages over time",
                top_languages.index.tolist(),
                default=default_compare_languages,
            )
            if selected_languages:
                compare_raw_counts = st.toggle(
                    "Use raw counts for comparison",
                    value=False,
                    key="compare_languages_raw_counts",
                    help="By default, the comparison shows each language as a percentage of that year's respondents.",
                )
                if compare_raw_counts:
                    compare_value = "Count"
                    compare_title = "Respondents"
                else:
                    compare_value = "Percentage_No_NA"
                    compare_title = "Share of responses (%)"
                language_by_year = (
                    simple_language_compare[
                        simple_language_compare["LanguageHaveWorkedWith"].isin(selected_languages)
                    ]
                    .pivot_table(
                        index="Year",
                        columns="LanguageHaveWorkedWith",
                        values=compare_value,
                        aggfunc="sum",
                        fill_value=0,
                    )
                    .sort_index()
                )
                st.altair_chart(
                    dashed_point_chart(language_by_year, "Survey year", compare_title).properties(height=600),
                    width='stretch',
                )
                selected_language_data = simple_language_compare[
                    simple_language_compare["LanguageHaveWorkedWith"].isin(selected_languages)
                ]
                language_trends = selected_language_data.pivot_table(
                    index="LanguageHaveWorkedWith",
                    columns="Year",
                    values="Percentage_No_NA",
                    aggfunc="sum",
                )
                trend_start = int(selected_language_data["Year"].min())
                trend_end = int(selected_language_data["Year"].max())
                trend_changes = (
                    language_trends[trend_end] - language_trends[trend_start]
                ).sort_values()
                largest_decline_language = trend_changes.index[0]
                largest_increase_language = trend_changes.index[-1]
                st.write(
                    f"Among the selected languages, {largest_increase_language} had the largest "
                    f"increase from {trend_start} to {trend_end} (+{trend_changes.iloc[-1]:.1f} percentage points), "
                    f"while {largest_decline_language} had the largest decline ({trend_changes.iloc[0]:.1f} points). "
                    "However, it is important to note that this is among the respondents within the stack overflow survey. "
                    "It is not 100% represtantive of the total developer language distrubution worldwide."
                )
        else:
            st.warning("Simple/simple_LanguageHaveWorkedWith.csv was not found, so the language comparison cannot be displayed.")

        if not language_result.empty:
            st.divider()
            modeled_languages = language_result.copy()
            modeled_languages["Language"] = modeled_languages["Language"].replace({
                "Cplusplus": "C++",
                "CSharp": "C#",
                "HTMLandCSS": "HTML/CSS",
            })
            modeled_languages["AI group"] = modeled_languages["AISelect"].map(
                {0: "Does not use AI", 1: "Uses AI"}
            )
            tab_anchor("lang-model")
            st.subheader("Model-estimated language probability by AI group")
            language_options = sorted(modeled_languages["Language"].dropna().unique().tolist())
            selected_model_languages = st.multiselect(
                "Select language(s) to display",
                language_options,
                default=language_options,
            )
            selected_modeled_languages = modeled_languages[
                modeled_languages["Language"].isin(selected_model_languages)
            ]
            if selected_modeled_languages.empty:
                st.info("Select at least one language to display the model estimates.")
            else:
                selected_language_order = [
                    language for language in language_options
                    if language in selected_model_languages
                ]
                ai_group_order = ["Does not use AI", "Uses AI"]
                modeled_bar_size = 100
                modeled_bars = (
                    alt.Chart(selected_modeled_languages)
                    .mark_bar(size=modeled_bar_size)
                    .encode(
                        x=alt.X("Language:N", sort=selected_language_order, title="Language"),
                        xOffset=alt.XOffset("AI group:N", sort=ai_group_order, title=None),
                        y=alt.Y("probability_pct:Q", title="Estimated probability (%)"),
                        color=alt.Color("AI group:N", title="AI group"),
                        tooltip=[
                            alt.Tooltip("Language:N"),
                            alt.Tooltip("AI group:N", title="AI group"),
                            alt.Tooltip("probability_pct:Q", title="Probability (%)", format=".2f"),
                            alt.Tooltip("ci_low_pct:Q", title="CI low (%)", format=".2f"),
                            alt.Tooltip("ci_high_pct:Q", title="CI high (%)", format=".2f"),
                        ],
                    )
                    .properties(height=650)
                )
                ci_x = alt.X("Language:N", sort=selected_language_order)
                ci_offset = alt.XOffset("AI group:N", sort=ai_group_order)
                ci_rule = (
                    alt.Chart(selected_modeled_languages)
                    .mark_rule(color="#222222", size=2)
                    .encode(
                        x=ci_x,
                        xOffset=ci_offset,
                        y=alt.Y("ci_low_pct:Q"),
                        y2=alt.Y2("ci_high_pct:Q"),
                    )
                )
                ci_caps = alt.layer(
                    alt.Chart(selected_modeled_languages)
                    .mark_tick(color="#222222", orient="horizontal", size=modeled_bar_size, thickness=1)
                    .encode(x=ci_x, xOffset=ci_offset, y=alt.Y("ci_low_pct:Q")),
                    alt.Chart(selected_modeled_languages)
                    .mark_tick(color="#222222", orient="horizontal", size=modeled_bar_size, thickness=1)
                    .encode(x=ci_x, xOffset=ci_offset, y=alt.Y("ci_high_pct:Q")),
                )
                st.altair_chart(modeled_bars + ci_rule + ci_caps, width='stretch')
                st.write(
                    "The languages cannot be placed into a perfectly consistent lower-level-to-higher-level "
                    "ranking because many languages serve multiple purposes and have overlapping levels of "
                    "abstraction. Even so, the chart shows a clear overall trend which is developers working with "
                    "lower-level languages appear less likely to use AI, while developers working with "
                    "higher-level languages appear more likely to use AI. It is also important to note that the biggest differences "
                    "is within Python, JavaScript, HTML/CSS which would be categorized all as high-level languages."
                )

        if language_use_by_x_results:
            st.divider()
            tab_anchor("lang-comparison")
            st.subheader("Programming Language Co-occurrence by Comparison Group")
            st.caption(
                "Each cell shows the percentage of respondents using that language who belong to the selected comparison group. "
                "Because respondents can select multiple languages, percentages across languages are not expected to sum to 100%.")
            st.write("Read each cell by matching a comparison group with a language. The value is the percentage of that language's users who belong to that group. Use Overall as the baseline: if a group represents 10% of all respondents and also represents 10% of a language's users, that language's users are proportionally distributed across the group. If the same 10% group represents 40% of that language's users, the group is overrepresented by roughly four times its overall share, suggesting a meaningful association with that language. This does not establish causation or mean that 40% of the group uses that language."
)
            language_use_comparisons = [
                comparison for comparison in LANGUAGE_USE_COMPARISON_LABELS
                if comparison in language_use_by_x_results
            ]
            comparison_key = st.selectbox(
                "Compare language use by",
                language_use_comparisons,
                index=(
                    language_use_comparisons.index("LanguageHaveWorkedWith")
                    if "LanguageHaveWorkedWith" in language_use_comparisons
                    else 0
                ),
                format_func=lambda value: LANGUAGE_USE_COMPARISON_LABELS.get(value, clean_label(value)),
                key="language_use_heatmap_comparison_v2",
            )
            heatmap_source = language_use_by_x_results[comparison_key].copy()
            if "Year" in heatmap_source.columns:
                heatmap_years = sorted(
                    heatmap_source["Year"].dropna().astype(int).unique().tolist()
                )
                selected_heatmap_years = st.multiselect(
                    "Survey years to display",
                    heatmap_years,
                    default=heatmap_years,
                    key=f"language_use_heatmap_years_{comparison_key}",
                )
                heatmap_source = heatmap_source[
                    heatmap_source["Year"].isin(selected_heatmap_years)
                ].copy()
            heatmap_languages = heatmap_source["Language"].drop_duplicates().tolist()
            if "Overall" in heatmap_languages:
                heatmap_languages = [
                    language for language in heatmap_languages if language != "Overall"
                ] + ["Overall"]
            show_overall = True
            if "Overall" in heatmap_languages:
                show_overall = st.toggle(
                    "Show overall",
                    value=True,
                    help="Overall represents the comparison group's share of all respondents, regardless of language.",
                    key=f"language_use_heatmap_overall_{comparison_key}",
                )
            language_options = [
                language for language in heatmap_languages
                if language != "Overall" or show_overall
            ]
            default_heatmap_languages = [
                language for language in [
                    "C",
                    "C#",
                    "C++",
                    "Python",
                    "Java",
                    "R",
                    "Go",
                    "JavaScript",
                    "HTML/CSS",
                ]
                if language in language_options
            ]
            if show_overall and "Overall" in language_options:
                default_heatmap_languages.append("Overall")
            selected_heatmap_languages = st.multiselect(
                "Languages to display",
                language_options,
                default=default_heatmap_languages, # or language_options
                key=f"language_use_heatmap_languages_{comparison_key}_{show_overall}",
            )
            heatmap_groups = heatmap_source["Group"].drop_duplicates().tolist()
            if comparison_key == "LanguageHaveWorkedWith":
                default_heatmap_groups = [
                    group for group in default_heatmap_languages
                    if group != "Overall" and group in heatmap_groups
                ]
            else:
                default_heatmap_groups = heatmap_groups
            selected_heatmap_groups = st.multiselect(
                f"{comparison_key} comparison groups to display",
                heatmap_groups,
                default=default_heatmap_groups,
                key=f"language_use_heatmap_groups_{comparison_key}_v2",
            )
            if not selected_heatmap_languages or not selected_heatmap_groups:
                st.info("Select at least one language and one comparison group to display the heatmap.")
            else:
                heatmap_data = heatmap_source[
                    heatmap_source["Language"].isin(selected_heatmap_languages)
                    & heatmap_source["Group"].isin(selected_heatmap_groups)
                ].copy()
                language_order = [
                    language for language in heatmap_languages
                    if language in selected_heatmap_languages
                ]
                group_order = [
                    group for group in heatmap_groups
                    if group in selected_heatmap_groups
                ]
                heatmap_data["Language"] = pd.Categorical(
                    heatmap_data["Language"], categories=language_order, ordered=True
                )
                heatmap_data["Group"] = pd.Categorical(
                    heatmap_data["Group"], categories=group_order, ordered=True
                )
                heatmap_data = heatmap_data.sort_values(["Group", "Language"])
                _, legend_column = st.columns([7, 3])
                with legend_column:
                    st.markdown(
                        """
                        <div style="font-size:0.85rem;color:#425466;text-align:center;">
                            <div style="margin-bottom:0.25rem;">Share (%)</div>
                            <div style="height:1.15rem;border-radius:0.25rem;background:linear-gradient(90deg,#deebf7,#9ecae1,#3182bd,#08519c);"></div>
                            <div style="display:flex;justify-content:space-between;font-size:0.7rem;">
                                <span>0</span><span>50</span><span>100</span>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                years_to_render = (
                    selected_heatmap_years
                    if "Year" in heatmap_data.columns
                    else [None]
                )
                chart_columns = st.columns(4)
                for year_index, year in enumerate(years_to_render):
                    year_heatmap_data = heatmap_data if year is None else heatmap_data[
                        heatmap_data["Year"].eq(year)
                    ]
                    heatmap_rects = alt.Chart(year_heatmap_data).mark_rect().encode(
                        x=alt.X(
                            "Language:N",
                            sort=language_order,
                            title="Language",
                            axis=alt.Axis(
                                labelAngle=-45,
                                labelLimit=500,
                                labelOverlap=False,
                                labelSeparation=4,
                                labelFontSize=12,
                            ),
                        ),
                        y=alt.Y(
                            "Group:N",
                            sort=group_order,
                            title=None,
                        ),
                        color=alt.Color(
                            "Percentage:Q",
                            title="Share (%)",
                            scale=alt.Scale(scheme="blues", domain=[0, 100]),
                            legend=None,
                        ),
                        tooltip=[
                            alt.Tooltip("Group:N", title="Group"),
                            alt.Tooltip("Language:N", title="Language"),
                            alt.Tooltip("Percentage:Q", title="Share (%)", format=".1f"),
                        ],
                    )
                    heatmap_text = alt.Chart(year_heatmap_data).mark_text(fontSize=11).encode(
                        x=alt.X("Language:N", sort=language_order),
                        y=alt.Y("Group:N", sort=group_order),
                        text=alt.Text("Percentage:Q", format=".1f"),
                        color=alt.condition(
                            alt.datum.Percentage >= 50,
                            alt.value("white"),
                            alt.value("#203047"),
                        ),
                    )
                    heatmap_chart = (heatmap_rects + heatmap_text).properties(
                        title=str(year) if year is not None else None,
                        height=max(420, 34 * len(group_order)),
                    )
                    with chart_columns[year_index % 4]:
                        st.altair_chart(heatmap_chart, width="stretch")
                if comparison_key == "Age":
                    st.markdown(
                    "Across multiple years C is overreprestented among 18-24 year olds by around 2x and significantly or slightly under represented in 25-34. If this was career based, this difference should be somewhat similar. I believe this disrepancy is because 18-24 year olds are more likely to use C in college but it is not actually common enough in the industry to be used as much as those in college.")
                if comparison_key == "LanguageHaveWorkedWith":
                    st.markdown(
                    "Language overlap is directional rather than evenly distributed. "
                    "Python appears to function as a cross-language hub: among Python users, "
                    "overlap with C increased from about 61% in 2019 to 76% in 2026, while "
                    "overlap with C++ rose from about 58% to 74%. Overlap with JavaScript "
                    "and TypeScript also increased, this suggests that Python users increasingly "
                    "report working across several major language ecosystems.   \nMore interestingly is the assymetry of Python and R users. "
                    "Across the years the assymetry has typically grown. For most years, over 80% of R users also reported using Python, "
                    "while only about 5.4-10.6% of Python users reported using R. This suggests that R users are often part of a broader "
                    "Python using population, realistically for data science purposes. However, R users appears to majorally need to use "
                    "Python whereas Python users does not have to use R for their purposes. Though, it is important to note that these are "
                    "associations within the survey sample, not evidence that using one language causes developers to adopt another.")
                AIRelatedQuestions = ""
                if comparison_key  in (["AISelect", "AIAcc", "AIComplex", "AISent"]):
                    AIRelatedQuestions += "2019-2022 did not have any questions regarding anything about AI. "
                    if comparison_key == "AIAcc":
                         AIRelatedQuestions += "AI accuracy was not asked about in 2026. "
                    if comparison_key == "AIComplex":
                        AIRelatedQuestions += "AI complexity was not asked about in 2023. "
                    st.markdown(AIRelatedQuestions)


with ai_tab:
    tab_index("AI", [
        ("Overview", "ai-overview"),
        ("Adoption & Attitudes", "ai-adoption"),
        ("Attitudes by Variable", "ai-attitudes"),
        ("Model effects", "ai-adoption-model"),
    ])
    tab_anchor("ai-overview")
    st.subheader("AI")
    st.write("Explore AI adoption and developer sentiment in the survey responses.")

    if data.empty:
        st.info("Load a CSV from the sidebar to view AI findings.")
    elif "AISelect" not in data.columns:
        st.warning("This dataset does not include the AISelect field.")
    else:
        descriptive_ai_data = data.copy()
        if "Year" in descriptive_ai_data.columns:
            descriptive_ai_data = descriptive_ai_data[descriptive_ai_data["Year"] >= 2023].copy()
        descriptive_ai_data["AI category"] = descriptive_ai_data["AISelect"].map(
            categorize_ai_response_all_years
        )
        descriptive_ai_data = descriptive_ai_data.dropna(subset=["AI category"]).copy()
        descriptive_ai_data["AI adopted"] = descriptive_ai_data["AI category"].eq("Uses AI")

        ai_data = data.copy()
        ai_data["AI category"] = ai_data["AISelect"].map(categorize_ai_response)
        model_years = [2023, 2024, 2025]
        if "Year" in ai_data.columns:
            ai_data = ai_data[ai_data["Year"].isin(model_years)].copy()
        ai_data = ai_data.dropna(subset=["AI category"]).copy()
        ai_data["AI adopted"] = ai_data["AI category"].eq("Uses AI")

        st.metric("Descriptive responses", f"{len(descriptive_ai_data):,}")

        if "Year" in descriptive_ai_data.columns:
            adoption_by_year = proportion_summary(descriptive_ai_data, "Year", "AI adopted")
            tab_anchor("ai-adoption")
            st.subheader("AI adoption may have reached its realistic limit")
            adoption_chart = dashed_point_chart(
                adoption_by_year.set_index("Year")[["Percent"]],
                "Survey year",
                "AI adoption (%)",
            ).encode(
                y=alt.Y("Value:Q", title="AI adoption (%)", scale=alt.Scale(domain=[0, 100])),
            )
            st.altair_chart(
                adoption_chart,
                width='stretch',
            )
            st.write(
                "The adoption rate of AI is slowing down, but this does not "
                "suggest that AI is less intriguing than in previous years; it likely simply "
                "means that fewer developers remain who have not yet adopted AI tools."
            )

        st.divider()
        attitude_views = [
            {
                "frame": (
                    descriptive_ai_data.assign(
                        AISent=lambda frame: frame["AISent"].astype(str).replace(SENTIMENT_MAP)
                    )
                    if "AISent" in descriptive_ai_data.columns
                    else descriptive_ai_data
                ),
                "value_column": "AISent",
                "category_order": SENTIMENT_ORDER,
                "title": "AI sentiment distribution by year",
                "toggle_key": "sentiment_show_raw_counts",
                "footer": (
                    "Between 2023 and 2025, inclusive, favorability towards AI generally declined. "
                    "In 2026, favorability increased noticeably. It is also the only year in which it rose compared with the previous year. "
                    "Sadly, it is difficult to find what about AI could have potentially caused this sudden surge difference since there are "
                    "only three comparable AI related explanatory questions that span across multiple years. "
                    "Even more so, the AI accuracy question does not have a 2026 comparable equivalent, and AIComplex does not have a 2023 comparable equivalent."
                ),
            },
            {
                "frame": descriptive_ai_data,
                "value_column": "AIAcc",
                "category_order": ATTITUDE_RESULT_FILES["AI accuracy"]["Age"][1],
                "title": "AI accuracy distribution by year",
                "toggle_key": "accuracy_show_raw_counts",
                "not_asked_year": 2026,
                "footer": (
                    "AI accuracy can be compared across 2023–2025, but the question was not asked in 2026. "
                    "Trust was relatively stable in 2023 and 2024 at roughly 42–43%, while distrust increased "
                    "from about 27% to 30%. In 2025, the pattern shifted more noticeably: trust fell to about "
                    "33% while distrust rose to roughly 46%. More interestingly, in 2025 respondents became considerably more skeptical of "
                    "AI accuracy in 2025. There was more than double of an increase of \"Highly distrust\" from 2024 (7.9%) to 2025 (19.6%). This finding is also corrobated by the jump in \"Very unfavorable\" "
                    "in the year 2025 for AI Sentiment"
                ),
            },
            {
                "frame": descriptive_ai_data,
                "value_column": "AIComplex",
                "category_order": ATTITUDE_RESULT_FILES["AI complexity"]["Age"][1],
                "title": "AI complexity distribution by year",
                "toggle_key": "complexity_show_raw_counts",
                "not_asked_year": 2023,
                "footer": (
                    "AI complexity can be compared across 2024–2026, but the question was not asked in 2023. "
                    "Positive assessments fell from about 36% in 2024 to 30% in 2025, while negative assessments "
                    "also fell from roughly 64% to 54% as more respondents moved toward neutral or uncertain views. "
                    "In 2026, positive assessments rose sharply to about 55% and negative assessments declined to "
                    "around 38%, suggesting a substantial rebound in confidence about AI handling complex tasks. "
                    "These are reported perceptions, not a direct benchmark of AI capability."
                ),
            },
        ]
        st.markdown('<span class="attitude-layout-marker"></span>', unsafe_allow_html=True)
        for attitude_view, attitude_column in zip(attitude_views, st.columns(3, gap="large")):
            with attitude_column:
                yearly_attitude_distribution_chart(**attitude_view)

        available_attitudes = [
            label for label, comparisons in attitude_results.items()
            if any(not result.empty for result in comparisons.values())
        ]
        if available_attitudes:
            st.divider()
            tab_anchor("ai-attitudes")
            st.subheader("AI attitudes by comparison group")
            attitude_measure = st.selectbox("Attitude measure", available_attitudes)
            available_comparisons = [
                comparison for comparison, result in attitude_results[attitude_measure].items()
                if not result.empty
            ]
            available_comparisons.extend(
                comparison_measure
                for comparison_measure, (column, _) in ATTITUDE_COLUMN_INFO.items()
                if comparison_measure != attitude_measure
                and column in descriptive_ai_data.columns
            )
            comparison_variable = st.selectbox("Compare by", available_comparisons)
            cross_attitude_comparison = comparison_variable in ATTITUDE_COLUMN_INFO
            if cross_attitude_comparison:
                attitude_frame = build_cross_attitude_frame(
                    descriptive_ai_data,
                    attitude_measure,
                    comparison_variable,
                )
                attitude_order = ATTITUDE_COLUMN_INFO[attitude_measure][1]
            else:
                attitude_frame = attitude_results[attitude_measure][comparison_variable].copy()
                _, attitude_order = ATTITUDE_RESULT_FILES[attitude_measure][comparison_variable]
            attitude_frame["Year"] = pd.to_numeric(attitude_frame["Year"], errors="coerce")
            group_options = attitude_frame["Group"].dropna().unique().tolist()
            preferred_group_order = (
                ATTITUDE_COLUMN_INFO[comparison_variable][1]
                if cross_attitude_comparison
                else (
                [
                    "Primary/elementary school",
                    "Secondary school",
                    "Some college",
                    "Associate degree",
                    "Bachelor's degree",
                    "Master's degree",
                    "Professional degree",
                    "Other",
                ]
                if comparison_variable == "Education level"
                else [
                    "Under 18 years old",
                    "18-24 years old",
                    "25-34 years old",
                    "35-44 years old",
                    "45-54 years old",
                    "55-64 years old",
                    "65 years or older",
                    "Prefer not to say",
                ]
                )
            )
            default_groups = [
                group for group in preferred_group_order if group in group_options
            ] + [
                group for group in group_options if group not in preferred_group_order
            ]
            selected_groups = st.multiselect(
                f"{comparison_variable} group(s)",
                group_options,
                default=default_groups,
            )
            available_options = [
                option for option in attitude_order if option in attitude_frame["Attitude"].unique()
            ]
            selected_options = st.multiselect(
                "Responses to display",
                available_options,
                default=available_options,
            )
            if not selected_groups:
                st.info("Select at least one comparison group to display the attitude trend.")
            elif not selected_options:
                st.info("Select at least one response to display the attitude trend.")
            else:
                st.caption("These are ordered Likert responses. Each horizontal bar sums to 100%, so you can compare the balance of favorable, neutral, and unfavorable responses rather than only comparing averages.")
                legend_items = "".join(
                    f'<span style="display:inline-flex;align-items:center;margin-left:1rem;">'
                    f'<span style="display:inline-block;width:0.75rem;height:0.75rem;'
                    f'background:{ATTITUDE_COLORS_WITH_UNSURE[index]};margin-right:0.3rem;">'
                    f'</span>{escape(option)}</span>'
                    for index, option in enumerate(selected_options)
                )
                st.markdown(
                    f'<div style="display:flex;justify-content:flex-end;flex-wrap:wrap;">'
                    f'{legend_items}</div>',
                    unsafe_allow_html=True,
                )
                for row_start in range(0, len(selected_groups), 4):
                    group_row = selected_groups[row_start:row_start + 4]
                    graph_columns = st.columns(4)
                    for row_index, (graph_column, selected_group) in enumerate(zip(graph_columns, group_row)):
                        selected_attitudes = attitude_frame[
                            (attitude_frame["Group"] == selected_group)
                            & (attitude_frame["Attitude"].isin(selected_options))
                        ].copy()
                        selected_attitudes["_order"] = selected_attitudes["Attitude"].map({value: index for index, value in enumerate(attitude_order)})
                        attitude_chart = likert_stacked_chart(
                            selected_attitudes,
                            selected_options,
                            selected_group,
                            show_legend=row_index == len(group_row) - 1,
                        )
                        with graph_column:
                            st.altair_chart(attitude_chart, width='stretch')

        if (
            not ai_adoption_result.empty
            or not ai_association_result.empty
            or not ai_sentiment_result.empty
            or not ai_sentiment_model_result.empty
        ):
            st.divider()

        model_columns = st.columns(2, gap="large")
        adoption_column, sentiment_column = model_columns
        adoption_column.__enter__()

        if not ai_adoption_result.empty:
            tab_anchor("ai-adoption-model")
            st.subheader("Model-estimated AI adoption effects")
            adoption_terms = ai_adoption_result.copy()
            adoption_terms["coefficient"] = pd.to_numeric(
                adoption_terms["coefficient"], errors="coerce"
            )
            adoption_terms["odds_ratio"] = pd.to_numeric(
                adoption_terms["odds_ratio"], errors="coerce"
            )
            adoption_terms["p_value"] = pd.to_numeric(
                adoption_terms["p_value"], errors="coerce"
            )
            adoption_terms[["variable", "Group"]] = adoption_terms["term"].str.extract(
                r"^C\(([^)]+)\)\[T\.(.*)\]$"
            )
            adoption_terms = adoption_terms.dropna(subset=["odds_ratio"])
            adoption_variables = sorted(
                adoption_terms.loc[adoption_terms["variable"].notna(), "variable"].unique().tolist()
            )
            
            if adoption_variables:
                selected_adoption_variable = st.radio(
                    "Model variable to visualize",
                    adoption_variables,
                    format_func=clean_label,
                    horizontal=True,
                    key="adoption_model_variable_to_visualize",
                )
                order_adoption_groups_by_name = st.toggle(
                    "Order groups by name",
                    value=False,
                    key="adoption_order_groups_by_name",
                )

                if selected_adoption_variable == "YearsCodePro":
                    selected_adoption_terms = adoption_terms[
                        adoption_terms["term"] == "YearsCodePro"
                    ].copy()
                    adoption_chart_data = pd.DataFrame(
                        {
                            "Group": ["Each additional year"],
                            "odds_ratio": [selected_adoption_terms.iloc[0]["odds_ratio"]],
                            "p_value": [selected_adoption_terms.iloc[0]["p_value"]],
                        }
                    )
                else:
                    selected_adoption_terms = adoption_terms[
                        adoption_terms["variable"] == selected_adoption_variable
                    ].copy()
                    modeled_adoption_groups = set(selected_adoption_terms["Group"].astype(str))
                    if selected_adoption_variable == "Year":
                        modeled_years = pd.to_numeric(
                            selected_adoption_terms["Group"], errors="coerce"
                        ).dropna()
                        reference_adoption_groups = (
                            [str(int(modeled_years.min()) - 1)]
                            if not modeled_years.empty
                            else []
                        )
                    else:
                        observed_adoption_groups = set()
                        if selected_adoption_variable in data.columns:
                            observed_adoption_groups = set(
                                data[selected_adoption_variable]
                                .dropna()
                                .astype(str)
                                .str.strip()
                                .loc[lambda values: values.ne("")]
                                .unique()
                            )
                        reference_adoption_groups = sorted(
                            observed_adoption_groups - modeled_adoption_groups
                        )
                    if reference_adoption_groups:
                        selected_adoption_terms = pd.concat(
                            [
                                selected_adoption_terms,
                                pd.DataFrame(
                                    {
                                        "Group": [reference_adoption_groups[0]],
                                        "odds_ratio": [1.0],
                                        "p_value": [np.nan],
                                    }
                                ),
                            ],
                            ignore_index=True,
                        )
                    adoption_chart_data = selected_adoption_terms[
                        ["Group", "odds_ratio", "p_value"]
                    ].copy()

                adoption_chart_data["Percent change"] = (
                    adoption_chart_data["odds_ratio"] - 1
                ) * 100
                if order_adoption_groups_by_name:
                    ordered_adoption_groups = sorted(
                        adoption_chart_data["Group"].astype(str).tolist(),
                        key=str.casefold,
                    )
                else:
                    ordered_adoption_groups = (
                        adoption_chart_data.sort_values(
                            "odds_ratio", ascending=False, kind="stable"
                        )["Group"].astype(str).tolist()
                    )
                adoption_chart_data["Group"] = pd.Categorical(
                    adoption_chart_data["Group"],
                    categories=ordered_adoption_groups,
                    ordered=True,
                )
                adoption_chart_data = adoption_chart_data.sort_values(
                    "Group", kind="stable"
                )
                adoption_bars = (
                    alt.Chart(adoption_chart_data)
                    .mark_bar()
                    .encode(
                        y=alt.Y(
                            "Group:O",
                            sort=ordered_adoption_groups,
                            title=None,
                            axis=alt.Axis(labelLimit=280),
                        ),
                        x=alt.X(
                            "odds_ratio:Q",
                            title="Odds ratio",
                            scale=alt.Scale(zero=True),
                        ),
                        color=alt.condition(
                            alt.datum["odds_ratio"] >= 1,
                            alt.value("#D4771F"),
                            alt.value("#3F7197"),
                        ),
                        tooltip=[
                            alt.Tooltip("Group:N", title="Group"),
                            alt.Tooltip("odds_ratio:Q", title="Odds ratio", format=".2f"),
                            alt.Tooltip("Percent change:Q", title="Percent change", format="+.1f"),
                            alt.Tooltip("p_value:Q", title="p-value", format=".3g"),
                        ],
                    )
                )
                adoption_reference = alt.Chart(pd.DataFrame({"reference": [1]})).mark_rule(
                    color="#203047"
                ).encode(x="reference:Q")
                adoption_labels = (
                    alt.Chart(adoption_chart_data)
                    .mark_text(align="left", dx=4)
                    .encode(
                        y=alt.Y("Group:O", sort=ordered_adoption_groups),
                        x=alt.X("odds_ratio:Q"),
                        text=alt.Text("odds_ratio:Q", format=".2f"),
                    )
                )
                st.markdown(
                    f"#### Model-estimated AI adoption effect by {clean_label(selected_adoption_variable)}"
                )
                st.caption(
                    "Odds ratios above 1 indicate higher modeled odds of AI adoption than the reference group; "
                    "values below 1 indicate lower modeled odds."
                )
                st.altair_chart(
                    (adoption_bars + adoption_reference + adoption_labels).properties(
                        height=max(500, 30 * len(adoption_chart_data))
                    ),
                    width='stretch',
                )
                observed_adoption_effects = adoption_chart_data[
                    adoption_chart_data["p_value"].notna()
                    & adoption_chart_data["odds_ratio"].ne(1)
                ].copy()
                if not observed_adoption_effects.empty:
                    highest_adoption_group = adoption_chart_data.loc[
                        adoption_chart_data["odds_ratio"].idxmax(), "Group"
                    ]
                    lowest_adoption_group = adoption_chart_data.loc[
                        adoption_chart_data["odds_ratio"].idxmin(), "Group"
                    ]
                    highest_adoption_odds = adoption_chart_data["odds_ratio"].max()
                    lowest_adoption_odds = adoption_chart_data["odds_ratio"].min()
                    significant_adoption_effects = observed_adoption_effects[
                        observed_adoption_effects["p_value"] < 0.05
                    ]
                    significant_adoption_names = [
                        clean_label(str(group))
                        for group in significant_adoption_effects["Group"].tolist()
                    ]
                    significant_adoption_summary = (
                        ", ".join(significant_adoption_names)
                        if significant_adoption_names
                        else "no statistically significant group differences"
                    )
                    if selected_adoption_variable == "Age":
                        adoption_explanation = (
                            f"The Age chart shows that {clean_label(str(highest_adoption_group))} has the "
                            f"largest modeled odds of AI adoption ({highest_adoption_odds:.2f}), while "
                            f"{clean_label(str(lowest_adoption_group))} has the smallest ({lowest_adoption_odds:.2f}). "
                            f"At the 0.05 level, the statistically significant age-group differences are "
                            f"{significant_adoption_summary}. 45-54 years old is the next highest odds ratio but it isn't stastistically significant. "
                            "In this model, the 18–24 reference group is the "
                            "most likely to adopt AI because its odds ratio is 1.00 and every modeled age-group "
                            "odds ratio is below 1.00."
                        )
                    else:
                        adoption_explanation = (
                            f"The DevType chart does not show one consistent direction across roles: "
                            f"{clean_label(str(highest_adoption_group))} has the largest modeled odds of AI adoption "
                            f"({highest_adoption_odds:.2f}), while {clean_label(str(lowest_adoption_group))} has the "
                            f"smallest ({lowest_adoption_odds:.2f}). At the 0.05 level, the statistically significant "
                            f"role differences are {significant_adoption_summary}."
                        )
                else:
                    adoption_explanation = (
                        "The selected variable has no non-reference effects available to interpret; the reference "
                        "group is represented by an odds ratio of 1.00."
                    )
                st.markdown(
                    f'<p class="model-explanation">{escape(adoption_explanation)}</p>',
                    unsafe_allow_html=True,
                )
                adoption_numeric_terms = adoption_terms[
                    adoption_terms["term"].isin(["Year", "WorkExp"])
                ].copy()
                if not adoption_numeric_terms.empty:
                    st.subheader("Non-categorical model variables")
                    st.caption(
                        "Year and work experience are modeled numerically. Each percentage below is the "
                        "change in the modeled odds of AI adoption associated with a one-unit increase."
                    )
                    adoption_numeric_by_term = adoption_numeric_terms.set_index("term")
                    for column, term, title in zip(
                        st.columns(2),
                        ["Year", "WorkExp"],
                        ["Year", "Work experience"],
                    ):
                        with column:
                            st.markdown(f"#### {title}")
                            if term not in adoption_numeric_by_term.index:
                                st.write("This term is not available in the model results.")
                                continue
                            numeric_percent = (
                                float(adoption_numeric_by_term.loc[term, "odds_ratio"]) - 1
                            ) * 100
                            st.markdown(f"**Percent:** {numeric_percent:+.1f}%")
                            numeric_explanation = (
                                f"Each additional {'survey year' if term == 'Year' else 'year of work experience'} "
                                f"is associated with approximately {abs(numeric_percent):.1f}% "
                                f"{'higher' if numeric_percent >= 0 else 'lower'} modeled odds of AI adoption, "
                                "holding the other model terms constant."
                            )
                            st.markdown(
                                f'<p class="numeric-explanation">{escape(numeric_explanation)}</p>',
                                unsafe_allow_html=True,
                            )

        adoption_column.__exit__(None, None, None)
        sentiment_column.__enter__()

        if not ai_sentiment_model_result.empty:
            tab_anchor("ai-sentiment-model")
            st.subheader("Model-estimated AI sentiment effects")
            sentiment_terms = ai_sentiment_model_result.copy()
            sentiment_terms["odds_ratio"] = pd.to_numeric(
                sentiment_terms["odds_ratio"], errors="coerce"
            )
            sentiment_terms["p_value"] = pd.to_numeric(
                sentiment_terms["p_value"], errors="coerce"
            )
            sentiment_terms[["variable", "Group"]] = sentiment_terms["term"].str.extract(
                r"^(Age|DevType)_(.*)$"
            )
            sentiment_variables = sorted(
                sentiment_terms.loc[
                    sentiment_terms["variable"].notna(), "variable"
                ].unique().tolist()
            )
            if sentiment_variables:
                selected_sentiment_variable = st.radio(
                    "Model variable to visualize",
                    sentiment_variables,
                    format_func=clean_label,
                    horizontal=True,
                    key="sentiment_model_variable_to_visualize",
                )
                order_sentiment_groups_by_name = st.toggle(
                    "Order groups by name",
                    value=False,
                    key="sentiment_order_groups_by_name",
                )
                if selected_sentiment_variable in {"Year", "WorkExp"}:
                    selected_sentiment_terms = sentiment_terms[
                        sentiment_terms["term"] == selected_sentiment_variable
                    ]
                    sentiment_chart_data = pd.DataFrame(
                        {
                            "Group": [
                                "Each additional year"
                                if selected_sentiment_variable == "Year"
                                else "Each additional year of work experience"
                            ],
                            "odds_ratio": [selected_sentiment_terms.iloc[0]["odds_ratio"]],
                            "p_value": [selected_sentiment_terms.iloc[0]["p_value"]],
                        }
                    )
                else:
                    selected_sentiment_terms = sentiment_terms[
                        sentiment_terms["variable"] == selected_sentiment_variable
                    ].copy()
                    modeled_groups = set(selected_sentiment_terms["Group"].astype(str))
                    observed_groups = set()
                    if selected_sentiment_variable in data.columns:
                        observed_groups = set(
                            data[selected_sentiment_variable]
                            .dropna()
                            .astype(str)
                            .str.strip()
                            .loc[lambda values: values.ne("")]
                            .unique()
                        )
                    reference_groups = sorted(observed_groups - modeled_groups)
                    if reference_groups:
                        selected_sentiment_terms = pd.concat(
                            [
                                selected_sentiment_terms,
                                pd.DataFrame(
                                    {
                                        "Group": [reference_groups[0]],
                                        "odds_ratio": [1.0],
                                        "p_value": [np.nan],
                                    }
                                ),
                            ],
                            ignore_index=True,
                        )
                    sentiment_chart_data = selected_sentiment_terms[
                        ["Group", "odds_ratio", "p_value"]
                    ].copy()

                if order_sentiment_groups_by_name:
                    sentiment_order = sorted(
                        sentiment_chart_data["Group"].astype(str).tolist(),
                        key=str.casefold,
                    )
                else:
                    sentiment_order = (
                        sentiment_chart_data.sort_values(
                            "odds_ratio", ascending=False, kind="stable"
                        )["Group"].astype(str).tolist()
                    )
                sentiment_chart_data["Group"] = pd.Categorical(
                    sentiment_chart_data["Group"],
                    categories=sentiment_order,
                    ordered=True,
                )
                sentiment_chart_data = sentiment_chart_data.sort_values(
                    "Group", kind="stable"
                )
                sentiment_bars = (
                    alt.Chart(sentiment_chart_data)
                    .mark_bar()
                    .encode(
                        y=alt.Y("Group:O", sort=sentiment_order, title=None),
                        x=alt.X(
                            "odds_ratio:Q",
                            title="Odds ratio",
                            scale=alt.Scale(zero=True),
                        ),
                        color=alt.condition(
                            alt.datum["odds_ratio"] >= 1,
                            alt.value("#D4771F"),
                            alt.value("#3F7197"),
                        ),
                        tooltip=[
                            alt.Tooltip("Group:N", title="Group"),
                            alt.Tooltip("odds_ratio:Q", title="Odds ratio", format=".2f"),
                            alt.Tooltip("p_value:Q", title="p-value", format=".3g"),
                        ],
                    )
                )
                sentiment_reference = alt.Chart(pd.DataFrame({"reference": [1]})).mark_rule(
                    color="#203047"
                ).encode(x="reference:Q")
                sentiment_labels = (
                    alt.Chart(sentiment_chart_data)
                    .mark_text(align="left", dx=4)
                    .encode(
                        y=alt.Y("Group:O", sort=sentiment_order),
                        x=alt.X("odds_ratio:Q"),
                        text=alt.Text("odds_ratio:Q", format=".2f"),
                    )
                )
                st.markdown(
                    f"#### Model-estimated AI sentiment effect by {clean_label(selected_sentiment_variable)}"
                )
                st.caption(
                    "Odds ratios above 1 indicate higher modeled odds of selecting a more favorable AI sentiment category; "
                    "values below 1 indicate lower modeled odds."
                )
                st.altair_chart(
                    (sentiment_bars + sentiment_reference + sentiment_labels).properties(
                        height=max(500, 30 * len(sentiment_chart_data))
                    ),
                    width='stretch',
                )
                observed_sentiment_effects = sentiment_chart_data[
                    sentiment_chart_data["p_value"].notna()
                    & sentiment_chart_data["odds_ratio"].ne(1)
                ].copy()
                if not observed_sentiment_effects.empty:
                    highest_sentiment_group = observed_sentiment_effects.loc[
                        observed_sentiment_effects["odds_ratio"].idxmax(), "Group"
                    ]
                    lowest_sentiment_group = observed_sentiment_effects.loc[
                        observed_sentiment_effects["odds_ratio"].idxmin(), "Group"
                    ]
                    highest_sentiment_odds = observed_sentiment_effects["odds_ratio"].max()
                    lowest_sentiment_odds = observed_sentiment_effects["odds_ratio"].min()
                    significant_sentiment_effects = observed_sentiment_effects[
                        observed_sentiment_effects["p_value"] < 0.05
                    ]
                    if selected_sentiment_variable == "Age":
                        sentiment_explanation = (
                            "It is important to note that this model is inherently limited since AI sentiment was asked only to AI users. "
                            "These results are done on a dataset of ONLY AI users. "
                            f"The Age chart shows a generally higher modeled likelihood of selecting more "
                            f"favorable sentiment among older groups: {clean_label(str(highest_sentiment_group))} "
                            f"has the largest odds ratio ({highest_sentiment_odds:.2f}), while "
                            f"{clean_label(str(lowest_sentiment_group))} has the smallest ({lowest_sentiment_odds:.2f}). "
                            "There is a clear trend of when considering only AI users, the older someone is the more the model "
                            "believes they will favorably see AI. However, given the adoption numbers, this result is incredibly "
                            "misleading due to the limitation of non-AI users not being included. It may be a fair assumption that those who said Prefer not to say "
                            "more heavily unfavored AI due to privacy concerns. However, that is just an assumption."
                        )
                    else:
                        significant_names = [
                            clean_label(str(group))
                            for group in significant_sentiment_effects["Group"].tolist()
                        ]
                        significant_summary = (
                            ", ".join(significant_names)
                            if significant_names
                            else "no developer-type differences"
                        )
                        sentiment_explanation = (
                            "It is important to note that this model is inherently limited since AI sentiment was asked only to AI users. "
                            "These results are done on a dataset of ONLY AI users. "
                            f"The DevType chart does not show one consistent direction across roles: "
                            f"{clean_label(str(highest_sentiment_group))} has the largest odds ratio "
                            f"({highest_sentiment_odds:.2f}), while {clean_label(str(lowest_sentiment_group))} "
                            f"has the smallest ({lowest_sentiment_odds:.2f}). At the 0.05 level, the statistically "
                            f"significant role differences are {significant_summary}. This suggests that sentiment "
                            "toward AI may vary by developer role, but other factors may be more telling."
                        )
                else:
                    sentiment_explanation = (
                        "The selected variable has no non-reference effects available to interpret; "
                        "the reference group is represented by an odds ratio of 1.00."
                    )
                st.markdown(
                    f'<p class="model-explanation sentiment-model-explanation" '
                    f'style="width:100%;max-width:none;">{escape(sentiment_explanation)}</p>',
                    unsafe_allow_html=True,
                )
                sentiment_numeric_terms = sentiment_terms[
                    sentiment_terms["term"].isin(["Year", "WorkExp"])
                ].copy()
                if not sentiment_numeric_terms.empty:
                    st.subheader("Non-categorical model variables")
                    st.caption(
                        "Year and work experience are modeled numerically. Each percentage below is the "
                        "change in the modeled odds of selecting a more favorable AI sentiment category "
                        "associated with a one-unit increase."
                    )
                    sentiment_numeric_by_term = sentiment_numeric_terms.set_index("term")
                    for column, term, title in zip(
                        st.columns(2),
                        ["Year", "WorkExp"],
                        ["Year", "Work experience"],
                    ):
                        with column:
                            st.markdown(f"#### {title}")
                            if term not in sentiment_numeric_by_term.index:
                                st.write("This term is not available in the model results.")
                                continue
                            numeric_percent = (
                                float(sentiment_numeric_by_term.loc[term, "odds_ratio"]) - 1
                            ) * 100
                            st.markdown(f"**Percent:** {numeric_percent:+.1f}%")
                            numeric_explanation = (
                                f"Each additional {'survey year' if term == 'Year' else 'year of work experience'} "
                                f"is associated with approximately {abs(numeric_percent):.1f}% "
                                f"{'higher' if numeric_percent >= 0 else 'lower'} modeled odds of selecting a more favorable "
                                "AI sentiment category, holding the other model terms constant."
                            )
                            st.markdown(
                                f'<p class="numeric-explanation">{escape(numeric_explanation)}</p>',
                                unsafe_allow_html=True,
                            )

        sentiment_column.__exit__(None, None, None)

with graph_tab:
    tab_index("Create Graph", [
        ("Overview", "graph-overview"),
        ("Generated graph", "graph-output"),
    ])
    tab_anchor("graph-overview")
    st.subheader("Create Graph")
    st.write("Choose a field, summarize it, and compare the result across survey responses.")

    if data.empty:
        st.info("Load a CSV from the sidebar to create a graph.")
    else:
        graph_multiselect_columns = {
            "DevType",
            "Industry",
            "LanguageHaveWorkedWith",
            "LanguageWantToWorkWith",
            "AISelect",
        }

        def expand_graph_multiselect(frame: pd.DataFrame, column: str) -> pd.DataFrame:
            """Explode semicolon-delimited multi-select fields for graphing.

            Several survey fields are multi-select. Keeping values such as
            ``Developer, back-end;Developer, front-end`` intact creates
            artificial combination categories, so graphing needs one row per
            selected category before grouping or aggregating.
            """
            if column not in graph_multiselect_columns or column not in frame.columns:
                return frame
            expanded = frame.copy()
            expanded[column] = expanded[column].fillna("").astype(str).str.split(";")
            expanded = expanded.explode(column)
            expanded[column] = expanded[column].astype(str).str.strip()
            return expanded

        columns = data.columns.tolist()
        numeric_columns = data.select_dtypes(include="number").columns.tolist()
        tab_anchor("graph-controls")
        group_by_options = [
            column for column in columns
            if column not in numeric_columns or column == "Year"
        ]
        default_x = "Year" if "Year" in group_by_options else group_by_options[0]
        ordinal_orders = {
            "Age": [
                "Under 18 years old",
                "18-24 years old",
                "25-34 years old",
                "35-44 years old",
                "45-54 years old",
                "55-64 years old",
                "65 years or older",
                "Prefer not to say",
            ],
            "EdLevel": [
                "Primary/elementary school",
                "Secondary school",
                "Some college",
                "Associate degree",
                "Bachelor's degree",
                "Master's degree",
                "Professional degree",
                "Other",
            ],
            "OrgSize": [
                "Just me - I am a freelancer, sole proprietor, etc.",
                "2-9 employees",
                "Less than 20 employees",
                "20 to 99 employees",
                "100 to 499 employees",
                "500 to 999 employees",
                "1,000 to 4,999 employees",
                "5,000 to 9,999 employees",
                "10,000 or more employees",
                "I don’t know",
            ],
            "AISent": SENTIMENT_ORDER,
            "AIAcc": ATTITUDE_RESULT_FILES["AI accuracy"]["Age"][1],
            "AIComplex": ATTITUDE_RESULT_FILES["AI complexity"]["Age"][1],
            "AISelect": [
                "No, and I don't plan to",
                "No, but I plan to soon",
                "Yes",
                "Yes, I use AI tools monthly or infrequently",
                "Yes, I use AI tools weekly",
                "Yes, I use AI tools daily",
                "I don’t use AI tools",
            ],
        }

        def ordered_chart_values(column, values):
            cleaned_values = [str(value) for value in values]
            if column == "Year":
                return sorted(
                    cleaned_values,
                    key=lambda value: float(value) if value != MISSING_LABEL else float("inf"),
                )
            if column == "YearsCodePro":
                def experience_order(value):
                    if value == "Less than 1 year":
                        return 0.5
                    if value == "More than 50 years":
                        return 51.0
                    if value in {"", "NA", "N/A", MISSING_LABEL}:
                        return float("inf")
                    try:
                        return float(value)
                    except ValueError:
                        return float("inf")

                return sorted(cleaned_values, key=experience_order)
            if column in ordinal_orders:
                preferred = ordinal_orders[column]
                return [value for value in preferred if value in cleaned_values] + sorted(
                    set(cleaned_values).difference(preferred),
                    key=str.casefold,
                )
            return sorted(cleaned_values, key=str.casefold)

        # Use a regular container instead of st.form so dependent selectors
        # rerun immediately. This keeps the group multiselect synchronized when
        # the user changes Group by, rather than waiting for Submit.
        graph_form = st.container(border=True)
        with graph_form:
            include_graph_na = st.toggle(
                "Include N/A",
                value=False,
                key="create_graph_include_na",
                help="Include missing, N/A, and unspecified responses as groups.",
            )
        control_1, control_2, control_3, control_4 = graph_form.columns(4)
        with control_1:
            x_column = st.selectbox(
                "Group by",
                group_by_options,
                index=group_by_options.index(default_x),
                format_func=clean_label,
            )
        with control_2:
            comparison_options = [
                "None"
            ] + [
                column
                for column in columns
                if column != x_column
                and column != st.session_state.get("create_graph_split_by", "None")
            ]
            comparison_column = st.selectbox(
                "Compare by",
                comparison_options,
                format_func=clean_label,
            )
        with control_3:
            y_options = ["Percentage", "Count"]
            if "ConvertedCompYearly" in columns:
                y_options.append("Median compensation")
            if "ConvertedCompYearlyInflation" in columns:
                y_options.append("Median compensation (inflation-adjusted)")
            y_column = st.selectbox("Measure", y_options, format_func=clean_label)
        with control_4:
            chart_type = st.selectbox("Chart type", ["Line", "Bar", "Area"])

        split_label_column, split_year_column = graph_form.columns([1, 4])
        with split_label_column:
            split_by = st.selectbox(
                "Split by",
                ["None", "Year"],
                key="create_graph_split_by",
            )
        selected_split_values = []
        if split_by == "Year":
            year_options = ordered_chart_values(
                "Year",
                data["Year"].dropna().astype(str).unique().tolist(),
            )
            with split_year_column:
                selected_split_values = st.multiselect(
                    "Years to include",
                    year_options,
                    default=year_options,
                    key="create_graph_split_years",
                )

        graph_source = expand_graph_multiselect(data, x_column)
        if comparison_column != "None":
            graph_source = expand_graph_multiselect(graph_source, comparison_column)

        group_series = graph_source[x_column].fillna(MISSING_LABEL).astype(str)
        if not include_graph_na:
            group_series = group_series[
                ~group_series.isin({"", "NA", "N/A", MISSING_LABEL})
            ]
        group_values = ordered_chart_values(x_column, group_series.unique().tolist())
        if x_column == "Country":
            common_group_values = set(group_series.value_counts().head(10).index)
            default_group_values = [
                value for value in group_values if value in common_group_values
            ]
        else:
            default_group_values = group_values
        selected_group_values = graph_form.multiselect(
            f"{clean_label(x_column)} group(s)",
            group_values,
            default=default_group_values,
            key=f"create_graph_group_values_{x_column}",
        )

        selected_comparison_values = []
        if comparison_column != "None":
            comparison_series = graph_source[comparison_column].fillna(MISSING_LABEL).astype(str)
            if not include_graph_na:
                comparison_series = comparison_series[
                    ~comparison_series.isin({"", "NA", "N/A", MISSING_LABEL})
                ]
            if (
                comparison_column == "Year"
                or comparison_column in ordinal_orders
                or comparison_column == "YearsCodePro"
            ):
                comparison_values = ordered_chart_values(
                    comparison_column,
                    comparison_series.unique().tolist(),
                )
            else:
                comparison_values = comparison_series.value_counts().head(20).index.tolist()
            if comparison_column == "Country":
                default_comparison_values = comparison_values[:10]
            else:
                default_comparison_values = comparison_values
            selected_comparison_values = graph_form.multiselect(
                f"{clean_label(comparison_column)} group(s)",
                comparison_values,
                default=default_comparison_values,
                key=f"create_graph_comparison_values_{comparison_column}",
            )

        pending_graph_config = {
            "include_graph_na": include_graph_na,
            "x_column": x_column,
            "comparison_column": comparison_column,
            "y_column": y_column,
            "chart_type": chart_type,
            "split_by": split_by,
            "selected_split_values": list(selected_split_values),
            "selected_group_values": list(selected_group_values),
            "selected_comparison_values": list(selected_comparison_values),
        }
        submitted_now = graph_form.button("Submit", key="create_graph_submit")
        if submitted_now or "create_graph_config" not in st.session_state:
            st.session_state["create_graph_config"] = pending_graph_config

        submitted_graph_config = st.session_state["create_graph_config"]
        include_graph_na = submitted_graph_config["include_graph_na"]
        x_column = submitted_graph_config["x_column"]
        comparison_column = submitted_graph_config["comparison_column"]
        y_column = submitted_graph_config["y_column"]
        chart_type = submitted_graph_config["chart_type"]
        split_by = submitted_graph_config["split_by"]
        selected_split_values = submitted_graph_config["selected_split_values"]
        selected_group_values = submitted_graph_config["selected_group_values"]
        selected_comparison_values = submitted_graph_config["selected_comparison_values"]
        graph_source = expand_graph_multiselect(data, x_column)
        if comparison_column != "None":
            graph_source = expand_graph_multiselect(graph_source, comparison_column)

        group_columns = [x_column]
        if split_by != "None":
            group_columns.append(split_by)
        if comparison_column != "None":
            group_columns.append(comparison_column)
        graph_data = graph_source.copy()
        if not include_graph_na:
            for group_column in group_columns:
                group_values = graph_data[group_column].fillna(MISSING_LABEL).astype(str)
                graph_data = graph_data[
                    ~group_values.isin({"", "NA", "N/A", MISSING_LABEL})
                ]
        graph_x_values = graph_data[x_column].fillna(MISSING_LABEL).astype(str)
        graph_data = graph_data[graph_x_values.isin(selected_group_values)]
        if split_by == "Year":
            graph_year_values = graph_data["Year"].fillna(MISSING_LABEL).astype(str)
            graph_data = graph_data[graph_year_values.isin(selected_split_values)]

        if y_column in {"Percentage", "Count"}:
            chart_data = (
                graph_data.assign(_measure=1)
                .groupby(group_columns, dropna=False)["_measure"]
                .sum()
                .reset_index()
                .rename(columns={"_measure": "Count"})
            )
            if y_column == "Percentage":
                if comparison_column != "None":
                    denominator_columns = [x_column]
                    if split_by != "None":
                        denominator_columns.append(split_by)
                    denominator = chart_data.groupby(denominator_columns)["Count"].transform("sum")
                elif split_by != "None":
                    denominator = chart_data.groupby(split_by)["Count"].transform("sum")
                else:
                    denominator = chart_data["Count"].sum()
                chart_data["Percentage"] = (
                    chart_data["Count"].div(denominator).mul(100)
                )
                chart_data = chart_data.drop(columns="Count")
        else:
            # Compensation is intentionally exposed as a fixed median measure:
            # salary responses are highly skewed, and the graph should not
            # silently mix compensation with the Percentage/Count measures.
            numeric_column = (
                "ConvertedCompYearlyInflation"
                if y_column == "Median compensation (inflation-adjusted)"
                else "ConvertedCompYearly"
            )
            numeric_data = graph_data[group_columns + [numeric_column]].copy()
            numeric_data[numeric_column] = pd.to_numeric(
                numeric_data[numeric_column], errors="coerce"
            )
            numeric_data = numeric_data[numeric_data[numeric_column] > 0]
            grouped = numeric_data.dropna(subset=[numeric_column]).groupby(
                group_columns, dropna=False
            )[numeric_column]
            chart_data = grouped.median().reset_index(name=y_column)

        chart_data[x_column] = chart_data[x_column].fillna(MISSING_LABEL).astype(str)
        if split_by != "None":
            chart_data[split_by] = chart_data[split_by].fillna(MISSING_LABEL).astype(str)
        if comparison_column != "None":
            chart_data[comparison_column] = (
                chart_data[comparison_column].fillna(MISSING_LABEL).astype(str)
            )
            chart_data = chart_data[
                chart_data[comparison_column].isin(selected_comparison_values)
            ]
            pivot_index = [x_column]
            if split_by != "None":
                pivot_index.insert(0, split_by)
            chart_data = chart_data.pivot(
                index=pivot_index,
                columns=comparison_column,
                values=chart_data.columns[-1],
            ).fillna(0)
        elif split_by == "None" and x_column != "Year" and len(chart_data) > 30:
            measure_column = chart_data.columns[-1]
            chart_data = chart_data.nlargest(30, measure_column)
        if comparison_column == "None":
            index_columns = [x_column]
            if split_by != "None":
                index_columns.insert(0, split_by)
            chart_data = chart_data.set_index(index_columns)
        if split_by != "None":
            split_values = ordered_chart_values(
                split_by,
                chart_data.index.get_level_values(split_by).unique().tolist(),
            )
            ordered_x_values = ordered_chart_values(
                x_column,
                chart_data.index.get_level_values(x_column).unique().tolist(),
            )
            chart_data = chart_data.reindex(
                pd.MultiIndex.from_product(
                    [split_values, ordered_x_values],
                    names=[split_by, x_column],
                ),
                fill_value=0,
            )
        else:
            ordered_x_values = ordered_chart_values(x_column, chart_data.index.tolist())
            chart_data = chart_data.reindex(ordered_x_values)
            if MISSING_LABEL in chart_data.index:
                chart_data = pd.concat([
                    chart_data[chart_data.index != MISSING_LABEL],
                    chart_data.loc[[MISSING_LABEL]],
                ])

        if chart_data.empty:
            st.info("Select at least one comparison group to display the graph.")
        else:
            st.caption(f"{len(chart_data):,} groups shown")
            chart_frame = chart_data.reset_index()
            id_columns = [x_column]
            if split_by != "None":
                id_columns.insert(0, split_by)
            value_columns = [
                column for column in chart_frame.columns if column not in id_columns
            ]
            series_scale = alt.Scale(domain=value_columns)

            def render_graph_chart(chart_frame):
                if chart_type == "Bar":
                    bar_frame = chart_frame.melt(
                        id_vars=[x_column],
                        value_vars=value_columns,
                        var_name="Series",
                        value_name="Value",
                    )
                    bar_frame["_stack_end"] = bar_frame.groupby([x_column])["Value"].cumsum()
                    bar_frame["_stack_start"] = bar_frame["_stack_end"] - bar_frame["Value"]
                    graph_chart = alt.Chart(bar_frame).mark_bar().encode(
                        x=alt.X(
                            f"{x_column}:O",
                            title=clean_label(x_column),
                            sort=ordered_x_values,
                            axis=alt.Axis(labelAngle=-45, labelOverlap=False),
                        ),
                        y=alt.Y("_stack_start:Q", title=clean_label(y_column)),
                        y2="_stack_end:Q",
                        color=alt.Color(
                            "Series:N",
                            scale=series_scale,
                            legend=None,
                        ),
                    )
                else:
                    graph_chart = (
                        alt.Chart(chart_frame)
                        .transform_fold(value_columns, as_=["Series", "Value"])
                        .encode(
                            x=alt.X(
                                f"{x_column}:O",
                                title=clean_label(x_column),
                                sort=ordered_x_values,
                                axis=alt.Axis(labelAngle=-45, labelOverlap=False),
                            ),
                            y=alt.Y("Value:Q", title=clean_label(y_column)),
                            color=alt.Color(
                                "Series:N",
                                scale=series_scale,
                                legend=None,
                            ),
                        )
                    )
                    if chart_type == "Area":
                        graph_chart = graph_chart.mark_area()
                    else:
                        graph_chart = graph_chart.mark_line(
                            strokeDash=[6, 4],
                            point=alt.OverlayMarkDef(filled=True, size=70),
                        )
                st.altair_chart(graph_chart.properties(height=500), width='stretch')

            legend_frame = pd.DataFrame({"Series": value_columns})
            legend_chart = (
                alt.Chart(legend_frame)
                .mark_point(size=1, opacity=0)
                .encode(
                    color=alt.Color(
                        "Series:N",
                        scale=series_scale,
                        legend=alt.Legend(
                            orient="top",
                            direction="horizontal",
                            columns=min(6, max(1, len(value_columns))),
                            title=None,
                            labelLimit=320,
                        ),
                    )
                )
                .properties(height=60)
            )
            st.altair_chart(legend_chart, width='stretch')

            tab_anchor("graph-output")
            if split_by != "None":
                for row_start in range(0, len(split_values), 2):
                    row_columns = st.columns(2)
                    for split_value, chart_column in zip(
                        split_values[row_start:row_start + 2],
                        row_columns,
                    ):
                        with chart_column:
                            st.markdown(f"**{clean_label(split_by)}: {split_value}**")
                            year_frame = chart_data.xs(split_value, level=split_by).reset_index()
                            render_graph_chart(year_frame)
            else:
                render_graph_chart(chart_data.reset_index())
            with st.expander("Show exact values"):
                st.dataframe(chart_data, width='stretch')


with about_tab:
    tab_index("About", [
        ("Overview", "about-overview"),
        ("Raw Numbers", "raw-overview"),
    ])
    tab_anchor("about-overview")
    st.header("About this dashboard")
    st.markdown(
        """
        This dashboard uses Stack Overflow's annual developer survey to examine
        changes in respondents, developer roles, countries, programming languages,
        compensation, AI adoption, and sentiment toward AI.

        **What is included**

        The Main Page summarizes respondent counts and compares developer roles, countries, and programming languages across survey years. 
        It introduces the Stack Overflow survey data and provides context for interpreting the displayed trends and what to consider when
        reading the results found later in the dashboard.
        
        The Compensation tab includes inflation-adjusted annual compensation, compensation by year and role, and
        model-estimated effects by age, developer type, education, and organization
        size. 
        
        The Programming Language Adoption tab provides yearly language trends
        and a customizable language comparison. It also gives a model indicator on which languages are more likely to use AI relative to other languages.
        
        The AI tab includes adoption and
        atittudes about AI distributions, with a custom attitudes by variable section that anyone can put their interptation on, model-estimated AI adoption effects, and an
        ordinal model for AI sentiment. 
        
        Create Graph provide direct inspection and custom summaries of the loaded survey data which allows for any user to take any variable and convenintly graph it among those of a particular group.

        <div id="about-models" class="tab-anchor"></div>

        **How to interpret the models**

        Odds ratios above 1 indicate higher modeled odds relative to the reference
        group; odds ratios below 1 indicate lower modeled odds. 
        
        Categorical model charts include a reference group at 1.00. 
        
        Numeric effects describe the modeled change associated with a one-unit 
        increase in a numeric variable. P-values and confidence intervals describe 
        statistical uncertainty, not the practical importance of an effect. 
        
        These models estimate associations and do not establish causation.

        <div id="about-trends" class="tab-anchor"></div>

        **How to interpret the survey trends**

        Percentages describe the respondents available in each survey year, not a
        perfectly balanced panel or the entire global developer population. Compensation 
        is self-reported and affected by currency conversion, inflation adjustments (Model 
        takes into account inflated compensation), missingness, outliers, country
        mix (Not relevant to the compensation model), and role mix.

        Survey participation changes substantially over time not only in the total
        number of responses but also changes in wording of questions, response options, 
        and different formats in the way the question is asked. All of these can contribute
        to make comparisons between years less intreprtable. This dashboard attempted to make
        the most useful and intreprtable comparisons as possible despite these limitations.
        Confidence intervals and model results should therefore be read as evidence about these 
        survey samples, not definitive claims about all developers or all AI tools.
        """,
        unsafe_allow_html=True,
    )

    tab_anchor("raw-overview")
    st.subheader("Raw Numbers")
    st.write("Filter the survey responses and inspect the underlying values directly.")

    if data.empty:
        st.info("Load a CSV from the sidebar to view raw numbers.")
    else:
        filtered = data.copy()
        tab_anchor("raw-variable")
        st.subheader("What does a variable mean?")
        st.caption(f"Data source: {source_label}")
        variable_column = st.selectbox(
            "Select a variable",
            data.columns.tolist(),
            format_func=clean_label,
        )
        meaning, selections = variable_details(data, variable_column)
        st.write(f"**Meaning:** {meaning}")
        st.write(f"**Possible selections:** {selections}")

        filter_columns = [column for column in ["Year", "Country", "DevType", "AISelect"] if column in data.columns]
        with st.expander("Filters", expanded=True):
            filter_columns_selected = st.multiselect(
                "Choose fields to filter", filter_columns, default=["Year"] if "Year" in filter_columns else []
            )
            for column in filter_columns_selected:
                options = sorted(filtered[column].dropna().astype(str).unique().tolist())
                if column == "Year" and options:
                    selected = st.multiselect(clean_label(column), options, default=options)
                else:
                    selected = st.multiselect(
                        clean_label(column), options, default=options[:10],
                        help="Leave blank to show all values.",
                    )
                if selected:
                    filtered = filtered[filtered[column].astype(str).isin(selected)]

        st.write(f"Showing **{len(filtered):,}** of **{len(data):,}** responses")
        tab_anchor("raw-data")
        st.dataframe(filtered, width='stretch', height=520, hide_index=True)
        st.download_button(
            "Download filtered CSV",
            filtered.to_csv(index=False).encode("utf-8"),
            file_name="stackoverflow_filtered.csv",
            mime="text/csv",
        )

