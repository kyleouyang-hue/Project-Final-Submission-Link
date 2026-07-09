import os
import re
import csv
import json
import shutil
import logging
import pandas as pd
import numpy as np
from datetime import datetime
from difflib import get_close_matches


logger = logging.getLogger(__name__)

# =====================================================================
# STANDARDIZED COLUMN NAME MAPPING
# =====================================================================

STD = {
    # =================================================================
    # INDEX METADATA
    # =================================================================
    "Index Code":            "index_code",
    "Index Name":            "index_name",

    # =================================================================
    # DATES
    # =================================================================
    "Date":                    "date",
    "Effective Date":          "effective_date",
    "Trade Date":              "trade_date",
    "As Of":                   "as_of_date",
    "As Of Date":              "as_of_date",
    "Date as of":              "date",
    "Rebalance Date":          "rebalance_date",
    "Valuation Date":          "date",
    "Pricing Date":            "date",
    "NAV Date":                "date",
    "EFF_DT":                  "effective_date",
    "CONVERT _DATE":           "date",
    "Closing Price 10/31/25":  "date",
    "Closing Price 4/30/26":   "date",
    "Final Date":              "date",
    "Reconstitution Date":     "rebalance_date",

    # =================================================================
    # IDENTIFIERS
    # =================================================================
    "ISIN":                    "isin",
    "CUSIP":                   "cusip",
    "SEDOL":                   "sedol",
    "Ticker":                  "ticker",
    "RIC":                     "ric",
    "MIC":                     "mic",
    "Bloomberg Ticker":        "bloomberg_ticker",
    "BB Ticker":               "bloomberg_ticker",
    "Symbol":                  "ticker",

    # =================================================================
    # INTERNAL IDs (numeric)
    # =================================================================
    "GV Key":                  "gv_key",
    "GVKEY":                   "gv_key",
    "Stock Key":               "stock_key",
    "StockKey":                "stock_key",
    "PermID":                  "perm_id",
    "Perm ID":                 "perm_id",
    "ORG ID":                  "org_id",
    "OrgID":                   "org_id",
    "SP ID":                   "sp_id",
    "S&P Global BMI ID":       "sp_global_bmi_id",
    "FactSet ID":              "factset_id",
    "FMR_ID":                  "fmr_id",

    # =================================================================
    # DESCRIPTIVE
    # =================================================================
    "Company Name":            "company_name",
    "Company":                 "company_name",
    "Issuer":                  "issuer_name",
    "Issuer Name":             "issuer_name",
    "Security Name":           "security_name",
    "Security Description":    "security_name",
    "Long Name":               "company_name",
    "Short Name":              "company_name",
    "Description":             "company_name",

    # =================================================================
    # LOCATION / CLASSIFICATION
    # =================================================================
    "Country":                 "country",
    "Country of Domicile":     "country_of_domicile",
    "Country of Exchange":     "country_of_exchange",
    "Domicile":                "country_of_domicile",
    "Country Name":            "country",
    "Country Code":            "country",

    "Currency":                "currency",
    "CCY":                     "currency",
    "Trade Currency":          "trade_currency",

    "Exchange":                "exchange",
    "Listing Exchange":        "exchange",
    "Primary Exchange":        "exchange",

    "GICS":                    "gics",
    "GICS Code":               "gics_code",
    "GICS Name":               "gics",
    "GICS Sector":             "gics_sector",
    "GICS Industry":           "gics_industry",
    "GICS Sub-Industry":       "gics_sub_industry",
    "Sub-Industry":            "gics_sub_industry",
    "Sector":                  "sector",
    "Industry":                "industry",
    "Industry Group":          "industry_group",

    # =================================================================
    # PRICING
    # =================================================================
    "Price":                   "price",
    "Closing Price":           "closing_price",
    "Close Price":             "closing_price",
    "Close":                   "closing_price",
    "Last Price":              "price",
    "Local Price":             "local_price",
    "Adjusted Price":          "adjusted_price",
    "Px":                      "price",
    "Px_Close":                "px_close",
    "FX Rate":                 "fx_rate",
    "Price Lot":               "price_lot",
    "PRICE LOT":               "price_lot",

    # =================================================================
    # SHARES
    # =================================================================
    "Shares":                  "shares",
    "Shares Outstanding":      "shares_outstanding",
    "Shs Out":                 "shares_outstanding",
    "Total Shares":            "total_shares",
    "Share Count":             "shares",
    "Float Shares":            "float_shares",
    "Index Shares":            "index_shares",
    "INDEX SHARES":            "index_shares",
    "Univ Shares":             "univ_shares",
    "FIDCNCMP_Shares":         "shares",

    # =================================================================
    # MARKET CAP
    # =================================================================
    "Market Cap":              "market_cap",
    "MKT Cap":                 "market_cap",
    "MCap":                    "market_cap",
    "Market Capitalization":   "market_cap",
    "Float Market Cap":        "float_market_cap",
    "Free Float MCAP":         "free_float_mcap",
    "Index Market Cap":        "index_market_cap",
    "INDEX MARKET CAP":        "index_market_cap",

    # =================================================================
    # WEIGHTS & FACTORS
    # =================================================================
    "Weight":                        "weight",
    "IdxWgt":                        "weight",
    "IWF":                           "iwf",
    "AWF":                           "awf",
    "AWF/IWF":                       "awf_iwf",
    "AWF/IWF (all 1.0)":             "awf_iwf",
    "Float Factor":                  "float_factor",
    "Weight/AWF":                    "weight",
    "Weight (sums to ~1)":           "weight",
    "Weight (sums to ~100%)":        "weight",
    "Weight (%)":                    "weight",
    "Fund Weight":                   "fund_weight",
    "Portfolio Weight":              "portfolio_weight",
    "Final Index Weight":            "final_index_weight",
    "FINAL_INDEX_WEIGHT":            "final_index_weight",
    "Current Weight":                "current_weight",
    "Final Weight":                  "final_weight",
    "Reconstitution Weight":         "reconstitution_weight",
    "Recon Wgt":                     "recon_weight",
    "RECON WGT":                     "recon_weight",
    "Index Weight":                  "weight",
    "INDEX WEIGHT":                  "weight",
    "Weight to Check":               "weight_check",
    "Max Weight Possible":           "max_weight_possible",
    "Sum of weight above cap":       "sum_weight_above_cap",
    "Sum of non-violators":          "sum_non_violators",
    "Scalar":                        "scalar",
    "Screen":                        "screen",
    "Model Exp":                     "model_exp",
    "Target Size Exp":               "target_size_exp",
    "Allocation needed for zero exp":"allocation_needed",
    "Start sweep wgt":               "start_sweep_wgt",
    "End sweep wgt":                 "end_sweep_wgt",

    # =================================================================
    # RETURNS
    # =================================================================
    "Return":                  "return",
    "Total Return":            "total_return",
    "Tot Ret":                 "total_return",
    "Simple Tot Ret":          "total_return",
    "Return_1M":               "return_1m",
    "Return_3M":               "return_3m",
    "Return_6M":               "return_6m",
    "Return_1Y":               "return_1y",
    "Return_YTD":              "return_ytd",
    "% Change":                "pct_change",
    "Pct Chg":                 "pct_change",
    "Chg":                     "chg",

    # =================================================================
    # RANKING / FILTERING
    # =================================================================
    "Rank":                    "rank",
    "Ranking":                 "rank",
    "Position":                "position",
    "Quintile":                "quintile",
    "Decile":                  "decile",
    "Rounds":                  "rank",

    # =================================================================
    # CORPORATE ACTIONS
    # =================================================================
    "CA":                      "ca",
    "Corporate Action":        "corporate_action",
    "CA Flag":                 "ca_flag",
    "Reconstitution Flag":     "reconstitution_flag",
    "Terms":                   "terms",

    # =================================================================
    # QA / VALIDATION
    # =================================================================
    "Weight Check":            "weight_check",
    "AWF Check":               "awf_check",
    "Index Shares Check":      "index_shares_check",
    "Index Market Cap Check":  "index_market_cap_check",
    "Sum Check":               "sum_check",
    "CHKSUM":                  "chksum",
    "chksum":                  "chksum",
    "Check":                   "check",
    "CHECK":                   "check",
    "Weight > Max?":           "weight_over_max",

    # =================================================================
    # JUNK (categories that get dropped or flagged)
    # =================================================================
    "Empty":                   "empty",
    "Divider/Separator":       "divider",
    "Flag/Zero":               "flag_zero",
}

JUNK_CATEGORIES = {
    "Empty", "Divider/Separator", "Flag/Zero",
    "Ambiguous", "Unknown",
}

DIVIDER_CHARS = {"", "|", "-", "*", "#", "/", "\\", "nan", "none", "null"}


# =====================================================================
# HEADER-ROW HELPERS
# =====================================================================

def is_header_like(val):
    """True if a single cell looks like a header (text, not pure number)."""
    if pd.isna(val):
        return False
    s = str(val).strip()
    if s.lower() in {"", "nan", "none", "null"}:
        return False
    if len(s) > 80:
        return False
    try:
        float(s.replace(",", "").replace("%", ""))
        return False
    except ValueError:
        return True


def looks_like_valid_header_row(row, min_filled_ratio=0.3):
    """Check if a row looks like a real header."""
    try:
        values = list(row)
    except Exception:
        return False
    n = len(values)
    if n == 0:
        return False
    non_null = sum(
        pd.notna(v) and str(v).strip().lower() not in {"", "nan", "none"}
        for v in values
    )
    if non_null < max(3, n * min_filled_ratio):
        return False
    header_like = sum(is_header_like(v) for v in values)
    return header_like >= max(3, non_null * 0.5)


def find_best_header_row(df, max_search=30):
    """Legacy helper: find single best header row."""
    best_row = 0
    best_score = -1
    n_cols = df.shape[1]
    for i in range(min(max_search, len(df))):
        row = list(df.iloc[i])
        non_null = sum(
            pd.notna(v) and str(v).strip().lower() not in {"", "nan", "none"}
            for v in row
        )
        if non_null < max(2, n_cols * 0.5):
            continue
        header_like = sum(is_header_like(v) for v in row)
        vals = [str(v).strip() for v in row if pd.notna(v) and str(v).strip()]
        unique = len(set(vals))
        rows_below = len(df) - i - 1
        if rows_below < 1:
            continue
        score = header_like * 3 + unique * 2 + non_null + min(rows_below, 10) - i * 0.1
        if score > best_score:
            best_score = score
            best_row = i
    return best_row


def find_data_block(df, max_search=15, max_col_shift=5):
    """
    Locate (header_row, start_col) for shifted data blocks.
    Universal: handles banners above, blank columns to the left.
    """
    n_rows, n_cols = df.shape
    best = {"score": -1, "header_row": 0, "start_col": 0}

    for r in range(min(max_search, n_rows)):
        for c in range(min(max_col_shift, n_cols)):
            sub = df.iloc[r:, c:]
            if sub.empty or sub.shape[1] < 3:
                continue
            row = list(sub.iloc[0])
            row_filled = sum(
                pd.notna(v) and str(v).strip() != ""
                for v in row
            )
            fill_ratio = row_filled / len(row) if len(row) else 0
            if fill_ratio < 0.4:
                continue
            if not looks_like_valid_header_row(row, min_filled_ratio=0.4):
                continue

            data_rows = 0
            for k in range(1, min(len(sub), 30)):
                next_row = list(sub.iloc[k])
                filled = sum(
                    pd.notna(v) and str(v).strip() != ""
                    for v in next_row
                )
                if filled >= max(3, len(row) * 0.25):
                    data_rows += 1
            if data_rows < 2:
                continue

            header_like = sum(is_header_like(v) for v in row)
            score = (header_like * 5
                     + row_filled * 2
                     + data_rows
                     + min(len(row), 100) * 0.3
                     - r * 0.3
                     - c * 1.0)
            if score > best["score"]:
                best = {"score": score, "header_row": r, "start_col": c}

    return best["header_row"], best["start_col"]


def clean_columns(cols):
    """Standardize column names + handle duplicates."""
    out = []
    seen = {}
    for i, c in enumerate(cols):
        try:
            name = str(c).strip() if pd.notna(c) else ""
        except Exception:
            name = str(c).strip()
        if (not name
                or name.lower() in {"nan", "none", "null"}
                or name.startswith("Unnamed")):
            name = f"col_{i}"
        if name in seen:
            seen[name] += 1
            name = f"{name}_{seen[name]}"
        else:
            seen[name] = 0
        out.append(name)
    return out


def normalize_df(df, header_row_override=None, start_col_override=None,
                 debug=False):
    """
    Universal DataFrame normalizer.
    Works for any file format: narrow, wide, banner-heavy, shifted.
    """
    if df is None or df.empty:
        return df

    # ---- Manual override path ----
    if header_row_override is not None:
        header_row = header_row_override
        start_col = start_col_override if start_col_override is not None else 0
        df = df.iloc[header_row:, start_col:].reset_index(drop=True)
        if df.empty or len(df) < 2:
            return pd.DataFrame()
        df.columns = list(df.iloc[0].values)
        df = df.iloc[1:].reset_index(drop=True)
        df = df.dropna(how="all").reset_index(drop=True)
        df.columns = clean_columns(df.columns)
        return df

    # ---- Universal auto-detection ----
    df = df.dropna(how="all").reset_index(drop=True)
    if df.empty:
        return df

    n_rows, n_cols = df.shape
    max_search = min(15, n_rows)
    candidates = []

    for r in range(max_search):
        row = list(df.iloc[r])
        non_null = sum(
            pd.notna(v) and str(v).strip().lower() not in {"", "nan", "none", "null"}
            for v in row
        )
        if non_null < max(3, n_cols * 0.15):
            continue

        header_like = sum(is_header_like(v) for v in row)
        vals = [str(v).strip() for v in row
                if pd.notna(v) and str(v).strip()]
        unique_ratio = len(set(vals)) / len(vals) if vals else 0

        data_rows_below = 0
        for k in range(r + 1, min(r + 20, n_rows)):
            next_row = df.iloc[k]
            filled = sum(
                pd.notna(v) and str(v).strip() != ""
                for v in next_row
            )
            if filled >= max(3, n_cols * 0.15):
                data_rows_below += 1

        score = (
            header_like * 3.0
            + unique_ratio * 5.0
            + (non_null / n_cols) * 3.0
            + min(data_rows_below, 20) * 0.2
            - r * 0.3
        )

        candidates.append({
            "row": r,
            "score": score,
            "header_like": header_like,
            "non_null": non_null,
            "unique_ratio": round(unique_ratio, 3),
            "data_rows_below": data_rows_below,
        })

    if debug and candidates:
        print(f"   [normalize_df] Top 5 header candidates:")
        for c in sorted(candidates, key=lambda x: -x["score"])[:5]:
            print(f"      row={c['row']:>2}, score={c['score']:.2f}, "
                  f"header_like={c['header_like']}, non_null={c['non_null']}, "
                  f"unique_ratio={c['unique_ratio']}, rows_below={c['data_rows_below']}")

    if not candidates:
        header_row, start_col = 0, 0
    else:
        best = max(candidates, key=lambda x: x["score"])
        header_row = best["row"]
        start_col = 0
        if header_row > 0 and n_cols > 30:
            block_row, block_col = find_data_block(df)
            if block_col > 0:
                header_row, start_col = block_row, block_col

    df = df.iloc[header_row:, start_col:].reset_index(drop=True)
    if df.empty or len(df) < 2:
        return pd.DataFrame()

    df.columns = list(df.iloc[0].values)
    df = df.iloc[1:].reset_index(drop=True)
    df = df.dropna(how="all").reset_index(drop=True)
    df.columns = clean_columns(df.columns)

    keep_cols = []
    for col in df.columns:
        col_name = str(col).strip() if pd.notna(col) else ""
        is_generic = (
            not col_name
            or col_name.lower() in {"nan", "none", "null"}
            or col_name.startswith("col_")
        )
        col_series = df[col]
        if isinstance(col_series, pd.DataFrame):
            col_series = col_series.iloc[:, 0]
        is_empty = col_series.isna().all()
        if not (is_generic and is_empty):
            keep_cols.append(col)
    df = df[keep_cols]
    return df


# =====================================================================
# FILE READING
# =====================================================================

def detect_delimiter(filepath, sample_size=4096):
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            sample = f.read(sample_size)
        return csv.Sniffer().sniff(sample, delimiters=",\t|;").delimiter
    except Exception:
        return ","


def read_any_file(filepath, header_row_override=None, start_col_override=None):
    fp = str(filepath).lower()
    if fp.endswith((".xlsx", ".xls")):
        raw = pd.read_excel(filepath, sheet_name=None, header=None, dtype=object)
        return {
            name: normalize_df(df, header_row_override, start_col_override)
            for name, df in raw.items()
        }
    if fp.endswith(".csv"):
        df = pd.read_csv(filepath, header=None, dtype=str,
                         keep_default_na=False, na_values=[""])
        return normalize_df(df, header_row_override, start_col_override)
    if fp.endswith(".tsv"):
        df = pd.read_csv(filepath, sep="\t", header=None, dtype=str,
                         keep_default_na=False, na_values=[""])
        return normalize_df(df, header_row_override, start_col_override)
    if fp.endswith(".txt"):
        delimiter = detect_delimiter(filepath)
        df = pd.read_csv(filepath, sep=delimiter, header=None, engine="python",
                         dtype=str, keep_default_na=False, na_values=[""])
        return normalize_df(df, header_row_override, start_col_override)
    raise ValueError(f"Unsupported file type: {filepath}")


def extract_column_samples(df, n=5):
    samples = {}
    for col in df.columns:
        col_data = df[col]
        if isinstance(col_data, pd.DataFrame):
            col_data = col_data.iloc[:, 0]
        s = col_data.dropna()
        s = s[~s.astype(str).str.strip().str.lower().isin(
            ["", "nan", "none", "null"])]
        if not s.empty:
            samples[str(col)] = s.astype(str).head(n).tolist()
    return samples


# =====================================================================
# VALUE-LEVEL CLASSIFIERS
# =====================================================================

def _clean_val(val):
    if val is None:
        return ""
    s = str(val).strip()
    if s.lower() in {"nan", "none", "null", "n/a", "na", "#n/a"}:
        return ""
    return s


def is_isin(val):
    v = _clean_val(val).upper()
    return bool(re.match(r'^[A-Z]{2}[A-Z0-9]{9}[0-9]$', v))

def is_cusip(val):
    v = _clean_val(val).upper()
    return bool(re.match(r'^[A-Z0-9]{9}$', v)) and not is_isin(val)

def is_sedol(val):
    v = _clean_val(val).upper()
    return bool(re.match(r'^[A-Z0-9]{7}$', v))

def is_ticker(val):
    v = _clean_val(val).upper()
    return (bool(re.match(r'^[A-Z]{1,5}(\.[A-Z]{1,2})?$', v)) and "." not in v[-3:]) or \
           bool(re.match(r'^[A-Z]{1,5}\.[A-Z]$', v))

def is_ric(val):
    v = _clean_val(val).upper()
    return bool(re.match(r'^[A-Z0-9]{1,6}\.[A-Z]{1,3}$', v))

def is_mic(val):
    v = _clean_val(val).upper()
    return bool(re.match(r'^X[A-Z]{3}$', v))

def is_permid(val):
    v = _clean_val(val)
    return bool(re.match(r'^[45]\d{9}$', v))

def is_org_id(val):
    v = _clean_val(val)
    return bool(re.match(r'^\d{10}$', v))

def is_stockkey(val):
    """Stock Key: 6-8 digits (NOT 10)."""
    v = _clean_val(val)
    return bool(re.match(r'^\d{6,8}$', v)) and len(v) != 10

def is_gvkey(val):
    return bool(re.match(r'^\d{4,6}$', _clean_val(val)))

def is_gics(val):
    return bool(re.match(r'^\d{2}(\d{2})?(\d{2})?(\d{2})?$', _clean_val(val)))

def is_index_code(val):
    return bool(re.match(r'^SP[A-Z0-9]{2,}$', _clean_val(val).upper()))

def is_currency(val):
    v = _clean_val(val).upper()
    return v in {"USD", "EUR", "GBP", "JPY", "CAD", "AUD", "CHF", "CNY",
                 "HKD", "SGD", "SEK", "NOK", "DKK", "NZD", "KRW", "INR",
                 "MXN", "BRL", "ZAR", "TRY", "RUB", "PLN", "TWD", "THB"}

def is_country(val):
    v = _clean_val(val).upper()
    if v in {"US", "USA", "UK", "GB", "CA", "JP", "DE", "FR", "AU", "CN",
             "HK", "SG", "IN", "BR", "MX", "IT", "ES", "NL", "CH", "SE"}:
        return True
    countries = {"united states", "united kingdom", "canada", "japan",
                 "germany", "france", "australia", "china", "hong kong",
                 "singapore", "india", "brazil", "mexico", "italy", "spain"}
    return v.lower() in countries

def is_date(val):
    v = _clean_val(val)
    if not v:
        return False
    patterns = [
        r'^\d{4}-\d{2}-\d{2}',
        r'^\d{1,2}/\d{1,2}/\d{2,4}$',
        r'^\d{4}/\d{2}/\d{2}$',
        r'^\d{8}$',
        r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}',
    ]
    return any(re.match(p, v) for p in patterns)

def is_number(val):
    v = _clean_val(val).replace(",", "").replace("%", "")
    if not v:
        return False
    try:
        float(v)
        return True
    except ValueError:
        return False

def is_weight(val):
    if not is_number(val):
        return False
    try:
        f = float(_clean_val(val).replace(",", "").replace("%", ""))
        return -100 <= f <= 100
    except ValueError:
        return False

def is_price(val):
    if not is_number(val):
        return False
    try:
        v = _clean_val(val).replace(",", "")
        f = float(v)
        return 0.01 <= f <= 1_000_000 and "." in v
    except ValueError:
        return False

def is_shares(val):
    if not is_number(val):
        return False
    try:
        f = float(_clean_val(val).replace(",", ""))
        return f >= 1000 and f == int(f)
    except ValueError:
        return False

def is_rank(val):
    if not is_number(val):
        return False
    try:
        f = float(_clean_val(val))
        return f == int(f) and 1 <= f <= 10000
    except ValueError:
        return False


# =====================================================================
# COLUMN-NAME CLASSIFIER (fuzzy matching)
# =====================================================================

CATEGORY_NAMES = {
    "ORG ID":       ["org id", "orgid", "org_id", "organization id", "organisation id", "organization identifier", "lseg org id", "refinitiv org id", "org", "org number"],
    "Stock Key":    ["stock key", "stockkey", "stock_key", "sp stock key", "s&p stock key", "internal stock id"],
    "Company Name": ["company name", "company", "name", "security name", "security description", "issuer", "issuer name", "description", "long name", "short name", "entity name", "firm name", "instrument name", "asset name", "company_name", "co_name", "coname", "full name", "legal name"],
    "PermID":       ["permid", "perm id", "perm_id", "permanent id", "permanent identifier", "refinitiv permid", "lseg permid"],
    "Index Code":   ["index code", "index", "sp index", "spcode", "indexcode", "sptr", "spx", "benchmark"],
    "ISIN":         ["isin", "isn", "isinn", "isin code"],
    "CUSIP":        ["cusip", "csip", "cuspid", "cusip number"],
    "SEDOL":        ["sedol", "sedl", "sedol number", "sedolchk"],
    "Ticker":       ["ticker", "tickr", "tick", "symbol", "trading symbol"],
    "RIC":          ["ric", "reuters", "reuters code", "reuters ric"],
    "MIC":          ["mic", "market identifier", "exchange code"],
    "GV Key":       ["gv key", "gvkey", "gv_key", "gvkey number"],
    "Country":      ["country", "country name", "country code", "domicile", "exchange country", "exchange country name"],
    "Currency":     ["currency", "ccy", "curr", "trade currency"],
    "Exchange":     ["exchange", "exch", "listing exchange", "primary exchange"],
    "GICS":         ["gics", "gics code", "gics name", "industry code", "sub-industry"],
    "Sector":       ["sector", "gics sector", "sector name"],
    "Industry":     ["industry", "gics industry", "industry name", "industry group"],
    "Price":        ["price", "closing price", "close price", "close", "last price", "px", "px_close"],
    "Shares":       ["shares", "shares outstanding", "shs out", "share count", "fidcncmp_shares", "total shares"],
    "Market Cap":   ["market cap", "mkt cap", "mcap", "market capitalization"],
    "Return":       ["return", "tot ret", "total return", "total_return", "simple tot ret", "chg", "pct chg", "% change"],
    "Rank":         ["rank", "ranking", "position", "rounds"],
    "Weight/AWF": [
        "weight", "fund weight", "portfolio weight", "awf", "iwf",
        "index weight", "adj. weight", "adj weight", "adj_wt", "wgt",
        "final index weight", "final index wgt", "final weight", "final wgt",
        "weight (%)", "current weight", "current wgt", "reconstitution weight",
        "weight to check", "max weight possible", "sum of weight above cap",
        "sum of non-violators", "scalar", "screen", "model exp", "target size exp",
        "allocation needed for zero exp", "start sweep wgt", "end sweep wgt", "recon wgt"
    ],
    "Date": [
        "date", "effective date", "trade date", "as of", "date as of", "rebalance date",
        "valuation date", "pricing date", "nav date", "eff_dt", "convert_date", "convert date",
        "final date", "reconstitution date", "closing price", "closing price 10/31/25", "closing price 4/30/26"
    ],
}


def fuzzy_category(col):
    col_lower = str(col).lower().replace("_", " ").replace("-", " ").strip()
    for cat, variants in CATEGORY_NAMES.items():
        for v in variants:
            if v == col_lower or v in col_lower or col_lower in v:
                return cat
    for cat, variants in CATEGORY_NAMES.items():
        match = get_close_matches(col_lower, variants, n=1, cutoff=0.8)
        if match:
            return cat
    return None


def classify_column(samples, col_name, total_rows=None, non_null_count=None):
    if not samples:
        return "Ambiguous (all NaN)"

    fuzzy_first = fuzzy_category(col_name)
    if fuzzy_first in {"Date", "Weight/AWF", "Company Name", "ISIN", "CUSIP", "SEDOL",
                       "Ticker", "RIC", "MIC", "GICS", "Sector", "Industry",
                       "ORG ID", "PermID", "Stock Key", "GV Key",
                       "Country", "Currency", "Exchange"}:
        return fuzzy_first

    if total_rows and non_null_count is not None:
        fill_ratio = non_null_count / total_rows if total_rows > 0 else 0
        if fill_ratio < 0.1:
            return f"{fuzzy_first} (sparse)" if fuzzy_first else "Ambiguous (sparse)"

    counts = {k: 0 for k in [
        "Index Code", "ISIN", "CUSIP", "SEDOL", "Ticker", "RIC", "MIC",
        "GV Key", "Stock Key", "PermID", "ORG ID",
        "GICS", "Currency", "Country",
        "Date", "Weight/AWF", "Price", "Shares", "Rank",
    ]}

    for v in samples:
        s = _clean_val(v)
        if not s:
            continue
        if is_isin(s):          counts["ISIN"] += 1
        elif is_date(s):        counts["Date"] += 1
        elif is_cusip(s):       counts["CUSIP"] += 1
        elif is_sedol(s):       counts["SEDOL"] += 1
        elif is_ric(s):         counts["RIC"] += 1
        elif is_mic(s):         counts["MIC"] += 1
        elif is_permid(s):      counts["PermID"] += 1
        elif is_org_id(s):      counts["ORG ID"] += 1
        elif is_gvkey(s):       counts["GV Key"] += 1
        elif is_stockkey(s):    counts["Stock Key"] += 1
        elif is_gics(s):        counts["GICS"] += 1
        elif is_currency(s):    counts["Currency"] += 1
        elif is_country(s):     counts["Country"] += 1
        elif is_index_code(s):  counts["Index Code"] += 1
        elif is_ticker(s):      counts["Ticker"] += 1
        elif is_price(s):       counts["Price"] += 1
        elif is_shares(s):      counts["Shares"] += 1
        elif is_rank(s):        counts["Rank"] += 1
        elif is_weight(s):      counts["Weight/AWF"] += 1

    max_cat = max(counts, key=lambda k: counts[k])
    threshold = max(1, len(samples) // 2)

    if counts[max_cat] >= threshold:
        if fuzzy_first and fuzzy_first in counts and counts[fuzzy_first] > 0:
            return fuzzy_first
        return max_cat
    if fuzzy_first:
        return fuzzy_first
    return "Other"


def classify_dataframe_columns(df, n_samples=10):
    result = {}
    total_rows = len(df)
    for col in df.columns:
        col_clean = str(col).strip()
        if (not col_clean
                or col_clean.lower() in {"nan", "none", "null"}
                or col_clean.startswith("Unnamed")
                or col_clean.startswith("col_")):
            continue
        col_data = df[col]
        if isinstance(col_data, pd.DataFrame):
            col_data = col_data.iloc[:, 0]
        non_null = col_data.dropna()
        non_null = non_null[~non_null.astype(str).str.strip().str.lower().isin(
            ["", "nan", "none", "null", "n/a", "#n/a"])]
        samples = [str(v).strip() for v in non_null.head(n_samples).tolist()]
        result[col_clean] = classify_column(
            samples, col_clean,
            total_rows=total_rows,
            non_null_count=len(non_null)
        )
    return result


# =====================================================================
# DIAGNOSTICS
# =====================================================================

def _sanitize(obj):
    if isinstance(obj, set):
        return [_sanitize(x) for x in obj]
    if isinstance(obj, dict):
        return {str(k): _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize(x) for x in obj]
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj) if not np.isnan(obj) else None
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    return str(obj)


def _parse_date(series):
    try:
        numeric = pd.to_numeric(series, errors="coerce")
        if numeric.notna().any():
            valid = numeric[(numeric >= 19000101) & (numeric <= 21001231)]
            if len(valid) > 0:
                return pd.to_datetime(
                    numeric.astype("Int64").astype(str),
                    format="%Y%m%d", errors="coerce"
                )
    except Exception:
        pass
    return pd.to_datetime(series, errors="coerce")


def analyze_column(series):
    total = len(series)
    str_series = series.astype(str).str.strip()
    is_blank = str_series.str.lower().isin(
        ["", "nan", "none", "null", "n/a", "#n/a"])
    non_null = series[~(series.isna() | is_blank)]
    fill_ratio = len(non_null) / total if total else 0
    unique_count = non_null.nunique() if len(non_null) else 0
    samples = non_null.astype(str).head(10).tolist()

    dtype_hint = "mixed"
    is_divider = False
    is_awf_like = False

    if len(non_null):
        if unique_count == 1 and samples:
            val = str(samples[0]).strip()
            if val in DIVIDER_CHARS:
                is_divider = True
                dtype_hint = f"divider (all = {val!r})"

        try:
            numeric = pd.to_numeric(non_null, errors="coerce")
            numeric_ratio = numeric.notna().sum() / len(non_null)
            if numeric_ratio > 0.9:
                nd = numeric.dropna()
                if nd.nunique() == 1 and nd.iloc[0] == 1.0:
                    is_awf_like = True
                    dtype_hint = "constant 1.0 (likely AWF/IWF)"
                elif nd.max() <= 1.0 and nd.min() >= 0 and nd.nunique() > 5:
                    dtype_hint = "float 0-1 (likely weight/AWF)"
                elif (nd == nd.astype(int)).all():
                    mn, mx = int(nd.min()), int(nd.max())
                    if not is_divider:
                        dtype_hint = f"integer (min={mn}, max={mx})"
                    if nd.nunique() == 1:
                        dtype_hint = f"integer (all = {int(nd.iloc[0])})"
                    if 19000101 <= mn <= 21001231 and nd.nunique() > 1:
                        dtype_hint += " [possibly YYYYMMDD date]"
                else:
                    if not is_divider and not is_awf_like:
                        dtype_hint = f"float (min={nd.min():.4f}, max={nd.max():.4f})"
                    if nd.nunique() == 1:
                        dtype_hint = f"float (all = {nd.iloc[0]})"
            elif not is_divider:
                dtype_hint = "text/mixed"
        except Exception:
            pass

    return {
        "fill_ratio": round(fill_ratio, 3),
        "unique_count": int(unique_count),
        "total_rows": total,
        "non_null_count": len(non_null),
        "dtype_hint": dtype_hint,
        "samples": samples,
        "is_divider": is_divider,
        "is_awf_like": is_awf_like,
    }


def pre_classify(col_name, diag):
    fill = diag["fill_ratio"]
    unique = diag["unique_count"]
    samples = diag.get("samples", [])

    if fill == 0:
        return "Empty"
    if unique == 1 and fill > 0.5 and samples:
        val = str(samples[0]).strip()
        if val in DIVIDER_CHARS:
            return "Divider/Separator"
    return None


def validate_classification(df, classification, diagnostics):
    validated = {}
    warnings = {}

    for col, cat in classification.items():
        if col not in df.columns:
            validated[col] = cat
            continue

        diag = diagnostics.get(col, {})
        fill = diag.get("fill_ratio", 0)
        dtype = diag.get("dtype_hint", "")
        unique = diag.get("unique_count", 0)
        samples = diag.get("samples", [])

        col_lower = str(col).lower().replace("_", " ").replace("-", " ").strip()

        if fill == 0:
            validated[col] = "Empty"
            warnings[col] = "100% empty"
            continue

        if unique == 1 and samples:
            val = str(samples[0]).strip()
            if val in DIVIDER_CHARS:
                validated[col] = "Divider/Separator"
                continue

        if unique == 1 and fill > 0.5 and samples:
            val_str = str(samples[0]).strip()
            try:
                val_num = float(val_str)
                if val_num == 1.0:
                    validated[col] = "AWF/IWF (all 1.0)"
                    warnings[col] = "All values = 1.0"
                    continue
                elif val_num == 0.0:
                    validated[col] = "Flag/Zero"
                    warnings[col] = "All values = 0"
                    continue
                else:
                    validated[col] = f"Constant ({val_num})"
                    warnings[col] = f"All values = {val_num}"
                    continue
            except (ValueError, TypeError):
                validated[col] = f"Constant ({val_str[:20]})"
                warnings[col] = f"All values = {val_str[:20]}"
                continue

        if cat in ("Stock Key", "PermID", "ORG ID", "Other", "Rank"):
            if any(kw in col_lower for kw in
                   ["org id", "orgid", "organization", "organisation"]):
                validated[col] = "ORG ID"
                if cat != "ORG ID":
                    warnings[col] = f"Reclassified {cat} → ORG ID (column name)"
                continue
            if any(kw in col_lower for kw in
                   ["permid", "perm id", "permanent"]):
                validated[col] = "PermID"
                if cat != "PermID":
                    warnings[col] = f"Reclassified {cat} → PermID (column name)"
                continue
            if any(kw in col_lower for kw in
                   ["stock key", "stockkey", "sp stock"]):
                validated[col] = "Stock Key"
                if cat != "Stock Key":
                    warnings[col] = f"Reclassified {cat} → Stock Key (column name)"
                continue
            if samples:
                first_val = str(samples[0]).strip()
                if first_val.isdigit():
                    if len(first_val) == 10:
                        if cat != "PermID":
                            validated[col] = "ORG ID"
                            warnings[col] = "10-digit numeric → ORG ID (by length)"
                            continue
                    elif 6 <= len(first_val) <= 8:
                        validated[col] = "Stock Key"
                        if cat != "Stock Key":
                            warnings[col] = f"Reclassified {cat} → Stock Key (6-8 digits)"
                        continue

        if cat in ("Other", "Ambiguous"):
            name_keywords = ["name", "company", "issuer", "description",
                             "security name", "entity", "firm"]
            column_hints_name = any(kw in col_lower for kw in name_keywords)
            if samples:
                sample_str = " ".join(str(s) for s in samples[:5]).lower()
                has_words = any(len(str(s)) > 5 and " " in str(s) for s in samples)
                corporate_suffixes = [
                    " inc", " corp", " ltd", " llc", " sa", " ag", " co",
                    " group", " holdings", " plc", " nv", " se", " gmbh",
                    " ltda", " s.a.", " s.p.a.", " kk"
                ]
                has_corp_suffix = any(sfx in sample_str for sfx in corporate_suffixes)
                if column_hints_name or has_corp_suffix or (has_words and column_hints_name):
                    validated[col] = "Company Name"
                    reason = "column name" if column_hints_name else "corporate suffix pattern"
                    warnings[col] = f"Reclassified {cat} → Company Name ({reason})"
                    continue

        if cat in ("Weight/AWF", "Weight"):
            try:
                numeric = pd.to_numeric(df[col], errors="coerce").dropna()
                s = numeric.sum()
                if 0.95 <= s <= 1.05:
                    validated[col] = "Weight (sums to ~1)"
                elif 95 <= s <= 105:
                    validated[col] = "Weight (sums to ~100%)"
                elif numeric.max() <= 1.0 and numeric.min() >= 0:
                    validated[col] = "AWF/IWF"
                else:
                    validated[col] = cat
                    warnings[col] = f"Sum={s:.3f} (unusual)"
                continue
            except Exception:
                pass

        if cat in ("Other", "Rank", "Weight/AWF") and "YYYYMMDD" in dtype:
            validated[col] = "Date"
            warnings[col] = f"Reclassified {cat} → Date (YYYYMMDD)"
            continue

        CATEGORY_ALIASES = {
            "Ticker Symbol":       "Ticker",
            "Symbol":              "Ticker",
            "Security Identifier": "CUSIP",
            "Numeric Measure":     "Other",
            "Score":               "Other",
            "Category Code":       "Other",
            "Binary Flag":         "Other",
            "Weight":              "Weight/AWF",
            "Weight Factor":       "Weight/AWF",
        }
        if cat in CATEGORY_ALIASES:
            new_cat = CATEGORY_ALIASES[cat]
            validated[col] = new_cat
            warnings[col] = f"Normalized '{cat}' → '{new_cat}'"
            continue

        validated[col] = cat

    return validated, warnings


# =====================================================================
# CLEAN-DF BUILDER
# =====================================================================

def build_clean_df(df, classification, drop_junk=True, keep_only=None):
    """Turn classified columns into a clean DataFrame with standardized names.
    
    ⭐ FIX: Prevents duplicate columns when both raw and standardized names exist.
    """
    def is_junk(cat):
        if cat in JUNK_CATEGORIES:
            return True
        if isinstance(cat, str) and cat.startswith("Constant"):
            return True
        return False

    columns_to_keep = {}
    seen_std = {}
    dup_counts = {}

    # 1. Standardize and deduplicate classified columns
    for original_col, category in classification.items():
        if original_col not in df.columns:
            continue
        if drop_junk and is_junk(category):
            continue
        if keep_only is not None and category not in keep_only:
            continue

        new_name = STD.get(category)
        if new_name is None:
            new_name = str(category).lower().replace(" ", "_").replace("/", "_")

        if new_name in {"date", "weight"}:
            if new_name in seen_std:
                continue
            seen_std[new_name] = True

        if new_name in columns_to_keep.values():
            dup_counts[new_name] = dup_counts.get(new_name, 1) + 1
            new_name = f"{new_name}_{dup_counts[new_name]}"

        columns_to_keep[original_col] = new_name

    # 2. Preserve all other columns (even if not classified), unless they're placeholders
    # ⭐ FIX: Skip columns whose name matches an already-renamed standardized name
    already_renamed = set(columns_to_keep.keys())
    already_new_names_lower = {v.lower() for v in columns_to_keep.values()}

    for col in df.columns:
        if col in already_renamed:
            continue  # already handled
        if str(col).startswith("__col_"):
            continue  # placeholder
        # Skip if this is likely a raw version of an already-renamed column
        col_lower = str(col).lower().strip().replace(" ", "_")
        if col_lower in already_new_names_lower:
            continue
        columns_to_keep[col] = col

    if not columns_to_keep:
        return pd.DataFrame()

    # 3. Build the output DataFrame
    clean = df[list(columns_to_keep.keys())].copy()
    clean.columns = list(columns_to_keep.values())

    # 4. Remove any accidental duplicate column names (keep first occurrence)
    if clean.columns.duplicated().any():
        clean = clean.loc[:, ~clean.columns.duplicated()]

    # 5. Standardize types for key columns
    numeric_cols = {"weight", "awf_iwf", "price", "shares", "market_cap",
                    "return", "rank", "gv_key", "stock_key", "perm_id"}

    for col in clean.columns:
        col_data = clean[col]
        if isinstance(col_data, pd.DataFrame):
            col_data = col_data.iloc[:, 0]

        base = col.split("_")[0] if "_" in col else col
        if col in numeric_cols or base in numeric_cols:
            clean[col] = pd.to_numeric(col_data, errors="coerce")
        elif col == "date" or col.startswith("date"):
            clean[col] = _parse_date(col_data)
        elif col_data.dtype == object:
            col_data = col_data.astype(str).str.strip()
            clean[col] = col_data.replace(
                {"": pd.NA, "nan": pd.NA, "None": pd.NA, "NaN": pd.NA})

    # 6. Drop fully empty rows
    clean = clean.dropna(how="all").reset_index(drop=True)
    return clean

# =====================================================================
# AI PIPELINE
# =====================================================================

def main_ai(filepath, api_url, api_headers, system_prompt,
            header_row_override=None, start_col_override=None,
            debug=True, save_json=False, output_path=None):
    import requests
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    try:
        df_dict = read_any_file(filepath, header_row_override, start_col_override)
    except Exception as e:
        print(f"Failed to read: {e}")
        return {}
    if not isinstance(df_dict, dict):
        df_dict = {"Sheet1": df_dict}

    output = {}

    for sheet, df in df_dict.items():
        if debug:
            print(f"\n{'='*70}\nSheet: {sheet}\n{'='*70}")
        if df is None or df.empty:
            output[sheet] = {"classification": {}, "diagnostics": {}, "warnings": {}}
            continue

        diagnostics = {}
        pre_classified = {}
        needs_ai = {}

        for i, col in enumerate(df.columns):
            col_str = str(col).strip()
            if (not col_str or col_str.lower() in {"nan", "none"} or
                col_str.startswith("Unnamed") or col_str.startswith("col_")):
                col_str = f"__col_{i}__"
            col_data = df[col]
            if isinstance(col_data, pd.DataFrame):
                col_data = col_data.iloc[:, 0]
            diag = analyze_column(col_data)
            if diag["fill_ratio"] == 0:
                continue
            diagnostics[col_str] = diag
            pre = pre_classify(col_str, diag)
            if pre:
                pre_classified[col_str] = pre
            else:
                needs_ai[col_str] = diag

        if debug:
            print(f"\nDiagnostics: {len(diagnostics)} columns analyzed")
            print(f"   Pre-classified: {len(pre_classified)}")
            print(f"   Sent to AI:     {len(needs_ai)}")

        ai_classification = {}
        if needs_ai:
            lines = [
                f"- {col!r}\n"
                f"   dtype: {diag['dtype_hint']}\n"
                f"   fill_ratio: {diag['fill_ratio']}\n"
                f"   unique_values: {diag['unique_count']}\n"
                f"   samples: {diag['samples']}\n"
                for col, diag in needs_ai.items()
            ]
            user_msg = (
                "Classify each column below.\n"
                'Reply ONLY with JSON: {"col": "Category"}\n\n'
                + "\n".join(lines)
            )

            payload = {
                "messages": [
                    {"role": "system", "content": str(system_prompt)},
                    {"role": "user",   "content": str(user_msg)},
                ],
            }

            if debug:
                print(f"\nCalling AI with {len(needs_ai)} columns...")

            reply = ""
            try:
                r = requests.post(api_url, headers=api_headers, json=payload,
                                  timeout=180, verify=False)
                if r.status_code != 200:
                    print(f"HTTP {r.status_code}: {r.text[:400]}")
                else:
                    reply = r.json()["choices"][0]["message"]["content"]
                    if isinstance(reply, list):
                        reply = "".join(x.get("text", "") for x in reply
                                        if isinstance(x, dict))
                    cleaned = reply.strip().strip("`").strip()
                    if cleaned.startswith("```"):
                        cleaned = cleaned.split("```")[1]
                        if cleaned.startswith("json"):
                            cleaned = cleaned[4:]
                        cleaned = cleaned.strip()
                    ai_classification = json.loads(cleaned)
                    if debug:
                        print(f"Parsed {len(ai_classification)} classifications")
            except json.JSONDecodeError as e:
                print(f"JSON parse failed: {e}")
                print(f"   Raw: {reply[:300]}")
            except Exception as e:
                print(f"AI error: {e}")

        combined = {**pre_classified, **ai_classification}
        validated, warnings = validate_classification(df, combined, diagnostics)

        output[sheet] = {
            "classification": validated,
            "diagnostics": {k: {kk: vv for kk, vv in v.items() if kk != "samples"}
                            for k, v in diagnostics.items()},
            "warnings": warnings,
        }

        if debug:
            print(f"\nFinal ({len(validated)} cols):")
            for col, cat in list(validated.items())[:30]:
                w = f"  [{warnings[col]}]" if col in warnings else ""
                print(f"   {col:40s} -> {cat}{w}")
            if len(validated) > 30:
                print(f"   ... +{len(validated) - 30} more")

    if save_json:
        if output_path is None:
            base, _ = os.path.splitext(filepath)
            output_path = f"{base}_ai_classified.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(_sanitize(output), f, indent=2)
        if debug:
            print(f"\nSaved: {output_path}")

    return output


# =====================================================================
# PROCESS-FILE ENTRY POINTS
# =====================================================================

def process_file(filepath, api_url, api_headers, system_prompt,
                 header_row_override=None, start_col_override=None,
                 save_csv=False, debug=False, output_folder=None):
    """End-to-end AI pipeline for a single file (no block splitting)."""
    result = main_ai(
        filepath, api_url, api_headers, system_prompt,
        header_row_override=header_row_override,
        start_col_override=start_col_override,
        debug=debug, save_json=False,
    )
    if not result:
        return pd.DataFrame(), {}, {}

    dfs = read_any_file(filepath,
                        header_row_override=header_row_override,
                        start_col_override=start_col_override)
    if not isinstance(dfs, dict):
        dfs = {"Sheet1": dfs}

    all_clean = []
    all_classifications = {}
    all_warnings = {}

    for sheet, sheet_result in result.items():
        raw_df = dfs.get(sheet)
        if raw_df is None or raw_df.empty:
            continue

        classifications = sheet_result.get("classification", {})
        warnings = sheet_result.get("warnings", {})

        renamed_df = raw_df.copy()
        new_cols = []
        for i, col in enumerate(raw_df.columns):
            col_str = str(col).strip()
            if (not col_str or col_str.lower() in {"nan", "none", "null"}
                    or col_str.startswith("Unnamed") or col_str.startswith("col_")):
                new_cols.append(f"__col_{i}__")
            else:
                new_cols.append(col_str)
        renamed_df.columns = new_cols

        try:
            clean = build_clean_df(renamed_df, classifications)
        except Exception as e:
            if debug:
                print(f"   [Sheet {sheet}] build_clean_df error: {e}")
            clean = renamed_df

        if clean.empty:
            clean = renamed_df

        clean["__source_sheet__"] = sheet
        all_clean.append(clean)
        all_classifications[sheet] = classifications
        all_warnings[sheet] = warnings

    final_df = pd.concat(all_clean, ignore_index=True) if all_clean else pd.DataFrame()

    print(f"\n✅ Processed {os.path.basename(filepath)}")
    print(f"   Sheets:  {len(all_classifications)}")
    print(f"   Rows:    {len(final_df)}")
    if not final_df.empty:
        print(f"   Columns: {list(final_df.columns)}")

    if save_csv and not final_df.empty:
        base = os.path.splitext(os.path.basename(filepath))[0]
        if output_folder:
            os.makedirs(output_folder, exist_ok=True)
            csv_path = os.path.join(output_folder, f"{base}_clean.csv")
        else:
            csv_path = filepath.rsplit(".", 1)[0] + "_clean.csv"
        final_df.to_csv(csv_path, index=False)
        print(f"   Saved: {csv_path}")

    return final_df, all_classifications, all_warnings


# =====================================================================
# VALIDATORS
# =====================================================================

def validate_weights(df, weight_col="weight"):
    if weight_col not in df.columns:
        return "no_weight_column"
    series = pd.to_numeric(df[weight_col], errors="coerce").dropna()
    if series.empty:
        return "empty_weight_column"
    total = series.sum()
    if 0.99 <= total <= 1.01:
        return "weight_normalized"
    elif 99 <= total <= 101:
        return "weight_percentage"
    elif (series == 1.0).mean() > 0.8:
        return "likely_AWF_or_IWF"
    else:
        return "unknown_weight_type"


def validate_identifiers(df):
    issues = {}
    if "isin" in df.columns:
        bad = df[~df["isin"].astype(str).str.upper().str.match(
            r"^[A-Z]{2}[A-Z0-9]{9}\d$", na=False)]
        if not bad.empty:
            issues["isin_malformed"] = len(bad)
    if "cusip" in df.columns:
        bad = df[~df["cusip"].astype(str).str.upper().str.match(
            r"^[A-Z0-9]{9}$", na=False)]
        if not bad.empty:
            issues["cusip_malformed"] = len(bad)
    if "sedol" in df.columns:
        bad = df[~df["sedol"].astype(str).str.upper().str.match(
            r"^[A-Z0-9]{7}$", na=False)]
        if not bad.empty:
            issues["sedol_malformed"] = len(bad)
    return issues


def run_all_validators(df):
    return {
        "weight_type":       validate_weights(df),
        "identifier_issues": validate_identifiers(df),
        "row_count":         len(df),
        "column_count":      len(df.columns),
        "columns":           list(df.columns),
    }


# =====================================================================
# RULE-BASED-ONLY PIPELINE
# =====================================================================

def main(filepath, header_row_override=None, start_col_override=None,
         debug=True, save_json=False, output_path=None):
    """Rule-based pipeline — no AI required."""
    try:
        df_dict = read_any_file(filepath, header_row_override, start_col_override)
    except Exception as e:
        print(f"Failed to read: {e}")
        return {}

    if not isinstance(df_dict, dict):
        df_dict = {"Sheet1": df_dict}

    output = {}
    for sheet, df in df_dict.items():
        if debug:
            print(f"\n=== {sheet} ===")
            if df is None or df.empty:
                print("(empty)")
        if df is None or df.empty:
            output[sheet] = {}
            continue
        output[sheet] = classify_dataframe_columns(df)
        if debug:
            print(json.dumps(output[sheet], indent=2))

    if save_json:
        if output_path is None:
            base, _ = os.path.splitext(filepath)
            output_path = f"{base}_classified.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2)
    return output


def display_results(clean_df, classifications, warnings, max_warnings=15):
    """Pretty-print the results of process_file()."""
    print("\n" + "="*60)
    print("📊 CLEAN DATAFRAME")
    print("="*60)
    if clean_df.empty:
        print("(empty)")
    else:
        print(clean_df.head(10))
        print(f"\nShape:   {clean_df.shape}")
        print(f"Columns: {list(clean_df.columns)}")

    if any(warnings.values()):
        print("\n" + "="*60)
        print("⚠️  WARNINGS")
        print("="*60)
        for sheet, sheet_warnings in warnings.items():
            if sheet_warnings:
                print(f"\n{sheet}:")
                for col, msg in list(sheet_warnings.items())[:max_warnings]:
                    print(f"   {col:40s} → {msg}")

    if not clean_df.empty:
        print("\n" + "="*60)
        print("🔍 VALIDATION")
        print("="*60)
        v = run_all_validators(clean_df)
        print(f"Weight type:        {v['weight_type']}")
        print(f"Identifier issues:  {v['identifier_issues']}")
        print(f"Row count:          {v['row_count']}")
        print(f"Columns:            {v['columns']}")


def process_and_show(filepath, api_url, api_headers, system_prompt,
                     header_row_override=None, start_col_override=None,
                     save_csv=False, debug=False, max_warnings=15,
                     output_folder=None):
    """Full pipeline + pretty display in one call."""
    clean_df, classifications, warnings = process_file(
        filepath, api_url, api_headers, system_prompt,
        header_row_override=header_row_override,
        start_col_override=start_col_override,
        save_csv=save_csv, debug=debug, output_folder=output_folder,
    )
    display_results(clean_df, classifications, warnings, max_warnings)
    return clean_df, classifications, warnings


# =====================================================================
# UNIVERSAL MULTI-INDEX BLOCK DETECTION & SPLITTING
# =====================================================================
def detect_index_blocks(
        df,
        min_index_width=5,
        min_index_height=3,
        require_repeated_identifier=True,
        debug=False):
    """
    Detect index blocks in a DataFrame.

    Strategy:
    - Split horizontally only when there's a blank/divider column AND
      the resulting blocks each contain an identifier column
      (Symbol/Ticker/ISIN/CUSIP/SEDOL/Name/etc.)
    - Split vertically only when there's a fully-blank row separating
      substantial data blocks

    Returns list of (top, bottom, left, right, name).
    """
    if df is None or df.empty:
        return [(0, 0, 0, 0, "Block_1_1")]

    n_rows, n_cols = df.shape

    # ---- Identify blank/divider columns ----
    def is_blank_col(c):
        col = df.iloc[:, c]
        return all(pd.isna(v) or str(v).strip() == "" for v in col)

    def is_divider_col(c):
        col = df.iloc[:, c]
        non_null_vals = [str(v).strip().lower() for v in col
                         if pd.notna(v) and str(v).strip() != ""]
        if not non_null_vals:
            return True  # fully blank counts as divider
        # All non-null values are dividers?
        return all(v in DIVIDER_CHARS for v in non_null_vals)

    # Find candidate split points (column-wise)
    col_split_points = [0]
    for c in range(n_cols):
        if is_blank_col(c):
            col_split_points.append(c + 1)
    if col_split_points[-1] != n_cols:
        col_split_points.append(n_cols)
    col_split_points = sorted(set(col_split_points))

    # Build candidate horizontal blocks
    h_blocks = []
    for i in range(len(col_split_points) - 1):
        c0, c1 = col_split_points[i], col_split_points[i + 1]
        width = c1 - c0
        # Skip narrow slices (probably dividers themselves)
        if width < min_index_width:
            continue
        h_blocks.append((c0, c1))

    # If splitting into multiple blocks, require each to have an identifier column
    if require_repeated_identifier and len(h_blocks) > 1:
        identifier_keywords = ["symbol", "ticker", "cusip", "isin",
                               "sedol", "name", "company"]

        def has_identifier(c0, c1):
            for c in range(c0, c1):
                for r in range(min(5, n_rows)):
                    val = df.iloc[r, c]
                    if pd.notna(val):
                        s = str(val).strip().lower()
                        for kw in identifier_keywords:
                            if s == kw or s.startswith(kw + " ") or s.startswith(kw + "_"):
                                return True
            return False

        # Only keep blocks that contain an identifier
        h_blocks = [(c0, c1) for c0, c1 in h_blocks if has_identifier(c0, c1)]

        # If filtering removed everything, fall back to single block
        if not h_blocks:
            h_blocks = [(0, n_cols)]

    # If we ended up with 0 or 1 block, treat as single
    if len(h_blocks) <= 1:
        h_blocks = [(0, n_cols)]

    # ---- For each horizontal block, find vertical sub-blocks ----
    blocks = []
    for h_idx, (c0, c1) in enumerate(h_blocks):
        def is_blank_row(r):
            row = df.iloc[r, c0:c1]
            return all(pd.isna(v) or str(v).strip() == "" for v in row)

        row_split_points = [0]
        for r in range(n_rows):
            if is_blank_row(r):
                row_split_points.append(r + 1)
        if row_split_points[-1] != n_rows:
            row_split_points.append(n_rows)
        row_split_points = sorted(set(row_split_points))

        v_blocks = []
        for j in range(len(row_split_points) - 1):
            r0, r1 = row_split_points[j], row_split_points[j + 1]
            if r1 - r0 < min_index_height:
                continue
            v_blocks.append((r0, r1))

        if not v_blocks:
            v_blocks = [(0, n_rows)]

        for v_idx, (r0, r1) in enumerate(v_blocks):
            block = df.iloc[r0:r1, c0:c1]
            if block.dropna(how="all").empty or block.dropna(axis=1, how="all").empty:
                continue
            blocks.append((r0, r1, c0, c1, f"Block_{h_idx+1}_{v_idx+1}"))

    if not blocks:
        blocks = [(0, n_rows, 0, n_cols, "Block_1_1")]

    if debug:
        print(f"Detected {len(blocks)} block(s):")
        for top, bottom, left, right, name in blocks:
            print(f"  {name}: rows {top}-{bottom}, cols {left}-{right}")

    return blocks


def split_dataframe_by_indices(df, blocks=None):
    """Given block definitions, return dict {block_name: sub_df}."""
    if blocks is None:
        blocks = detect_index_blocks(df)
    result = {}
    for top, bottom, left, right, name in blocks:
        sub = df.iloc[top:bottom, left:right].copy()
        sub = sub.dropna(axis=1, how="all").dropna(how="all").reset_index(drop=True)
        if not sub.empty and len(sub.columns) >= 2 and len(sub) >= 2:
            result[name] = sub
    return result


def diagnose_file_structure(filepath):
    """Analyze a file's structure. Returns dict of per-sheet diagnostics."""
    diagnostics = {
        "filepath": filepath,
        "filename": os.path.basename(filepath),
        "sheets": {},
    }

    try:
        dfs = read_any_file(filepath)
    except Exception as e:
        diagnostics["error"] = str(e)
        return diagnostics

    if not isinstance(dfs, dict):
        dfs = {"Sheet1": dfs}

    for sheet_name, df in dfs.items():
        if df is None or df.empty:
            diagnostics["sheets"][sheet_name] = {
                "columns": 0, "rows": 0, "blocks": [], "num_indices": 0,
                "notes": "empty",
            }
            continue

        blocks = detect_index_blocks(df)
        diagnostics["sheets"][sheet_name] = {
            "columns": len(df.columns),
            "rows": len(df),
            "blocks": [
                {"name": name,
                 "start_row": top, "end_row": bottom,
                 "start_col": left, "end_col": right,
                 "width": right - left,
                 "height": bottom - top}
                for top, bottom, left, right, name in blocks
            ],
            "num_indices": len(blocks),
            "notes": ("single index" if len(blocks) == 1
                      else f"{len(blocks)} indices detected"),
        }
    return diagnostics


def print_file_diagnostics(diagnostics):
    """Pretty-print output of diagnose_file_structure()."""
    print(f"\n📄 {diagnostics['filename']}")
    if "error" in diagnostics:
        print(f"   ❌ Error: {diagnostics['error']}")
        return
    for sheet_name, info in diagnostics["sheets"].items():
        print(f"   Sheet: {sheet_name}")
        print(f"      Rows: {info['rows']}, Cols: {info['columns']}")
        print(f"      Indices detected: {info['num_indices']} — {info['notes']}")
        for block in info["blocks"]:
            print(f"         • {block['name']}: "
                  f"rows {block['start_row']}-{block['end_row']} "
                  f"cols {block['start_col']}-{block['end_col']} "
                  f"({block['height']}×{block['width']})")


def process_file_multi_index(filepath, api_url, api_headers, system_prompt,
                             save_csv=False, debug=False, use_ai=False,
                             header_row_override=None, start_col_override=None):
    """
    Processes a file with multi-index splitting.
    Returns (results_dict, diagnostics).
    results_dict = {block_key: (clean_df, classifications, warnings)}
    """
    dfs = read_any_file(filepath,
                        header_row_override=header_row_override,
                        start_col_override=start_col_override)
    if not isinstance(dfs, dict):
        dfs = {"Sheet1": dfs}

    all_results = {}

    for sheet_name, df in dfs.items():
        if df is None or df.empty:
            if debug:
                print(f"   [Sheet {sheet_name}] empty, skipping")
            continue

        blocks = detect_index_blocks(df)
        if not blocks:
            blocks = [(0, len(df), 0, len(df.columns), "Block_1_1")]

        # ---- Single block ----
        if len(blocks) == 1:
            top, bottom, left, right, block_name = blocks[0]
            try:
                if use_ai:
                    ai_result = main_ai(filepath, api_url, api_headers, system_prompt,
                                        debug=debug, save_json=False)
                    sheet_result = ai_result.get(sheet_name, {})
                    classifications = sheet_result.get("classification", {})
                    warnings = sheet_result.get("warnings", {})
                else:
                    classifications = classify_dataframe_columns(df)
                    warnings = {}
            except Exception as e:
                if debug:
                    print(f"   [Sheet {sheet_name}] classification error: {e}")
                classifications = {}
                warnings = {}

            renamed_df = df.copy()
            new_cols = []
            for i, col in enumerate(df.columns):
                col_str = str(col).strip()
                if (not col_str or col_str.lower() in {"nan", "none", "null"} or
                    col_str.startswith("Unnamed") or col_str.startswith("col_")):
                    new_cols.append(f"__col_{i}__")
                else:
                    new_cols.append(col_str)
            renamed_df.columns = new_cols

            try:
                clean = build_clean_df(renamed_df, classifications)
            except Exception as e:
                if debug:
                    print(f"   [Sheet {sheet_name}] build_clean_df error: {e}")
                clean = renamed_df

            if clean.empty:
                clean = renamed_df

            clean["__source_sheet__"] = sheet_name
            clean["__source_block__"] = block_name
            key = f"{sheet_name}__{block_name}"
            all_results[key] = (clean, classifications, warnings)
            continue

        # ---- Multi-block ----
        sub_dfs = split_dataframe_by_indices(df, blocks)
        for block_name, sub_df in sub_dfs.items():
            if debug:
                print(f"   [Block] {sheet_name} / {block_name} "
                      f"({sub_df.shape[0]} rows, {sub_df.shape[1]} cols)")

            try:
                classifications = classify_dataframe_columns(sub_df)
            except Exception as e:
                if debug:
                    print(f"      classification error: {e}")
                classifications = {}

            renamed_sub = sub_df.copy()
            new_cols = []
            for i, col in enumerate(sub_df.columns):
                col_str = str(col).strip()
                if (not col_str or col_str.lower() in {"nan", "none", "null"} or
                    col_str.startswith("Unnamed") or col_str.startswith("col_")):
                    new_cols.append(f"__col_{i}__")
                else:
                    new_cols.append(col_str)
            renamed_sub.columns = new_cols

            try:
                clean = build_clean_df(renamed_sub, classifications)
            except Exception as e:
                if debug:
                    print(f"      build_clean_df error: {e}")
                clean = renamed_sub

            if clean.empty:
                clean = renamed_sub

            clean["__source_sheet__"] = sheet_name
            clean["__source_block__"] = block_name
            key = f"{sheet_name}__{block_name}"
            all_results[key] = (clean, classifications, {})

    return all_results, diagnose_file_structure(filepath)

# =====================================================================
# PRODUCTION UTILITIES (add-on module)
# =====================================================================

# ---------------------------------------------------------------------
# UNIVERSAL COLUMN ORDER
# ---------------------------------------------------------------------

DESIRED_ORDER = [
    # =================================================================
    # SECTION 1: INDEX METADATA
    # =================================================================
    "index_code",
    "index_name",
    "date",
    "effective_date",
    "as_of_date",
    "rebalance_date",
    "trade_date",

    # =================================================================
    # SECTION 2: SECURITY IDENTIFIERS
    # =================================================================
    "company_name",
    "issuer_name",
    "security_name",

    "ric",
    "bloomberg_ticker",
    "ticker",
    "symbol",

    "cusip",
    "isin",
    "sedol",

    "mic",
    "exchange",

    # =================================================================
    # SECTION 3: NUMERIC INTERNAL IDS
    # =================================================================
    "gv_key",
    "stock_key",
    "perm_id",
    "org_id",
    "sp_id",
    "sp_global_bmi_id",
    "factset_id",
    "fmr_id",

    # =================================================================
    # SECTION 4: LOCATION / CLASSIFICATION
    # =================================================================
    "country",
    "country_of_domicile",
    "country_of_exchange",
    "currency",
    "trade_currency",

    "gics",
    "gics_code",
    "gics_sector",
    "gics_industry",
    "gics_sub_industry",
    "sector",
    "industry",
    "industry_group",

    # =================================================================
    # SECTION 5: PRICING
    # =================================================================
    "price",
    "local_price",
    "closing_price",
    "adjusted_price",
    "px_close",
    "fx_rate",
    "price_lot",

    # =================================================================
    # SECTION 6: SHARES
    # =================================================================
    "shares",
    "shares_outstanding",
    "total_shares",
    "float_shares",
    "index_shares",
    "univ_shares",

    # =================================================================
    # SECTION 7: MARKET CAP
    # =================================================================
    "market_cap",
    "float_market_cap",
    "free_float_mcap",
    "index_market_cap",

    # =================================================================
    # SECTION 8: WEIGHTS & FACTORS
    # =================================================================
    "iwf",
    "awf",
    "awf_iwf",
    "float_factor",
    "weight",
    "current_weight",
    "final_weight",
    "final_index_weight",
    "recon_weight",
    "reconstitution_weight",
    "portfolio_weight",
    "fund_weight",
    "max_weight_possible",
    "sum_weight_above_cap",
    "sum_non_violators",
    "screen",
    "scalar",
    "model_exp",
    "target_size_exp",
    "allocation_needed",
    "start_sweep_wgt",
    "end_sweep_wgt",

    # =================================================================
    # SECTION 9: RETURNS & PERFORMANCE
    # =================================================================
    "return",
    "total_return",
    "return_1m",
    "return_3m",
    "return_6m",
    "return_ytd",
    "return_1y",
    "pct_change",
    "chg",

    # =================================================================
    # SECTION 10: RANKING & FILTERING
    # =================================================================
    "rank",
    "position",
    "quintile",
    "decile",

    # =================================================================
    # SECTION 11: CORPORATE ACTIONS
    # =================================================================
    "ca",
    "ca_flag",
    "corporate_action",
    "reconstitution_flag",
    "terms",

    # =================================================================
    # SECTION 12: QA / VALIDATION
    # =================================================================
    "weight_check",
    "awf_check",
    "index_shares_check",
    "index_market_cap_check",
    "sum_check",
    "chksum",
    "weight_over_max",
    "check",

    # =================================================================
    # SECTION 13: META (always last — pipeline-added)
    # =================================================================
    "__source_sheet__",
    "__source_block__",
]

def reorder_columns(df, desired_order=None):
    """
    Ensure all `desired_order` columns exist (filling with NA if missing),
    put them first in the specified order, then keep any extras at the end.

    Optimized: adds all missing columns in ONE concat operation,
    then defragments with .copy() — no pandas fragmentation warnings.
    """
    if desired_order is None:
        desired_order = DESIRED_ORDER
    if df is None or df.empty:
        return df

    # Find missing columns
    missing = [c for c in desired_order if c not in df.columns]

    # Add them all in one concat (no fragmentation)
    if missing:
        na_frame = pd.DataFrame(
            {c: pd.NA for c in missing},
            index=df.index,
        )
        df = pd.concat([df, na_frame], axis=1)

    # Reorder: DESIRED_ORDER first, then extras
    ordered = [c for c in desired_order if c in df.columns]
    extras  = [c for c in df.columns if c not in desired_order]

    # .copy() defragments the DataFrame
    return df[ordered + extras].copy()

# ---------------------------------------------------------------------
# HISTORY ARCHIVE (for continuous AI learning)
# ---------------------------------------------------------------------

def save_history_snapshot(history_folder, csv_path=None, txt_path=None,
                          json_path=None, source_file=None):
    """
    Copy processed files into a history folder for future retraining/audit.
    All files are optional; only existing ones will be copied.
    """
    if not history_folder:
        return
    os.makedirs(history_folder, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    for src in [source_file, csv_path, txt_path, json_path]:
        if src and os.path.exists(src):
            base = os.path.basename(src)
            dst = os.path.join(history_folder, f"{ts}__{base}")
            try:
                shutil.copy2(src, dst)
                logger.info(f"Archived to history: {dst}")
            except Exception as e:
                logger.warning(f"History archive failed for {src}: {e}")


def save_ai_json(classifications, output_folder, base_name, block_key):
    """
    Save AI classifications for a block as JSON.
    Useful for retraining or auditing.
    """
    safe_key = block_key.replace(" ", "_").replace("/", "_")
    json_path = os.path.join(output_folder, f"{base_name}__{safe_key}_ai.json")
    try:
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(_sanitize(classifications), f, indent=2, default=str)
        return json_path
    except Exception as e:
        logger.warning(f"AI JSON save failed: {e}")
        return None


# ---------------------------------------------------------------------
# FLAGGED-BLOCKS LOG
# ---------------------------------------------------------------------

def log_flagged_block(output_folder, filename, block_key, reason=""):
    """
    Append flagged block information to a log for later review.
    Creates 'flagged_blocks.txt' in the output folder.
    """
    if not output_folder:
        return
    os.makedirs(output_folder, exist_ok=True)
    log_path = os.path.join(output_folder, "flagged_blocks.txt")
    entry = f"[{datetime.now().isoformat()}] {filename} [{block_key}] {reason}\n"
    try:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(entry)
    except Exception as e:
        logger.warning(f"Flag log failed: {e}")


def read_flagged_blocks(output_folder):
    """Return the contents of flagged_blocks.txt, or empty string if none."""
    log_path = os.path.join(output_folder, "flagged_blocks.txt")
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def clear_flagged_blocks(output_folder):
    """Delete the flagged_blocks.txt log."""
    log_path = os.path.join(output_folder, "flagged_blocks.txt")
    if os.path.exists(log_path):
        try:
            os.remove(log_path)
            return True
        except Exception as e:
            logger.warning(f"Failed to clear flag log: {e}")
    return False


# ---------------------------------------------------------------------
# UNIFIED SAVE-BLOCK HELPER (one-stop function)
# ---------------------------------------------------------------------

def save_block_outputs(clean_df, classifications, filename, block_key,
                       output_folder, history_folder=None,
                       date_cols=None, weight_cols=None,
                       enforce_column_order=True,
                       keep_only=None,
                       save_json=False,
                       identifier_priority=None):
    """
    Save block outputs (CSV + TXT + optional AI JSON).
    Strict minimal output: [index_code, dates, identifiers by priority, weight]

    ⭐ FIX v3: Merges duplicate raw+standardized columns before filtering.
    """
    if clean_df is None or clean_df.empty:
        print(f"   ⚠️ save_block_outputs: clean_df is empty!")
        return {}

    base = os.path.splitext(filename)[0]
    safe_key = block_key.replace(" ", "_").replace("/", "_")

    # ⭐ STEP 1: MERGE DUPLICATE COLUMNS (raw + standardized)
    # e.g. if both "ISIN" and "isin" exist, keep data from whichever has values
    df_work = clean_df.copy()

    def normalize_name(col):
        """Convert 'COMPANY NAME' → 'company_name'"""
        return str(col).strip().lower().replace(" ", "_").replace("/", "_")

    # Group columns by their normalized name
    from collections import defaultdict
    name_groups = defaultdict(list)
    for col in df_work.columns:
        name_groups[normalize_name(col)].append(col)

    # For each group with duplicates, merge them
    merged = pd.DataFrame(index=df_work.index)
    for norm_name, cols in name_groups.items():
        if len(cols) == 1:
            # Only one — use as-is with normalized name
            merged[norm_name] = df_work[cols[0]]
        else:
            # Multiple — combine, preferring non-null values
            combined = df_work[cols[0]]
            for other_col in cols[1:]:
                combined = combined.combine_first(df_work[other_col])
            merged[norm_name] = combined
            print(f"   🔀 Merged duplicates: {cols} → '{norm_name}'")

    df_work = merged

    # ⭐ STEP 2: CAPTURE COLUMNS WITH ACTUAL DATA (non-empty)
    non_empty_cols = [c for c in df_work.columns if df_work[c].notna().any()]
    original_col_set = set(non_empty_cols)  # only cols with data

    print(f"   📊 After merge: {len(df_work.columns)} unique columns, "
          f"{len(non_empty_cols)} with actual data")

    # ⭐ STEP 3: STRICT MINIMAL OUTPUT (identifier_priority mode)
    if identifier_priority:
        final_cols = []

        # 1. index_code first
        if "index_code" in original_col_set:
            final_cols.append("index_code")

        # 2. Date columns near the front
        date_variants = ["date", "effective_date", "trade_date",
                         "as_of_date", "rebalance_date"]
        for dv in date_variants:
            if dv in original_col_set and dv not in final_cols:
                final_cols.append(dv)

        # 3. Identifiers in priority order
        for id_col in identifier_priority:
            if id_col in original_col_set and id_col not in final_cols:
                final_cols.append(id_col)

        # 4. Weight at the end
        weight_variants = ["weight", "current_weight", "final_weight",
                           "final_index_weight", "recon_weight",
                           "portfolio_weight", "fund_weight",
                           "iwf", "awf"]
        for wv in weight_variants:
            if wv in original_col_set and wv not in final_cols:
                final_cols.append(wv)

        if final_cols:
            df_work = df_work[final_cols].copy()
            print(f"   ✅ Filtered to {len(final_cols)} priority columns: {final_cols}")
        else:
            # No priority match — keep only non-empty original columns
            df_work = df_work[non_empty_cols].copy()
            print(f"   ⚠️ No priority match — kept {len(non_empty_cols)} non-empty cols")

    # ⭐ STEP 4: KEEP_ONLY mode
    elif keep_only:
        keep_cols = [c for c in keep_only if c in original_col_set]
        if keep_cols:
            df_work = df_work[keep_cols].copy()

    # ⭐ STEP 5: FULL DESIRED_ORDER mode
    elif enforce_column_order:
        df_work = reorder_columns(df_work)

    # ⭐ STEP 6: Save CSV (retry-safe)
    csv_path = os.path.join(output_folder, f"{base}__{safe_key}.csv")
    try:
        df_work.to_csv(csv_path, index=False)
        print(f"   💾 Saved: {os.path.basename(csv_path)} "
              f"({df_work.shape[0]} rows × {df_work.shape[1]} cols)")
    except PermissionError:
        ts = datetime.now().strftime("%H%M%S")
        csv_path = os.path.join(output_folder, f"{base}__{safe_key}__{ts}.csv")
        try:
            df_work.to_csv(csv_path, index=False)
            print(f"   ⚠️ Locked, saved as: {os.path.basename(csv_path)}")
        except Exception as e:
            print(f"   ❌ CSV save failed: {e}")
            return {}

    # Auto-detect date/weight columns from FINAL cols
    if date_cols is None:
        date_cols = [c for c in df_work.columns
                     if any(k in str(c).lower() for k in
                            ["date", "eff_dt", "as_of", "asof"])]
    if weight_cols is None:
        weight_cols = [c for c in df_work.columns
                       if any(k in str(c).lower() for k in
                              ["weight", "wgt", "idxwgt", "iwf", "awf"])]

    # Identifiers in final output
    ID_SET = {"isin", "cusip", "sedol", "ticker",
              "ric", "mic", "bloomberg_ticker",
              "gv_key", "stock_key", "perm_id", "org_id",
              "sp_id", "sp_global_bmi_id", "factset_id", "fmr_id"}

    if identifier_priority:
        identifiers_present = [c for c in identifier_priority
                               if c in df_work.columns]
    else:
        identifiers_present = [c for c in df_work.columns
                               if str(c).lower() in ID_SET]

    ordinals = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth",
                "Seventh", "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth"]

    # Save TXT
    txt_path = os.path.join(output_folder, f"{base}__{safe_key}_info.txt")
    try:
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\nINDEX INFO\n" + "=" * 60 + "\n\n")
            f.write(f"Source file:      {filename}\n")
            f.write(f"Block:            {block_key}\n")
            f.write(f"Timestamp:        {datetime.now().isoformat()}\n")
            f.write(f"Row count:        {len(df_work)}\n")
            f.write(f"Column count:     {len(df_work.columns)}\n\n")

            if "index_code" in df_work.columns:
                sample_codes = df_work["index_code"].dropna().astype(str).unique()[:5]
                if len(sample_codes) > 0:
                    f.write(f"Index Code(s):    {', '.join(sample_codes)}\n\n")

            if identifiers_present:
                f.write("Identifiers (by priority):\n")
                for i, id_col in enumerate(identifiers_present):
                    label = ordinals[i] if i < len(ordinals) else f"{i+1}th"
                    f.write(f"  {label + ' identifier:':<22} {id_col}\n")
                f.write("\n")
            else:
                f.write("Identifiers:      (none present)\n\n")

            if weight_cols:
                f.write(f"Weight column:    {', '.join(weight_cols)}\n")
            else:
                f.write("Weight column:    ⚠️ MISSING\n")

            if date_cols:
                f.write(f"Date column(s):   {', '.join(date_cols)}\n")

            f.write("\nColumns in this file (final CSV order):\n")
            for i, col in enumerate(df_work.columns, 1):
                f.write(f"  {i:>3}. {col}\n")

            missing_notes = []
            if "index_code" not in df_work.columns:
                missing_notes.append("• No Index Code column in source data")
            if not identifiers_present:
                missing_notes.append("• No standard identifier columns detected")
            if not weight_cols:
                missing_notes.append("• No weight column detected")

            if missing_notes:
                f.write("\n" + "-" * 60 + "\n")
                f.write("⚠️  NOTES:\n")
                for note in missing_notes:
                    f.write(f"  {note}\n")
    except Exception as e:
        logger.warning(f"TXT save failed: {e}")

    # Save AI JSON only if requested
    json_path = None
    if save_json:
        json_path = save_ai_json(classifications, output_folder, base, block_key)

    # History archive
    if history_folder:
        save_history_snapshot(history_folder, csv_path, txt_path, json_path)

    return {
        "csv_path":  csv_path,
        "txt_path":  txt_path,
        "json_path": json_path,
    }

# ---------------------------------------------------------------------
# DATE/WEIGHT COLUMN DETECTION (universal)
# ---------------------------------------------------------------------

def find_date_weight_columns(clean_df, classifications=None):
    """
    Robust helper: find date and weight columns using multiple fallbacks.
    Returns (date_cols, weight_cols).
    """
    if clean_df is None or clean_df.empty:
        return [], []

    cols_lower = {str(c).lower(): c for c in clean_df.columns}

    date_cols = [orig for lo, orig in cols_lower.items()
                 if any(k in lo for k in ["date", "eff_dt", "as_of", "asof"])]
    weight_cols = [orig for lo, orig in cols_lower.items()
                   if any(k in lo for k in
                          ["weight", "wgt", "idxwgt", "iwf", "awf",
                           "final_index_weight", "recon_wgt"])]

    # Fallback: check classifications dict if provided
    if classifications:
        if not weight_cols:
            for orig_col, cat in classifications.items():
                if any(k in str(cat).lower() for k in ["weight", "awf", "iwf"]) \
                        and orig_col in clean_df.columns:
                    weight_cols.append(orig_col)
        if not date_cols:
            for orig_col, cat in classifications.items():
                if "date" in str(cat).lower() and orig_col in clean_df.columns:
                    date_cols.append(orig_col)

    return date_cols, weight_cols


# ---------------------------------------------------------------------
# BATCH SUMMARY (produces a master log of all processing runs)
# ---------------------------------------------------------------------

def write_batch_summary(output_folder, summary_rows):
    """
    Write a master summary CSV of all processing runs.
    summary_rows should be a list of dicts.
    """
    if not summary_rows:
        return None
    summary_path = os.path.join(output_folder, "batch_summary.csv")
    df = pd.DataFrame(summary_rows)
    df["timestamp"] = datetime.now().isoformat()

    # Append if exists, otherwise create
    if os.path.exists(summary_path):
        try:
            existing = pd.read_csv(summary_path)
            df = pd.concat([existing, df], ignore_index=True)
        except Exception:
            pass

    df.to_csv(summary_path, index=False)
    return summary_path


# ---------------------------------------------------------------------
# CONFIG LOADER (optional YAML/JSON support)
# ---------------------------------------------------------------------

def load_config(config_path):
    """
    Load configuration from a JSON file (YAML support optional).
    Returns dict of config values.
    """
    if not os.path.exists(config_path):
        logger.warning(f"Config not found: {config_path}")
        return {}
    try:
        if config_path.endswith(".json"):
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        elif config_path.endswith((".yml", ".yaml")):
            try:
                import yaml
                with open(config_path, "r", encoding="utf-8") as f:
                    return yaml.safe_load(f)
            except ImportError:
                logger.warning("PyYAML not installed; skipping YAML config")
                return {}
    except Exception as e:
        logger.warning(f"Failed to load config: {e}")
    return {}


# ---------------------------------------------------------------------
# QUICK SANITY CHECK (for CI / test suites)
# ---------------------------------------------------------------------

def sanity_check():
    """
    Quick self-test to verify core functions load without errors.
    Returns dict with pass/fail per component.
    """
    results = {}
    try:
        # Test 1: identifier matchers
        assert is_isin("US0378331005") is True
        assert is_cusip("037833100") is True
        assert is_sedol("2046251") is True
        results["identifier_matchers"] = "✅ PASS"
    except AssertionError:
        results["identifier_matchers"] = "❌ FAIL"

    try:
        # Test 2: header detection
        test_df = pd.DataFrame([
            ["Title", None, None],
            ["ISIN", "CUSIP", "Weight"],
            ["US0378331005", "037833100", 0.15],
        ])
        norm = normalize_df(test_df)
        assert not norm.empty
        results["normalize_df"] = "✅ PASS"
    except Exception as e:
        results["normalize_df"] = f"❌ FAIL: {e}"

    try:
        # Test 3: fuzzy category
        assert fuzzy_category("ISIN Code") == "ISIN"
        assert fuzzy_category("Fund Weight") == "Weight/AWF"
        results["fuzzy_category"] = "✅ PASS"
    except AssertionError:
        results["fuzzy_category"] = "❌ FAIL"

    try:
        # Test 4: block detection
        empty_df = pd.DataFrame()
        blocks = detect_index_blocks(empty_df)
        assert isinstance(blocks, list)
        results["detect_index_blocks"] = "✅ PASS"
    except Exception as e:
        results["detect_index_blocks"] = f"❌ FAIL: {e}"

    try:
        # Test 5: reorder_columns
        test_df = pd.DataFrame({"CUSIP": [1, 2], "Extra": [3, 4]})
        result = reorder_columns(test_df, ["ISIN", "CUSIP"])
        assert list(result.columns[:2]) == ["ISIN", "CUSIP"]
        results["reorder_columns"] = "✅ PASS"
    except AssertionError:
        results["reorder_columns"] = "❌ FAIL"

    return results


# ---------------------------------------------------------------------
# LOGGING SETUP (optional, for production audit trails)
# ---------------------------------------------------------------------

def setup_file_logging(log_file=None, level="INFO"):
    """
    Redirect logger output to a file (in addition to stdout).
    Call once at start of your script/UI.
    """
    if log_file is None:
        log_file = os.path.join(os.getcwd(), "index_classifier.log")

    handler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.info(f"File logging initialized: {log_file}")
    return log_file

def enrich_from_metadata(clean_df, filename, sheet_name=None, block_key=None):
    """Fill in missing columns from filename/sheet metadata."""
    import re
    from datetime import datetime as dt

    # Try to extract date from filename
    if "date" not in clean_df.columns or clean_df["date"].isna().all():
        # Look for YYYYMMDD, YYYY-MM-DD, or Month YYYY patterns
        patterns = [
            (r'(\d{4})(\d{2})(\d{2})', lambda m: f"{m.group(1)}-{m.group(2)}-{m.group(3)}"),
            (r'(\d{4})-(\d{2})-(\d{2})', lambda m: m.group(0)),
            (r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)(\w*)\s*(\d{4})',
             lambda m: dt.strptime(f"{m.group(1)} {m.group(3)}", "%b %Y").strftime("%Y-%m-01")),
        ]
        for pattern, formatter in patterns:
            match = re.search(pattern, filename, re.IGNORECASE)
            if match:
                clean_df["date"] = formatter(match)
                print(f"   📅 Inferred date from filename: {formatter(match)}")
                break

    # Use sheet name as index_code (if not present)
    if "index_code" not in clean_df.columns or clean_df["index_code"].isna().all():
        # GSAM sheets are named like SUSTNA, SUSTDM — those ARE the index codes
        if sheet_name and sheet_name.lower() not in ("sheet1", "tab1"):
            clean_df["index_code"] = sheet_name
            print(f"   📇 Inferred index_code from sheet: {sheet_name}")

    return clean_df