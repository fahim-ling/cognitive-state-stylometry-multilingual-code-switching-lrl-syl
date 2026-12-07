import tempfile
import unittest
from pathlib import Path
from validate_tsv import validate_tsv


class TestSchemaValidator(unittest.TestCase):
    def _write_temp_tsv(self, content):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8")
        tmp.write(content)
        tmp.close()
        return Path(tmp.name)

    def test_valid_cognitive_event(self):
        tsv = (
            "Index\tTimestamp\tParticipant_ID\tSylhex_Ref_ID\tLinked_Narrative_ID\t"
            "Source_Type\tSetting_Context\tDomain_Code\tLanguage_Code\t"
            "Physio_Cognitive_State\tLinguistic_Level\tProcessing_Modality\t"
            "Trigger_Stimulus\tObserved_Behavior\n"
            "c00001_e01\t2026-12-07\tP01_self\t\t\tself_log\tRemote_Digital\t"
            "Education_Science\tsyl+bn\tBaseline;Hyperfocus_Window\tLexicon\tProduction\t\t\n"
        )
        path = self._write_temp_tsv(tsv)
        rows, errors = validate_tsv(path, "cognitive_events")
        path.unlink()
        self.assertEqual(rows, 1)
        self.assertEqual(errors, [])

    def test_catches_duplicate_invalid_marker_and_short_row(self):
        tsv = (
            "Index\tTimestamp\tParticipant_ID\tSylhex_Ref_ID\tLinked_Event_ID\t"
            "Source_Type\tSetting_Context\tDomain_Code\tLanguage_Code\t"
            "Script_Notation\tStylistic_Marker\tText_Sample\n"
            "n00001_v01\t2026-12-07\tP01_self\t\t\tself_log\tRemote_Digital\t"
            "General\tbn+en\tMixed_Script\tCode_Switched\t\n"
            "n00001_v01\t2026-12-07\tP01_self\t\t\tself_log\tRemote_Digital\t"
            "General\tbn+en\tMixed_Script\tBad_Marker\t\n"
            "n00002_v01\t2026-12-07\n"
        )
        path = self._write_temp_tsv(tsv)
        rows, errors = validate_tsv(path, "narrative_stylometry")
        path.unlink()
        self.assertEqual(rows, 3)
        self.assertEqual(len(errors), 3)


if __name__ == "__main__":
    unittest.main()