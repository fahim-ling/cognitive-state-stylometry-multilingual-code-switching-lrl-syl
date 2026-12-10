import tempfile
import unittest
from pathlib import Path
from validate_tsv import detect_table_type, validate_tsv


class TestSchemaValidator(unittest.TestCase):
    def _write_temp_tsv(self, content: str) -> Path:
        tmp = tempfile.NamedTemporaryFile(
            "w", suffix=".tsv", delete=False, encoding="utf-8"
        )
        tmp.write(content)
        tmp.close()
        return Path(tmp.name)

    def test_valid_cognitive_event_with_quotes(self):
        tsv = (
            "Index\tTimestamp\tParticipant_ID\tSylhex_Ref_ID\tLinked_Narrative_ID\t"
            "Source_Type\tSetting_Context\tDomain_Code\tLanguage_Code\t"
            "Physio_Cognitive_State\tLinguistic_Level\tProcessing_Modality\t"
            "Trigger_Stimulus\tObserved_Behavior\n"
            'c00001_e01\t2026-12-07\tP01_pilot\t\t\tself_log\tRemote_Digital\t'
            'Education_Science\tsyl+bn\tBaseline;Deep_Task_Absorption\tLexicon\tProduction\t\t'
            'Unmatched "quote in note\n'
        )
        path = self._write_temp_tsv(tsv)
        try:
            self.assertEqual(detect_table_type(path), "cognitive_events")
            rows, errors = validate_tsv(path, "cognitive_events")
            self.assertEqual(rows, 1)
            self.assertEqual(errors, [])
        finally:
            path.unlink()

    def test_catches_duplicate_invalid_marker_and_short_row(self):
        tsv = (
            "Index\tTimestamp\tParticipant_ID\tSylhex_Ref_ID\tLinked_Event_ID\t"
            "Source_Type\tSetting_Context\tDomain_Code\tLanguage_Code\t"
            "Script_Notation\tStylistic_Marker\tText_Sample\n"
            "n00001_v01\t2026-12-07\tP01_pilot\t\t\tself_log\tRemote_Digital\t"
            "General\tbn+en\tMixed_Script\tCode_Switched\t\n"
            "n00001_v01\t2026-12-07\tP01_pilot\t\t\tself_log\tRemote_Digital\t"
            "General\tbn+en\tMixed_Script\tBad_Marker\t\n"
            "n00002_v01\t2026-12-07\n"
        )
        path = self._write_temp_tsv(tsv)
        try:
            self.assertEqual(detect_table_type(path), "narrative_stylometry")
            rows, errors = validate_tsv(path, "narrative_stylometry")
            self.assertEqual(rows, 3)
            self.assertEqual(len(errors), 3)
        finally:
            path.unlink()

    def test_catches_missing_required_and_invalid_state(self):
        tsv = (
            "Index\tTimestamp\tParticipant_ID\tSylhex_Ref_ID\tLinked_Narrative_ID\t"
            "Source_Type\tSetting_Context\tDomain_Code\tLanguage_Code\t"
            "Physio_Cognitive_State\tLinguistic_Level\tProcessing_Modality\t"
            "Trigger_Stimulus\tObserved_Behavior\n"
            "c00002_e01\t2026-12-10\tP01_pilot\t\t\tself_log\t\t"
            "General\tsyl\tInvalid_State\tSyntax\tProduction\t\t\n"
        )
        path = self._write_temp_tsv(tsv)
        try:
            rows, errors = validate_tsv(path, "cognitive_events")
            self.assertEqual(rows, 1)
            self.assertEqual(len(errors), 2)
        finally:
            path.unlink()

    def test_catches_header_mismatch(self):
        tsv = "Index\tTimestamp\n"
        path = self._write_temp_tsv(tsv)
        try:
            self.assertIsNone(detect_table_type(path))
            rows, errors = validate_tsv(path, "cognitive_events")
            self.assertEqual(rows, 0)
            self.assertEqual(len(errors), 1)
        finally:
            path.unlink()


if __name__ == "__main__":
    unittest.main()