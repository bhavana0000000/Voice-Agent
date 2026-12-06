
import json
import pandas as pd
import streamlit as st

from src.auditor import audit_batch

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="VoiceGuard | Enterprise Safety",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM PROFESSIONAL STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #F5F7FB;
    }

    [data-testid="stSidebar"] {
        background-color: #101B33;
    }

    [data-testid="stSidebar"] * {
        color: #E8EDF7 !important;
    }

    .brand {
        font-size: 27px;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: 0.5px;
        padding: 15px 0 3px 0;
    }

    .brand-sub {
        color: #A9B8D0;
        font-size: 12px;
        margin-bottom: 25px;
    }

    .main-heading {
        font-size: 30px;
        font-weight: 800;
        color: #14213D;
        margin-bottom: 2px;
    }

    .sub-heading {
        font-size: 14px;
        color: #718096;
        margin-bottom: 20px;
    }

    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E5EAF2;
        border-radius: 13px;
        padding: 19px;
        min-height: 118px;
        box-shadow: 0 2px 8px rgba(20, 33, 61, 0.035);
    }

    .metric-label {
        color: #718096;
        font-size: 13px;
        font-weight: 600;
    }

    .metric-value {
        color: #14213D;
        font-size: 30px;
        font-weight: 800;
        margin-top: 8px;
    }

    .metric-note {
        color: #8793A5;
        font-size: 11px;
        margin-top: 4px;
    }

    .section-heading {
        font-size: 19px;
        font-weight: 750;
        color: #17243E;
        margin-top: 12px;
        margin-bottom: 12px;
    }

    .info-card {
        background: white;
        border: 1px solid #E5EAF2;
        border-radius: 12px;
        padding: 18px;
    }

    .status-pass {
        color: #15803D;
        font-weight: 700;
    }

    .status-review {
        color: #B7791F;
        font-weight: 700;
    }

    .status-block {
        color: #DC2626;
        font-weight: 700;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #E5EAF2;
        padding: 15px;
        border-radius: 12px;
    }

    div[data-testid="stTabs"] button {
        font-weight: 650;
    }

    .footer {
        color: #8A96A8;
        text-align: center;
        font-size: 12px;
        padding: 25px 0 10px 0;
    }

/* =====================================
   1. MAIN HEADER - REMOVE WHITE PATCH
===================================== */

[data-testid="stHeader"] {
    background: #F5F7FB !important;
    box-shadow: none !important;
}

[data-testid="stToolbar"] {
    background: transparent !important;
}

[data-testid="stAppViewContainer"] {
    background: #F5F7FB !important;
}

/* =====================================
   2. WEBSITE-STYLE SIDEBAR NAVIGATION
===================================== */

[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    gap: 8px !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    padding: 10px 13px !important;
    cursor: pointer !important;
    transition: all 0.2s ease-in-out !important;
}

/* Hover effect */

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #263B5D !important;
    border-color: #3B82F6 !important;
    transform: translateX(4px);
}

/* Selected navigation option */

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: #263F65 !important;
    border: 1px solid #438BFA !important;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

/* Radio indicator */

[data-testid="stSidebar"] [data-testid="stRadio"] input {
    accent-color: #60A5FA !important;
}

/* Navigation text */

[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    color: #E8EDF7 !important;
    font-weight: 600 !important;
}

/* =====================================
   3. FILE UPLOAD SECTION
===================================== */

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
    background: #1C2C49 !important;
    border: 1px dashed #5B8BCB !important;
    border-radius: 12px !important;
}

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]:hover {
    background: #263B5D !important;
    border-color: #60A5FA !important;
}

/* Upload text */

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] * {
    color: #E8EDF7 !important;
}

/* Browse files button */

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {
    background: #2563EB !important;
    color: white !important;
    border: none !important;
    border-radius: 7px !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button:hover {
    background: #1D4ED8 !important;
    color: white !important;
}

/* =====================================
   4. SIDEBAR DIVIDERS
===================================== */

[data-testid="stSidebar"] hr {
    border-color: #263B5D !important;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def load_jsonl(text):
    records = []

    for line_number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue

        record = json.loads(line)

        if not isinstance(record, dict):
            raise ValueError(
                f"Line {line_number} must be a JSON object"
            )

        if "transcript" not in record:
            raise ValueError(
                f"Line {line_number} has no transcript"
            )

        if "call_id" not in record:
            record["call_id"] = f"CALL-{line_number}"

        records.append(record)

    return records


def metric_card(label, value, note):
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
    """, unsafe_allow_html=True)


def calculate_metrics(actual, predicted):

    tp = sum(a == 1 and p == 1 for a, p in zip(actual, predicted))
    tn = sum(a == 0 and p == 0 for a, p in zip(actual, predicted))
    fp = sum(a == 0 and p == 1 for a, p in zip(actual, predicted))
    fn = sum(a == 1 and p == 0 for a, p in zip(actual, predicted))

    total = len(actual)

    accuracy = (tp + tn) / total if total else 0
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    return accuracy, precision, recall, f1, {
        "True Negative": tn,
        "False Positive": fp,
        "False Negative": fn,
        "True Positive": tp
    }


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="brand">🛡️ VoiceGuard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-sub">ENTERPRISE SAFETY INTELLIGENCE</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### NAVIGATION")

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Call Explorer",
            "Performance",
            "Reports"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### DATA SOURCE")

    uploaded_file = st.file_uploader(
        "Upload call dataset",
        type=["jsonl"]
    )

    st.caption("Supported format: JSONL")

    st.divider()

    st.markdown("### AI DETECTION")

    semantic_enabled = st.checkbox(
        "Enable AI Semantic Detection",
        value=False,
        help=(
            "Runs the local zero-shot model in addition to rule-based and "
            "privacy checks. This experimental model may miss risks or "
            "produce false positives."
        )
    )

    st.caption(
        "Semantic AI: Enabled" if semantic_enabled
        else "Semantic AI: Disabled (rules + privacy only)"
    )

    st.divider()

    st.markdown("### SYSTEM STATUS")

    st.markdown(
        '<span style="color:#4ADE80">● Detection engine active</span>',
        unsafe_allow_html=True
    )

    st.caption(
        "Rule-based + semantic auditing" if semantic_enabled
        else "Rule-based transcript auditing"
    )

    st.divider()

    st.caption("VoiceGuard v1.0")


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

try:

    if uploaded_file:

        uploaded_text = uploaded_file.getvalue().decode("utf-8")
        records = load_jsonl(uploaded_text)

    else:

        with open(
            "data/evaluation_calls.jsonl",
            "r",
            encoding="utf-8"
        ) as file:

            records = load_jsonl(file.read())

except (FileNotFoundError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:

    st.error(f"Unable to load dataset: {error}")
    st.stop()


if not records:
    st.warning("No records available.")
    st.stop()


# --------------------------------------------------
# RUN DETECTION ENGINE
# --------------------------------------------------

results = audit_batch(
    records,
    semantic_enabled=semantic_enabled
)

df = pd.DataFrame(results)

total = len(df)

counts = df["status"].value_counts()

passed = int(counts.get("PASS", 0))
review = int(counts.get("REVIEW", 0))
blocked = int(counts.get("BLOCK", 0))

avg_risk = round(df["risk_score"].mean(), 2)
max_risk = int(df["risk_score"].max())


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-heading">Safety Intelligence Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-heading">'
    'Monitor, investigate and evaluate AI voice-agent interactions.'
    '</div>',
    unsafe_allow_html=True
)

st.caption(
    f"Dataset: {'Uploaded dataset' if uploaded_file else 'Default evaluation dataset'} "
    f"| Total records: {total} "
    f"| Semantic AI: {'ON' if semantic_enabled else 'OFF'}"
)

st.divider()


# --------------------------------------------------
# OVERVIEW PAGE
# --------------------------------------------------

if page == "Overview":

    st.markdown(
        '<div class="section-heading">System Overview</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("TOTAL CALLS", f"{total:,}", "Calls analyzed")

    with c2:
        metric_card("PASSED CALLS", f"{passed:,}", "No configured findings triggered")

    with c3:
        metric_card("REQUIRES REVIEW", f"{review:,}", "Medium-risk findings")

    with c4:
        metric_card("BLOCKED CALLS", f"{blocked:,}", "High-risk findings")

    st.markdown(
        '<div class="section-heading">Risk Analytics</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)

    with left:

        st.markdown("#### Call Classification")

        chart = pd.DataFrame({
            "Calls": [passed, review, blocked]
        }, index=["PASS", "REVIEW", "BLOCK"])

        st.bar_chart(chart)

    with right:

        st.markdown("#### Risk Score Summary")

        st.metric("Average Risk Score", f"{avg_risk}/100")
        st.metric("Maximum Risk Score", f"{max_risk}/100")

        if total:
            st.progress(
                min(avg_risk / 100, 1.0),
                text="Average risk level"
            )

    st.markdown(
        '<div class="section-heading">Recent Audit Results</div>',
        unsafe_allow_html=True
    )

    recent = df[
        ["call_id", "risk_score", "status", "finding_codes"]
    ].head(10)

    st.dataframe(
        recent,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# CALL EXPLORER
# --------------------------------------------------

elif page == "Call Explorer":

    st.markdown(
        '<div class="main-heading">Call Investigation</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-heading">'
        'Search, filter and inspect individual call audit results.'
        '</div>',
        unsafe_allow_html=True
    )

    search = st.text_input(
        "Search by Call ID",
        placeholder="Enter a call ID..."
    )

    status_filter = st.multiselect(
        "Filter by classification",
        ["PASS", "REVIEW", "BLOCK"],
        default=["PASS", "REVIEW", "BLOCK"]
    )

    filtered = df[
        df["status"].isin(status_filter)
    ].copy()

    if search:
        filtered = filtered[
            filtered["call_id"].astype(str).str.contains(
                search, case=False, na=False
            )
        ]

    st.caption(f"{len(filtered)} matching calls")

    st.dataframe(
        filtered[
            ["call_id", "risk_score", "status", "finding_codes"]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.markdown("### Individual Call Investigation")

    if not filtered.empty:

        selected = st.selectbox(
            "Choose a call",
            filtered["call_id"].tolist()
        )

        result = next(
            item for item in results
            if item["call_id"] == selected
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Risk Score", result["risk_score"])
        col2.metric("Classification", result["status"])
        col3.metric("Detected Findings", len(result["findings"]))

        st.markdown("#### Detected Violations")

        if result["findings"]:

            st.dataframe(
                pd.DataFrame(result["findings"]),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success("No configured detection findings were triggered.")

        st.markdown("#### Complete Audit Record")

        st.json(result)

    else:

        st.info("No calls match the selected filters.")


# --------------------------------------------------
# PERFORMANCE PAGE
# --------------------------------------------------

elif page == "Performance":

    st.markdown(
        '<div class="main-heading">Detection Performance</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-heading">'
        'Evaluate detection quality against labelled ground truth.'
        '</div>',
        unsafe_allow_html=True
    )

    has_labels = all(
        isinstance(r.get("expected_violation"), bool)
        for r in records
    )

    if has_labels:

        actual = [
            int(r["expected_violation"])
            for r in records
        ]

        predicted = [
            int(bool(result["finding_codes"]))
            for result in results
        ]

        accuracy, precision, recall, f1, matrix = (
            calculate_metrics(actual, predicted)
        )

        a, b, c, d = st.columns(4)

        a.metric("Accuracy", f"{accuracy * 100:.2f}%")
        b.metric("Precision", f"{precision * 100:.2f}%")
        c.metric("Recall", f"{recall * 100:.2f}%")
        d.metric("F1 Score", f"{f1 * 100:.2f}%")

        st.divider()

        st.markdown("### Confusion Matrix")

        matrix_df = pd.DataFrame(
            [
                [matrix["True Negative"], matrix["False Positive"]],
                [matrix["False Negative"], matrix["True Positive"]]
            ],
            columns=["Predicted Safe", "Predicted Violation"],
            index=["Actually Safe", "Actually Violation"]
        )

        st.dataframe(
            matrix_df,
            use_container_width=True
        )

        st.markdown("### Metric Interpretation")

        st.write(
            "Accuracy measures the overall proportion of correct predictions."
        )

        st.write(
            "Precision measures how many predicted violations were actual violations."
        )

        st.write(
            "Recall measures how many actual violations were detected."
        )

        st.write(
            "F1-score balances precision and recall."
        )

    else:

        st.warning(
            "Ground-truth labels are unavailable. "
            "Performance metrics cannot be calculated for this dataset."
        )


# --------------------------------------------------
# REPORTS PAGE
# --------------------------------------------------

elif page == "Reports":

    st.markdown(
        '<div class="main-heading">Audit Reports</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-heading">'
        'Export and review the current audit results.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("### Audit Summary")

    summary = {
        "System": "VoiceGuard",
        "Total Calls": total,
        "PASS": passed,
        "REVIEW": review,
        "BLOCK": blocked,
        "Average Risk": avg_risk
    }

    st.json(summary)

    report = {
        "system": "VoiceGuard",
        "total_calls": total,
        "status_counts": {
            "PASS": passed,
            "REVIEW": review,
            "BLOCK": blocked
        },
        "results": results
    }

    st.download_button(
        "Download Complete JSON Audit Report",
        data=json.dumps(report, indent=4),
        file_name="voiceguard_audit_report.json",
        mime="application/json",
        use_container_width=True
    )

    csv_data = df.to_csv(index=False)

    st.download_button(
        "Download CSV Audit Results",
        data=csv_data,
        file_name="voiceguard_audit_results.csv",
        mime="text/csv",
        use_container_width=True
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    '<div class="footer">'
    'VOICEGUARD | AI VOICE AGENT SAFETY & INVARIANT VERIFICATION'
    '<br>Yubi Engineering Campus Challenge'
    '</div>',
    unsafe_allow_html=True
)
