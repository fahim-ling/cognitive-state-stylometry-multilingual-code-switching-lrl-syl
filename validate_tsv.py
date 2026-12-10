"""Schema validator for v1.4 cognitive-state stylometry TSV tables."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

OFFICIAL_DOMAINS = {
    "General", "Daily_Life", "Food_Hospitality", "Nature_Environment",
    "Travel_Geography", "Culture_Folklore", "Religion_Spirituality",
    "Health_Medicine", "Commerce_Economy", "Education_Science",
    "Governance_Law", "Technology_Media",
}

SETTING_CONTEXTS = {
    "Intl_Study_Work", "Intl_Daily_Social", "Home_Family_Kin",
    "Home_Community_Work_Edu", "Remote_Digital", "Other",
}

LANGUAGE_CODES = {
    "syl", "bn", "en", "ru", "syl+bn", "syl+en", "syl+ru",
    "bn+en", "bn+ru", "en+ru", "multilingual",
}

SOURCE_TYPES = {"self_log", "reddit", "discord", "other"}

SCHEMAS: dict[str, dict] = {
    "cognitive_events": {
        "columns": [
            "Index", "Timestamp", "Participant_ID", "Sylhex_Ref_ID",
            "Linked_Narrative_ID", "Source_Type", "Setting_Context",
            "Domain_Code", "Language_Code", "Physio_Cognitive_State",
            "Linguistic_Level", "Processing_Modality", "Trigger_Stimulus",
            "Observed_Behavior",
        ],
        "required": [
            "Index", "Setting_Context", "Language_Code",
            "Physio_Cognitive_State", "Linguistic_Level", "Processing_Modality",
        ],
        "allowed": {
            "Source_Type": SOURCE_TYPES,
            "Setting_Context": SETTING_CONTEXTS,
            "Domain_Code": OFFICIAL_DOMAINS,
            "Language_Code": LANGUAGE_CODES,
            "Physio_Cognitive_State": {
                "Baseline", "Cognitive_Fatigue", "Acute_Physical_Strain",
                "Post_Exertion_Depletion", "Deep_Task_Absorption",
                "High_Sensory_Load", "Executive_Bottleneck",
            },
            "Linguistic_Level": {
                "Phonology_Tone", "Morphology", "Syntax", "Lexicon",
                "Pragmatics", "Orthography_Script", "Multimodal",
            },
            "Processing_Modality": {
                "Comprehension", "Production", "Translation_Switching",
                "Metalinguistic", "Mixed",
            },
        },
        "multi_value": {"Physio_Cognitive_State", "Linguistic_Level"},
    },
    "narrative_stylometry": {
        "columns": [
            "Index", "Timestamp", "Participant_ID", "Sylhex_Ref_ID",
            "Linked_Event_ID", "Source_Type", "Setting_Context",
            "Domain_Code", "Language_Code", "Script_Notation",
            "Stylistic_Marker", "Text_Sample",
        ],
        "required": [
            "Index", "Setting_Context", "Language_Code", "Stylistic_Marker",
        ],
        "allowed": {
            "Source_Type": SOURCE_TYPES,
            "Setting_Context": SETTING_CONTEXTS,
            "Domain_Code": OFFICIAL_DOMAINS,
            "Language_Code": LANGUAGE_CODES,
            "Script_Notation": {
                "Syloti_Nagri", "Bangla_Script", "Scientific_Roman",
                "Latin_Standard", "Cyrillic", "IPA", "Mixed_Script",
            },
            "Stylistic_Marker": {
                "Direct_Literal", "Fragmented_Flow", "Structured_Analytical",
                "Code_Switched", "Standard_Fluid", "Other",
            },
        },
        "multi_value": set(),
    },
}


def detect_table_type(file_path: Path) -> str | None:
    """Detect whether a TSV file matches a known v1.4 schema header."""
    with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        header = next(reader, [])
    for table_type, schema in SCHEMAS.items():
        if header == schema["columns"]:
            return table_type
    return None


def validate_tsv(file_path: Path, table_type: str) -> tuple[int, list[str]]:
    """Validate column structure, required fields, unique IDs, and closed-set enums."""
    if table_type not in SCHEMAS:
        raise ValueError(f"Unknown table type: {table_type}")

    schema = SCHEMAS[table_type]
    errors: list[str] = []
    seen_ids: set[str] = set()
    total_rows = 0

    with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if reader.fieldnames != schema["columns"]:
            errors.append(f"Header mismatch. Expected {len(schema['columns'])} columns.")
            return total_rows, errors

        for line_num, row in enumerate(reader, start=2):
            total_rows += 1
            if None in row or any(v is None for v in row.values()):
                errors.append(f"Line {line_num}: column count mismatch (check unescaped tabs)")
                continue

            for col in schema["required"]:
                if not row[col].strip():
                    errors.append(f"Line {line_num}: missing required field '{col}'")

            row_id = row["Index"].strip()
            if row_id:
                if row_id in seen_ids:
                    errors.append(f"Line {line_num}: duplicate Index '{row_id}'")
                seen_ids.add(row_id)

            for col, allowed_values in schema["allowed"].items():
                raw_val = row[col].strip()
                if not raw_val:
                    continue
                parts = raw_val.split(";") if col in schema["multi_value"] else [raw_val]
                for part in parts:
                    token = part.strip()
                    if not token:
                        errors.append(f"Line {line_num}: empty value segment in '{col}'")
                    elif token not in allowed_values:
                        errors.append(f"Line {line_num}: invalid '{token}' in '{col}'")

    return total_rows, errors


def discover_tsv_files(base_dir: Path) -> list[tuple[str, Path]]:
    """Find matching v1.4 TSV files in the repo root and data/ directory."""
    candidates = sorted(
        set(base_dir.glob("*.tsv")) | set((base_dir / "data").glob("*.tsv"))
    )
    targets: list[tuple[str, Path]] = []
    for tsv_file in candidates:
        detected = detect_table_type(tsv_file)
        if detected:
            targets.append((detected, tsv_file))
    return targets


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate v1.4 cognitive-state stylometry TSV files."
    )
    parser.add_argument(
        "table_type",
        nargs="?",
        choices=sorted(SCHEMAS.keys()),
        help="Optional schema type (auto-detected when omitted).",
    )
    parser.add_argument(
        "file_path",
        nargs="?",
        type=Path,
        help="Optional path to a .tsv file.",
    )
    args = parser.parse_args()

    if bool(args.table_type) != bool(args.file_path):
        parser.error("Provide both <table_type> and <file_path>, or omit both for auto-discovery.")

    if args.table_type and args.file_path:
        if not args.file_path.is_file():
            print(f"Error: file not found -> {args.file_path}")
            return 1
        targets = [(args.table_type, args.file_path)]
    else:
        targets = discover_tsv_files(Path(__file__).resolve().parent)

    if not targets:
        print("No matching v1.4 TSV files found in '.' or 'data/'. Nothing to validate yet.")
        return 0

    has_errors = False
    for table_name, path in targets:
        rows, issues = validate_tsv(path, table_name)
        print(f"Checked {rows} rows in {path.name} ({table_name})")
        if issues:
            has_errors = True
            for issue in issues:
                print(" -", issue)
        else:
            print(" -> Passed v1.4 schema validation.")

    return 1 if has_errors else 0


if __name__ == "__main__":
    sys.exit(main())