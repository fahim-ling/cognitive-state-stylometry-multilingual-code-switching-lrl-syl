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

SCHEMAS = {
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
                "Baseline", "Fatigue_Flare", "Illness_Flare",
                "Post_Exertion_Crash", "Hyperfocus_Window",
                "Sensory_Overload", "Executive_Freeze",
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


def detect_table_type(file_path):
    with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader, [])
    for table_type, schema in SCHEMAS.items():
        if header == schema["columns"]:
            return table_type
    return None


def validate_tsv(file_path, table_type):
    if table_type not in SCHEMAS:
        raise ValueError(f"Unknown table type: {table_type}")

    schema = SCHEMAS[table_type]
    errors = []
    seen_ids = set()
    total_rows = 0

    with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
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
                    if part.strip() not in allowed_values:
                        errors.append(f"Line {line_num}: invalid '{part.strip()}' in '{col}'")

    return total_rows, errors


if __name__ == "__main__":
    if len(sys.argv) == 3:
        targets = [(sys.argv[1], Path(sys.argv[2]))]
    else:
        # Auto-detects any matching v1.4 .tsv file by its header (works with any filename)
        here = Path(__file__).resolve().parent
        targets = []
        for tsv_file in sorted(here.glob("*.tsv")):
            detected = detect_table_type(tsv_file)
            if detected:
                targets.append((detected, tsv_file))

    if not targets:
        print("No matching v1.4 TSV files found in this folder.")
        sys.exit(1)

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

    if has_errors:
        sys.exit(1)