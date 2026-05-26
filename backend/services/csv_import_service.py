import pandas as pd
import hashlib
import io
from typing import List, Dict, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Common bank CSV header patterns
HEADER_PATTERNS = [
    {"date": ["date", "transaction date", "trans date", "posting date", "value date"],
     "description": ["description", "narrative", "details", "memo", "particulars", "transaction description"],
     "amount": ["amount", "transaction amount"],
     "credit": ["credit", "cr", "deposit"],
     "debit": ["debit", "dr", "withdrawal"]},
]


def detect_columns(df: pd.DataFrame) -> Dict[str, str]:
    """Auto-detect date, description, amount columns from CSV headers."""
    columns = {c.lower().strip(): c for c in df.columns}
    mapping = {}

    for pattern in HEADER_PATTERNS:
        # Find date column
        for key in pattern["date"]:
            if key in columns:
                mapping["date"] = columns[key]
                break

        # Find description column
        for key in pattern["description"]:
            if key in columns:
                mapping["description"] = columns[key]
                break

        # Find amount column (single or credit/debit)
        for key in pattern["amount"]:
            if key in columns:
                mapping["amount"] = columns[key]
                break

        # Check for separate credit/debit columns
        for key in pattern["credit"]:
            if key in columns:
                mapping["credit"] = columns[key]
                break
        for key in pattern["debit"]:
            if key in columns:
                mapping["debit"] = columns[key]
                break

    return mapping


def parse_date(date_str: str) -> datetime:
    """Try multiple date formats."""
    formats = [
        "%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%m-%d-%Y", "%d-%m-%Y",
        "%Y/%m/%d", "%d %b %Y", "%d %B %Y", "%b %d, %Y", "%B %d, %Y",
        "%m/%d/%y", "%d/%m/%y",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(str(date_str).strip(), fmt)
        except ValueError:
            continue
    raise ValueError(f"Cannot parse date: {date_str}")


def compute_hash(date_str: str, amount: float, description: str) -> str:
    """Hash for dedup: (date + amount + description)."""
    raw = f"{date_str}|{amount}|{description}".lower().strip()
    return hashlib.sha256(raw.encode()).hexdigest()


def parse_csv(file_content: bytes, column_mapping: Dict[str, str] = None) -> Tuple[List[Dict], int, List[str]]:
    """
    Parse bank CSV file.
    Returns: (parsed_rows, duplicate_count, errors)
    """
    try:
        df = pd.read_csv(io.BytesIO(file_content))
    except Exception as e:
        return [], 0, [f"Failed to read CSV: {str(e)}"]

    if df.empty:
        return [], 0, ["CSV file is empty"]

    # Auto-detect or use provided mapping
    if column_mapping:
        mapping = column_mapping
    else:
        mapping = detect_columns(df)

    if "date" not in mapping:
        return [], 0, ["Could not detect date column. Please provide column mapping."]
    if "description" not in mapping and "amount" not in mapping:
        return [], 0, ["Could not detect description or amount columns."]

    rows = []
    errors = []
    seen_hashes = set()
    duplicate_count = 0

    for idx, row in df.iterrows():
        try:
            # Parse date
            date_val = parse_date(str(row[mapping["date"]]))

            # Parse description
            desc = str(row.get(mapping.get("description", ""), "")).strip()

            # Parse amount
            if "amount" in mapping:
                amt_str = str(row[mapping["amount"]]).replace(",", "").replace("$", "").replace("£", "").replace("€", "").strip()
                amount = float(amt_str)
                tx_type = "income" if amount > 0 else "expense"
                amount = abs(amount)
            elif "credit" in mapping and "debit" in mapping:
                credit = str(row.get(mapping["credit"], "0")).replace(",", "").strip()
                debit = str(row.get(mapping["debit"], "0")).replace(",", "").strip()
                credit = float(credit) if credit and credit != "nan" else 0.0
                debit = float(debit) if debit and debit != "nan" else 0.0
                if credit > 0:
                    amount = credit
                    tx_type = "income"
                else:
                    amount = debit
                    tx_type = "expense"
            else:
                errors.append(f"Row {idx}: No amount column found")
                continue

            # Dedup check
            tx_hash = compute_hash(date_val.strftime("%Y-%m-%d"), amount, desc)
            if tx_hash in seen_hashes:
                duplicate_count += 1
                continue
            seen_hashes.add(tx_hash)

            rows.append({
                "transaction_date": date_val.strftime("%Y-%m-%d"),
                "description": desc,
                "amount": amount,
                "transaction_type": tx_type,
                "transaction_hash": tx_hash,
            })
        except Exception as e:
            errors.append(f"Row {idx}: {str(e)}")

    return rows, duplicate_count, errors


def preview_csv(file_content: bytes) -> Dict:
    """Return preview of first 10 rows + detected columns."""
    try:
        df = pd.read_csv(io.BytesIO(file_content))
    except Exception as e:
        return {"error": str(e)}

    mapping = detect_columns(df)
    preview_rows = df.head(10).to_dict(orient="records")

    return {
        "columns": list(df.columns),
        "detected_mapping": mapping,
        "preview": preview_rows,
        "total_rows": len(df),
    }
