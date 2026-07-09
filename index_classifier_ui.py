"""
index_classifier_ui.py
Streamlit UI for S&P Global Index Classification Pipeline.
All controls in main area — no sidebar dependency.

Run with: streamlit run index_classifier_ui.py
"""

import os
import sys
from datetime import datetime

import pandas as pd
import streamlit as st

# Page config
st.set_page_config(
    page_title="S&P Global Index Classifier",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",  # sidebar not required
)

# Minimal styling
st.markdown("""
<style>
    #MainMenu, footer { visibility: hidden; }
    .stApp { background: #fafbfc; }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }
    .header-title {
        font-size: 1.75rem;
        font-weight: 600;
        color: #1a1a2e;
        margin: 0;
    }
    .header-subtitle {
        color: #6b7280;
        font-size: 0.95rem;
        margin: 0.25rem 0 0 0;
    }
    .header-accent {
        height: 3px;
        background: linear-gradient(90deg, #C8102E 0%, #C8102E 60%, transparent 100%);
        margin: 1rem 0 2rem 0;
    }
    div[data-testid="stMetric"] {
        background: white;
        padding: 1.25rem 1.5rem;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
    }
    .stButton > button[kind="primary"] {
        background: #C8102E;
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: 500;
    }
    .stButton > button[kind="primary"]:hover {
        background: #a50d24;
    }
    .stTabs [aria-selected="true"] {
        color: #C8102E !important;
        border-bottom: 2px solid #C8102E !important;
    }
    .config-box {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #e5e7eb;
        margin-bottom: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Safe imports
sys.path.insert(0, r"C:\Users\kyle_ouyang\Documents\Test")

IMPORT_ERRORS = []
try:
    from file_utils import (
        process_file_multi_index,
        diagnose_file_structure,
        save_block_outputs,
        find_date_weight_columns,
        log_flagged_block,
        read_flagged_blocks,
        clear_flagged_blocks,
        write_batch_summary,
        setup_file_logging,
        sanity_check,
        enrich_from_metadata,
        DESIRED_ORDER,
        STD,
    )
except ImportError as e:
    IMPORT_ERRORS.append(str(e))

# Header
st.markdown("""
<h1 class="header-title">S&P Global Index Classifier</h1>
<p class="header-subtitle">Automated file processing for index management workflows</p>
<div class="header-accent"></div>
""", unsafe_allow_html=True)

if IMPORT_ERRORS:
    st.error(f"Import errors: {IMPORT_ERRORS}")
    st.stop()

# ============================================================
# CONFIGURATION (in main area, collapsible)
# ============================================================
IDENTIFIER_PRIORITY = [
    "isin", "sedol", "cusip", "ric", "bloomberg_ticker",
    "ticker", "mic", "gv_key", "stock_key", "perm_id",
    "org_id", "company_name",
]
SAVE_AI_JSON = False

# Configuration expander (main area)
with st.expander("⚙️ **Configuration** — click to expand/collapse", expanded=True):
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("**Folders**")
        input_folder = st.text_input(
            "Input folder",
            value=r"C:\Users\kyle_ouyang\Downloads\Client Files"
        )
        output_folder = st.text_input(
            "Output folder",
            value=r"C:\Users\kyle_ouyang\Outputs"
        )
        history_folder = st.text_input(
            "History folder",
            value=r"C:\Users\kyle_ouyang\Outputs\history"
        )

    with col_b:
        st.markdown("**Options**")
        use_ai = st.toggle("Enable AI classifier", value=False)
        require_identifier = st.toggle("Require identifier column", value=True)
        debug_mode = st.toggle("Debug mode", value=False)

        st.markdown("**API Settings** (optional, for AI)")
        api_url = st.text_input("API URL", value="")
        api_key = st.text_input("API Key", value="", type="password")

    with st.expander("System Prompt (advanced)"):
        system_prompt = st.text_area(
            "Prompt",
            value=(
                "You are a data classification assistant for S&P Global "
                "Index Management. Classify each column. Reply ONLY in JSON."
            ),
            height=100,
            label_visibility="collapsed",
        )


# ============================================================
# PIPELINE FUNCTION
# ============================================================
def process_folder(input_folder, output_folder, history_folder,
                   use_ai=False, api_url="", api_key="", system_prompt="",
                   require_identifier=True, debug=False):
    os.makedirs(output_folder, exist_ok=True)
    os.makedirs(history_folder, exist_ok=True)
    headers = {}
    if use_ai and api_url and api_key:
        headers = {
            "api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    elif use_ai:
        st.warning("AI enabled but API URL/key missing. Using rule-based only.")
        use_ai = False

    files = [f for f in sorted(os.listdir(input_folder))
             if f.lower().endswith((".xlsx", ".xls", ".csv", ".tsv", ".txt"))
             and "_clean" not in f.lower()]

    if not files:
        return {"error": "No files found in input folder"}

    total_saved = total_full = total_partial = total_reference = total_errors = 0
    summary = []

    progress = st.progress(0, text="Starting...")
    status = st.empty()

    for idx, file in enumerate(files):
        status.info(f"Processing {idx+1}/{len(files)}: **{file}**")
        filepath = os.path.join(input_folder, file)

        try:
            results, _ = process_file_multi_index(
                filepath, api_url=api_url, api_headers=headers,
                system_prompt=system_prompt, save_csv=False,
                debug=debug, use_ai=use_ai,
            )
        except Exception as e:
            log_flagged_block(output_folder, file, "Whole file", f"Error: {e}")
            total_errors += 1
            progress.progress((idx + 1) / len(files),
                              text=f"{idx+1}/{len(files)}")
            continue

        if not results:
            log_flagged_block(output_folder, file, "Whole file",
                              "No index blocks detected")
            total_errors += 1
            progress.progress((idx + 1) / len(files),
                              text=f"{idx+1}/{len(files)}")
            continue

        for block_key, (clean_df, classifications, warnings) in results.items():
            if clean_df.empty:
                log_flagged_block(output_folder, file, block_key, "Empty block")
                continue

            sheet_name = block_key.split("__")[0] if "__" in block_key else block_key
            clean_df = enrich_from_metadata(
                clean_df, file, sheet_name=sheet_name, block_key=block_key
            )

            date_cols, weight_cols = find_date_weight_columns(clean_df, classifications)

            has_any_identifier = any(
                id_col in clean_df.columns and clean_df[id_col].notna().any()
                for id_col in IDENTIFIER_PRIORITY
            )

            if require_identifier and not has_any_identifier:
                log_flagged_block(output_folder, file, block_key,
                                  "No identifier columns detected")
                total_errors += 1
                continue

            has_weight = bool(weight_cols)
            has_date = bool(date_cols)

            if not has_weight:
                mode = "reference"
            elif not has_date:
                mode = "partial"
            else:
                mode = "full"

            paths = save_block_outputs(
                clean_df=clean_df,
                classifications=classifications,
                filename=file,
                block_key=block_key,
                output_folder=output_folder,
                history_folder=history_folder,
                date_cols=date_cols,
                weight_cols=weight_cols,
                enforce_column_order=True,
                identifier_priority=IDENTIFIER_PRIORITY,
                save_json=SAVE_AI_JSON,
            )

            if paths.get("csv_path"):
                total_saved += 1
                if mode == "full":
                    total_full += 1
                elif mode == "partial":
                    total_partial += 1
                else:
                    total_reference += 1

            summary.append({
                "file": file, "block": block_key,
                "rows": len(clean_df), "cols": len(clean_df.columns),
                "has_date": has_date, "has_weight": has_weight,
                "has_identifier": has_any_identifier, "mode": mode,
            })

        progress.progress((idx + 1) / len(files), text=f"{idx+1}/{len(files)}")

    if summary:
        write_batch_summary(output_folder, summary)

    status.success("Processing complete")

    return {
        "total_files": len(files),
        "total_saved": total_saved,
        "total_full": total_full,
        "total_partial": total_partial,
        "total_reference": total_reference,
        "total_errors": total_errors,
        "summary": summary,
    }


# ============================================================
# QUICK STATS
# ============================================================
if os.path.exists(input_folder) and os.path.exists(output_folder):
    input_files = [f for f in os.listdir(input_folder)
                   if f.lower().endswith((".xlsx", ".xls", ".csv", ".tsv", ".txt"))
                   and "_clean" not in f.lower()]
    output_csvs = [f for f in os.listdir(output_folder) if f.endswith(".csv")]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Input Files", len(input_files))
    col2.metric("Output CSVs", len(output_csvs))
    col3.metric("AI Classifier", "Enabled" if use_ai else "Disabled")
    col4.metric("Require ID", "Yes" if require_identifier else "No")

# ============================================================
# TABS
# ============================================================
tab_run, tab_preview, tab_outputs, tab_flagged, tab_diag = st.tabs([
    "Run Pipeline", "Preview Structure", "Output Files",
    "Flagged Blocks", "Diagnostics",
])

# ---- TAB 1 ----
with tab_run:
    st.markdown("### Batch Processing")
    st.caption("Process all files in the input folder.")

    if not os.path.exists(input_folder):
        st.error(f"Input folder does not exist: `{input_folder}`")
    else:
        files = [f for f in sorted(os.listdir(input_folder))
                 if f.lower().endswith((".xlsx", ".xls", ".csv", ".tsv", ".txt"))
                 and "_clean" not in f.lower()]

        if not files:
            st.warning("No supported files found in input folder.")
        else:
            with st.expander(f"Files ready to process ({len(files)})",
                             expanded=False):
                file_df = pd.DataFrame([{
                    "File": f,
                    "Size (KB)": round(
                        os.path.getsize(os.path.join(input_folder, f)) / 1024, 1
                    ),
                    "Type": os.path.splitext(f)[1].upper().lstrip("."),
                } for f in files])
                st.dataframe(file_df, use_container_width=True, hide_index=True)

            if st.button("Process all files", type="primary", use_container_width=True):
                st.markdown("### Processing")
                result = process_folder(
                    input_folder=input_folder,
                    output_folder=output_folder,
                    history_folder=history_folder,
                    use_ai=use_ai, api_url=api_url, api_key=api_key,
                    system_prompt=system_prompt,
                    require_identifier=require_identifier, debug=debug_mode,
                )

                if "error" in result:
                    st.error(result["error"])
                else:
                    if result["total_errors"] == 0:
                        st.balloons()

                    st.markdown("### Summary")
                    col1, col2, col3, col4, col5 = st.columns(5)
                    col1.metric("Files", result["total_files"])
                    col2.metric("Full", result["total_full"])
                    col3.metric("Partial", result["total_partial"])
                    col4.metric("Reference", result["total_reference"])
                    col5.metric("Errors", result["total_errors"])

                    st.info(
                        f"{result['total_saved']} blocks saved · "
                        f"{result['total_saved'] * 2} total files (CSV + TXT)"
                    )

                    if result["summary"]:
                        detail_rows = [{
                            "Mode": e["mode"].capitalize(),
                            "File": e["file"],
                            "Block": e["block"],
                            "Rows": e["rows"],
                            "Cols": e["cols"],
                            "Date": "Yes" if e["has_date"] else "—",
                            "Weight": "Yes" if e["has_weight"] else "—",
                            "ID": "Yes" if e["has_identifier"] else "—",
                        } for e in result["summary"]]
                        st.dataframe(pd.DataFrame(detail_rows),
                                     use_container_width=True, hide_index=True)

# ---- TAB 2 ----
with tab_preview:
    st.markdown("### File Structure Preview")

    if not os.path.exists(input_folder):
        st.error("Input folder does not exist.")
    else:
        files = [f for f in sorted(os.listdir(input_folder))
                 if f.lower().endswith((".xlsx", ".xls", ".csv"))
                 and "_clean" not in f.lower()]

        if not files:
            st.warning("No files available for preview.")
        else:
            col1, col2 = st.columns([3, 1])
            with col1:
                selected_file = st.selectbox("Select file", files,
                                             label_visibility="collapsed")
            with col2:
                analyze_btn = st.button("Analyze", type="primary",
                                        use_container_width=True)

            if analyze_btn:
                filepath = os.path.join(input_folder, selected_file)
                with st.spinner(f"Analyzing {selected_file}..."):
                    diag = diagnose_file_structure(filepath)

                if "error" in diag:
                    st.error(f"Error: {diag['error']}")
                else:
                    total_blocks = sum(info["num_indices"]
                                       for info in diag.get("sheets", {}).values())
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Sheets", len(diag.get("sheets", {})))
                    col2.metric("Blocks", total_blocks)
                    col3.metric("Expected Outputs", total_blocks * 2)

                    for sheet, info in diag.get("sheets", {}).items():
                        with st.expander(
                            f"{sheet} — {info['num_indices']} block(s) · "
                            f"{info['rows']} × {info['columns']}",
                            expanded=True
                        ):
                            for block in info["blocks"]:
                                st.markdown(
                                    f"**{block['name']}** — "
                                    f"rows `{block['start_row']}-{block['end_row']}`, "
                                    f"cols `{block['start_col']}-{block['end_col']}` "
                                    f"({block['height']} × {block['width']})"
                                )

# ---- TAB 3 ----
with tab_outputs:
    st.markdown("### Output Files")

    if not os.path.exists(output_folder):
        st.warning("Output folder does not exist yet.")
    else:
        outputs = sorted(os.listdir(output_folder), reverse=True)
        csvs = [f for f in outputs if f.endswith(".csv") and f != "batch_summary.csv"]
        txts = [f for f in outputs if f.endswith(".txt") and f != "flagged_blocks.txt"]

        col1, col2, col3 = st.columns(3)
        col1.metric("CSV Files", len(csvs))
        col2.metric("TXT Files", len(txts))
        total_size = sum(
            os.path.getsize(os.path.join(output_folder, f))
            for f in outputs if os.path.isfile(os.path.join(output_folder, f))
        )
        col3.metric("Total Size", f"{total_size // 1024:,} KB")

        summary_path = os.path.join(output_folder, "batch_summary.csv")
        if os.path.exists(summary_path):
            try:
                summary_df = pd.read_csv(summary_path)
                st.markdown("#### Batch Summary")
                st.dataframe(summary_df.tail(50), use_container_width=True,
                             hide_index=True)
                with open(summary_path, "rb") as f:
                    st.download_button(
                        "Download batch summary",
                        data=f.read(),
                        file_name="batch_summary.csv",
                        mime="text/csv",
                    )
            except Exception as e:
                st.warning(f"Couldn't read summary: {e}")

        if csvs:
            with st.expander(f"All CSV outputs ({len(csvs)})"):
                csv_rows = [{
                    "File": f,
                    "Size (KB)": round(
                        os.path.getsize(os.path.join(output_folder, f)) / 1024, 1
                    ),
                    "Modified": datetime.fromtimestamp(
                        os.path.getmtime(os.path.join(output_folder, f))
                    ).strftime("%Y-%m-%d %H:%M"),
                } for f in csvs[:100]]
                st.dataframe(pd.DataFrame(csv_rows), use_container_width=True,
                             hide_index=True)

        with st.expander("Clean up outputs"):
            st.warning("This will permanently delete CSV and TXT output files.")
            if st.button("Clear all outputs", type="secondary"):
                deleted = 0
                for f in os.listdir(output_folder):
                    if f.endswith((".csv", ".txt")) and not f.startswith("_"):
                        try:
                            os.remove(os.path.join(output_folder, f))
                            deleted += 1
                        except Exception:
                            pass
                st.success(f"Deleted {deleted} files")
                st.rerun()

# ---- TAB 4 ----
with tab_flagged:
    st.markdown("### Flagged Blocks")

    log_content = read_flagged_blocks(output_folder)

    if log_content:
        st.text_area("Log", value=log_content, height=400,
                     label_visibility="collapsed")

        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "Download log", data=log_content,
                file_name="flagged_blocks.txt", mime="text/plain",
                use_container_width=True,
            )
        with col2:
            if st.button("Clear log", use_container_width=True):
                if clear_flagged_blocks(output_folder):
                    st.rerun()
    else:
        st.info("No flagged blocks. All processed blocks completed successfully.")

# ---- TAB 5 ----
with tab_diag:
    st.markdown("### Diagnostics")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Run sanity check", use_container_width=True):
            results = sanity_check()
            for name, result in results.items():
                st.text(f"{name}: {result}")
    with col2:
        if st.button("Enable audit logging", use_container_width=True):
            log_path = setup_file_logging(
                log_file=os.path.join(output_folder, "audit.log"),
                level="INFO"
            )
            st.success(f"Logging to: {log_path}")

# Footer
st.markdown("---")
st.caption(f"S&P Global Index Management · Data Classification Pipeline · "
           f"{datetime.now().strftime('%Y-%m-%d %H:%M')}")