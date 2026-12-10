# Cognitive-State Stylometry & Multilingual Code-Switching in Sylheti (`syl`)

**Author:** Fahim Ahmed (`fahim-ling` · [GitHub](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Ffahim-ling) · [ORCID](https://www.google.com/search?q=https%3A%2F%2Forcid.org%2F0009-0001-5383-1081))  
**Affiliation:** Independent Linguistics Researcher · [SYLHEX Research](https://sylhex-research.ai.studio/)  
**Project Overview Page:** [https://fahim-ling.github.io/cognitive-state-stylometry-multilingual-code-switching-lrl-syl/](https://www.google.com/search?q=https%3A%2F%2Ffahim-ling.github.io%2Fcognitive-state-stylometry-multilingual-code-switching-lrl-syl%2F)  
**Main Portal:** [https://fahim-ling.github.io/](https://www.google.com/search?q=https%3A%2F%2Ffahim-ling.github.io%2F)  
**Schema Version:** `v1.4` *(Phase 1: Schema Validation & Exploratory `n=1` Pilot)*

> [!NOTE]
> **Methodological & Privacy Boundary:** In this documentation, "cognitive-state" refers strictly to behavioral and textual proxies (logged linguistic events and narrative stylometric markers)—not clinical diagnostics or neuroimaging (EEG/fMRI). This public repository serves as the `v1.4` schema reference and collaboration guide. Raw logs, participant ID mappings, and full working datasets are stored in a private core repository and are never published here.

---

## 1. Research Design & Language Controls

### A. Why This Schema Exists
When you move between four languages in daily life, your phrasing, word retrieval, and script choices do not stay static—they shift under mental fatigue, noisy surroundings, or intense focus. Yet most stylometry and NLP datasets treat speakers as if they always operate under uniform lab conditions, and almost none look at tonal, low-resource languages. I designed this lightweight, two-table `.tsv` schema (`v1.4`) to capture real-world code-switching, lexical retrieval shifts, and script patterns anchored in **Sylheti (`syl`)**, alongside **Bangla (`bn`)**, **English (`en`)**, and **Russian (`ru`)**.

### B. Multilingual Proficiency Baseline
To avoid mistaking static L2/L3 fluency limits for temporary cognitive load, analyses use a **within-language baseline design** rather than comparing non-native languages directly against native speech:

| Language | ISO 639 | Proficiency Baseline | Role in Study |
| :--- | :--- | :--- | :--- |
| **Sylheti** | `syl` | Native (`L1`) | Primary LRL & tonogenesis anchor |
| **Bangla** | `bn` | Native / Near-Native (`L1`) | High-resource sibling & contact language |
| **English** | `en` | Academic / Working (`CEFR B2`) | Academic & digital communication medium |
| **Russian** | `ru` | Daily Immersion / Academic (`CEFR B1`) | Everyday external environment |

Each language is evaluated against its own `Baseline` records (e.g., comparing `Baseline` Russian against `Cognitive_Fatigue` or `High_Sensory_Load` Russian).

### C. Corpus Boundary & Language Scope
* **Read-Only Corpus Linking:** Records may optionally reference entries from the open-source [Sylheti–Bangla–English–Russian–German Parallel Corpus for NLP](https://www.google.com/search?q=https%3A%2F%2Fhuggingface.co%2Fdatasets%2Ffahim-ling%2FSylheti-Bangla-English-Russian-German-Parallel-Corpus-for-NLP) ([GitHub Samples \& Schema](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Ffahim-ling%2FSylheti-Bangla-English-Russian-German-Parallel-Corpus-for-NLP)) via `Sylhex_Ref_ID` (`lXXXXX_vXX` / `sXXXXX_vXX`), with tonogenesis and Romanization conventions documented on [SYLHEX Research](https://sylhex-research.ai.studio/). Exploratory pilot logs never modify the canonical parallel corpus.
* **Note on German (`de`):** While the linked parallel corpus includes German (`de`), the active `v1.4` pilot schema restricts `Language_Code` to `syl`, `bn`, `en`, and `ru`. German and additional language pairs are reserved for future multi-participant expansion.
* **Repository Isolation:** The canonical `v1.4` working datasets remain in a private core repository with a separate private automated backup. This public repository holds only documentation, schema specifications, and anonymized sample rows.

---

## 2. `v1.4` Relational TSV Specification

Both tables use UTF-8 encoding and tab-delimited (`.tsv`) formatting, designed for append-only updates.

### Formatting & Field Rules
* **Empty / Unverified Fields:** Leave unverified or unavailable fields strictly blank (`""` in JSON/TypeScript). Never fill missing values with guesses.
* **Single-Line Safety:** Keep free-text columns (`Trigger_Stimulus`, `Observed_Behavior`, `Text_Sample`) on a single line, replacing internal tabs with spaces so column alignment stays intact.
* **Co-occurring States (`Primary;Secondary`):** When multiple states or linguistic levels apply at once, separate them with a semicolon (`;`) and place the dominant one first.
* **Field Tiers:** `Auto` = system-generated metadata; `Required` = core analytical fields; `Optional` = leave blank during fast or high-fatigue logging.

### A. `data/cognitive_events.tsv` (14 Columns)

| # | Column | Tier | Allowed Values / Format |
| :--- | :--- | :--- | :--- |
| 1 | `Index` | `Auto` | Primary key (`cXXXXX_eXX`) |
| 2 | `Timestamp` | `Auto` | ISO-8601 (`YYYY-MM-DDTHH:MM:SSZ` or `YYYY-MM-DD`), or blank |
| 3 | `Participant_ID` | `Auto` | Anonymized pilot ID (`P01_pilot`) or contributor ID (`ext_XXX`) |
| 4 | `Sylhex_Ref_ID` | `Optional` | `lXXXXX_vXX` / `sXXXXX_vXX` (`;` separated if multiple), or blank |
| 5 | `Linked_Narrative_ID` | `Optional` | Foreign key to `narrative_stylometry.tsv` (`nXXXXX_vXX`), or blank |
| 6 | `Source_Type` | `Auto` | `self_log` (default), `reddit`, `discord`, `other` |
| 7 | `Setting_Context` | `Required` | `Intl_Study_Work`, `Intl_Daily_Social`, `Home_Family_Kin`, `Home_Community_Work_Edu`, `Remote_Digital`, `Other` |
| 8 | `Domain_Code` | `Optional` | `General`, `Daily_Life`, `Food_Hospitality`, `Nature_Environment`, `Travel_Geography`, `Culture_Folklore`, `Religion_Spirituality`, `Health_Medicine`, `Commerce_Economy`, `Education_Science`, `Governance_Law`, `Technology_Media`, or blank |
| 9 | `Language_Code` | `Required` | `syl`, `bn`, `en`, `ru`, `syl+bn`, `syl+en`, `syl+ru`, `bn+en`, `bn+ru`, `en+ru`, `multilingual` |
| 10 | `Physio_Cognitive_State` | `Required` | `Primary;Secondary` if co-occurring: `Baseline`, `Cognitive_Fatigue`, `Acute_Physical_Strain`, `Post_Exertion_Depletion`, `Deep_Task_Absorption`, `High_Sensory_Load`, `Executive_Bottleneck` |
| 11 | `Linguistic_Level` | `Required` | `Primary;Secondary` if co-occurring: `Phonology_Tone`, `Morphology`, `Syntax`, `Lexicon`, `Pragmatics`, `Orthography_Script`, `Multimodal` |
| 12 | `Processing_Modality` | `Required` | `Comprehension`, `Production`, `Translation_Switching`, `Metalinguistic`, `Mixed` |
| 13 | `Trigger_Stimulus` | `Optional` | Brief situational context or stimulus, or blank |
| 14 | `Observed_Behavior` | `Optional` | Observed linguistic or behavioral outcome, or blank |

### B. `data/narrative_stylometry.tsv` (12 Columns)

| # | Column | Tier | Allowed Values / Format |
| :--- | :--- | :--- | :--- |
| 1 | `Index` | `Auto` | Primary key (`nXXXXX_vXX`) |
| 2 | `Timestamp` | `Auto` | ISO-8601 (`YYYY-MM-DDTHH:MM:SSZ` or `YYYY-MM-DD`), or blank |
| 3 | `Participant_ID` | `Auto` | Anonymized pilot ID (`P01_pilot`) or contributor ID (`ext_XXX`) |
| 4 | `Sylhex_Ref_ID` | `Optional` | `lXXXXX_vXX` / `sXXXXX_vXX` (`;` separated if multiple), or blank |
| 5 | `Linked_Event_ID` | `Optional` | Foreign key to `cognitive_events.tsv` (`cXXXXX_eXX`), or blank |
| 6 | `Source_Type` | `Auto` | `self_log` (default), `reddit`, `discord`, `other` |
| 7 | `Setting_Context` | `Required` | `Intl_Study_Work`, `Intl_Daily_Social`, `Home_Family_Kin`, `Home_Community_Work_Edu`, `Remote_Digital`, `Other` |
| 8 | `Domain_Code` | `Optional` | Same 12-domain closed set as Table A, or blank |
| 9 | `Language_Code` | `Required` | `syl`, `bn`, `en`, `ru`, `syl+bn`, `syl+en`, `syl+ru`, `bn+en`, `bn+ru`, `en+ru`, `multilingual` |
| 10 | `Script_Notation` | `Optional` | `Syloti_Nagri`, `Bangla_Script`, `Scientific_Roman`, `Latin_Standard`, `Cyrillic`, `IPA`, `Mixed_Script`, or blank |
| 11 | `Stylistic_Marker` | `Required` | `Direct_Literal`, `Fragmented_Flow`, `Structured_Analytical`, `Code_Switched`, `Standard_Fluid`, `Other` |
| 12 | `Text_Sample` | `Optional` | Logged text segment, or blank |

### Anonymized Example Rows (`v1.4`)

*(Pipes `|` are used below for readability; actual `.tsv` files are strictly tab-delimited, with empty fields stored as zero-space tabs `\t\t`.)*

```text
# cognitive_events.tsv (14 columns)
c00001_e01 | 2026-11-27T11:20:00Z | P01_pilot |  | n00001_v01 | self_log | Intl_Study_Work | Education_Science | en | Cognitive_Fatigue;Executive_Bottleneck | Lexicon | Production | Oral recall under time pressure | Clear mental outline; sudden spoken retrieval block

# narrative_stylometry.tsv (12 columns)
n00001_v01 | 2026-11-27T11:25:00Z | P01_pilot |  | c00001_e01 | self_log | Intl_Study_Work | Education_Science | en | Latin_Standard | Fragmented_Flow | I had the whole explanation ready in my head, but when I tried to say it aloud, the words wouldn't come out.
```

---

## 3. Epistemic Scope, Collaboration & License

* **Pilot Scope:** Observations from an `n=1` pilot are meant for schema validation and hypothesis generation, not population-level statistical claims.
* **Contributing Data:** Researchers and multilingual speakers interested in contributing anonymized logs (covering `syl`, `bn`, `en`, `ru`, `de`, or other LRL/HRL pairs—including study-abroad or international contexts) can reach out via [GitHub Issues](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Ffahim-ling%2Fcognitive-state-stylometry-multilingual-code-switching-lrl-syl%2Fissues) or [LinkedIn](https://www.google.com/search?q=https%3A%2F%2Fwww.linkedin.com%2Fin%2Ffahim-ling). External entries are tracked with anonymized `ext_XXX` IDs and explicit consent.
* **Schema Evolution:** New columns are appended only at the end of a table so existing column indices remain stable across versions.

**Maintainer:** Fahim Ahmed (`fahim-ling`) — [Research Portal](https://www.google.com/search?q=https%3A%2F%2Ffahim-ling.github.io%2F) · [SYLHEX Research](https://sylhex-research.ai.studio/) · [ORCID](https://www.google.com/search?q=https%3A%2F%2Forcid.org%2F0009-0001-5383-1081) · [GitHub](https://www.google.com/search?q=https%3A%2F%2Fgithub.com%2Ffahim-ling) · [Hugging Face](https://www.google.com/search?q=https%3A%2F%2Fhuggingface.co%2Ffahim-ling) · [LinkedIn](https://www.google.com/search?q=https%3A%2F%2Fwww.linkedin.com%2Fin%2Ffahim-ling)

### Citation

```bibtex
@misc{ahmed2026stylometry_syl,
  author       = {Ahmed, Fahim},
  title        = {Cognitive-State Stylometry \& Multilingual Code-Switching in Sylheti (syl)},
  year         = {2026},
  publisher    = {SYLHEX Research},
  url          = {https://fahim-ling.github.io/cognitive-state-stylometry-multilingual-code-switching-lrl-syl/},
  note         = {ORCID: 0009-0001-5383-1081; Schema v1.4}
}
```

### License
* **Documentation & `v1.4` Schema:** [CC BY-NC 4.0](https://www.google.com/search?q=https%3A%2F%2Fcreativecommons.org%2Flicenses%2Fby-nc%2F4.0%2F) (Attribution–NonCommercial; credit **Fahim Ahmed / `fahim-ling`** when citing or adapting).
* **Private Research Logs & Raw Datasets:** All Rights Reserved (unpublished).