# Project Varanasi morphology clarification request

Dear Project Varanasi team,

We are converting the Bhojpuri, Magahi and Maithili morphological resources
into bidirectional Apertium dictionaries. Could you share the original
paradigm blocks and feature definitions listed below, or tell us which
lexicon references should be corrected or retired? We want to retain all
dialectal alternatives and all valid analyses for subsequent contextual
disambiguation.

We checked the [public release](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/tree/f8e59647f4c12c85461a33b6f5c59e7b46f81d2d)
and its 11 commits. The [response workbook](requests.xlsx) gives every
affected CSV record, with WX spellings and source categories preserved.
Please use the yellow cells on **Requests** and **Features** for decisions
and corrections. If a decision varies by lemma, please cite the language
and CSV record numbers. A single response can cover a range of request IDs.

| Language | Missing category rows | Missing model rows | Total rows | Groups |
|---|---:|---:|---:|---:|
| Bhojpuri | 7,021 | 121 | 7,142 | 38 |
| Magahi | 8,634 | 67 | 8,701 | 33 |
| Maithili | 6,585 | 15,794 | 22,379 | 107 |
| Total | 22,240 | 15,982 | 38,222 | 178 |

A group means one language, category and model. The rows represent 34,808
distinct bindings after accounting for repeated lemmas and category aliases.
**S001 is separate** because its model exists but ends early.

## Highest priorities

### A001–A030 · Temporal verbs in all three languages

Please supply **Adv_Time_e1_wai.p** for each language, with its ordered
feature structures. Each lexicon references the same ten model names
`KA`, `uTa`, `so`, `se`, `CU`, `pI`, `ho`, `kara`, `le`, `xe`.
This affects 7,021 Bhojpuri, 8,633 Magahi and 6,585 Maithili rows.

All 22,239 references also have a corresponding `Adv_Time_e_wai` entry
for the same lemma and model. The [local BMM feature document](../../input/B_M_M_Word-generation-ver-1.9.0.formatted-structured-for-csv-for-dix-generation.md#L5682)
gives `<fs af='XX,v,any,any,any,,wai,wai' emph='y'>` for that category.
We found no separate e1 definition. Is e1 a distinct emphasis construction,
an alias, or a superseded category? Please confirm the source TAM, Hindi
mapping, emphasis attribute, slot order and any required postpositions or
separate particles. If the two categories share forms, should both analyses
remain available?

### B001–B018 and S001 · Maithili feminine emphatic nouns

Please supply the complete **Noun_f_e1.p**. The [published file](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/blob/286b19d405c8031534d7b9e7396abc7667abebf5/maithili/morphological-paradigms-and-lexicon/lexicon/Noun_f_e1.p)
contains only `ladZikI`. The following 18 model names are absent.

| Model | Rows | Model | Rows | Model | Rows |
|---|---:|---|---:|---|---:|
| BAsA | 3,484 | Orawa | 2,444 | rAwa | 1,249 |
| rAwi | 516 | sakwi | 483 | mAI | 217 |
| gudZiyA | 81 | qwu | 81 | bahU | 63 |
| Poto | 15 | mAz | 8 | brUne | 2 |
| BOM | 1 | BarasAIM | 1 | BasavA | 1 |
| PotoM | 1 | brune | 1 | lO | 1 |

For **S001**, 8,095 additional records covering 6,448 distinct lemmas
use the partial `ladZikI` model. Please confirm the [four feature rows](../../input/B_M_M_Word-generation-ver-1.9.0.formatted-structured-for-csv-for-dix-generation.md#L154)
and supply the missing row or explicitly confirm an intentional gap.

| Position | Local feature structure | Published alternatives |
|---|---|---:|
| 1 | `<fs af='XX,n,f,sg,3,d,0,0' emph1='y'>` | 5 |
| 2 | `<fs af='XX,n,f,pl,3,d,0,0' emph1='y'>` | 18 |
| 3 | `<fs af='XX,n,f,sg,3,o,0,0' emph1='y'>` | 4 |
| 4 | `<fs af='XX,n,f,pl,3,o,0,0' emph1='y'>` | Missing |

Do all 18 direct plural variants also occur in the oblique plural? Please
specify any restrictions on `saBa`, `saba`, `seho`, nasalization and
`ZWNJ`. Two of 77 related models distinguish the plural rows, so we
have left slot 4 open.

### C001–C003 · Maithili COMdZiyA

Please provide the `COMdZiyA` blocks for **Noun_f_rednt** (1,491 rows),
**Noun_f_rednt_e** (2,982) and **Noun_f_rednt_e1** (1,491). Should
`Noun_f_e_rednt` and `Noun_f_rednt_e` denote the same category?
Both labels occur for the same 1,491 lemmas. Please clarify whether
their features or dialects differ and whether repeated rows carry meaning.

### D001–D002 · Maithili rAwi

Please supply `rAwi` in **Noun_f** and **Noun_f_e**, 516 rows each.
The 516 e1 rows are already counted under B. For lemmas such as
`avaXi`, `jAwi` and `prawi`, is `rAwi` a separate model or an obsolete
reference? If another model applies, please specify the suffix replacement
and any exceptions. We have kept `rAwa` and `sakwi` distinct.

## Further clarifications

| IDs | Rows | Requested evidence |
|---|---:|---|
| E001 | 1 | Magahi **hE_neg.p**, model `ha`, record 186769. Confirm whether negation is inflected, analytic or unavailable. The local table has `neg='y'` with `hE,hE` for persons 1, 2, 3 in singular then plural. Please supply six rows or the exact particle and attachment rule. |
| F001–F077 | 290 | Other noun bindings. Check Bhojpuri `lakaTo`, `x1`, `ladZikA`, `Gara`. Check Magahi `bahubA` versus `bahuvA`, `rAwa`, `laikavA`. Check Maithili `suwavAz` versus `suwazvA`, `brUne` versus `brune`, and `x2` and `x5`. Please provide a class key for numbered models and clarify whether spelling differences reflect distinct dialectal stems. |
| G001–G036 | 36 | Verb models `xe` and `le` in the requested Future, subj, kara, Infinitive_yeke and Gerund_ba categories and emphatic subcategories. Please supply irregular blocks or confirm restrictions. Are positions 17, 18, 20, 21, 22, 24 of Future and 9, 10, 12 of subj reserved? |
| H001–H011 | 11 | Bhojpuri and Magahi `saba` in Adj_case_e1 and `vihAna` in Advrb_e and Advrb_e1. Confirm the relationship to `bihAna`. Check Magahi `bAlikA` in all three Adj_f_vAlI classes and Maithili `kariyA` in the two emphatic Adj_m_vAlA classes. |

The workbook gives the exact category for every ID. The [text inventory](groups.tsv)
also lists same-language categories that use the referenced model name.
Those names are leads for review only.

## Preferred response

1. Please send original UTF-8 WX files or exact blocks with category headers,
   model names, ordered slots, reserved rows and the matching feature table.
   Keep each slash-separated variant intact. If available, include the dialect
   or region, restrictions and one sentence illustrating each distinction.
2. For a correction, give the original ID, corrected category and model,
   affected lemmas and whether the old reading remains valid. Distinguish
   unavailable data, intentionally empty slots and obsolete references.
3. Please confirm the meaning of numeric field 2 in the CSV, whether it
   affects dialect or paradigm selection, and whether repeated bindings
   need to retain separate source identities.
4. Please identify the release, contributor attribution and applicable
   permission terms for any additional material. We currently reference
   the Project Varanasi release by NLPRL, IIT (BHU), Varanasi, under
   [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Thank you for helping us preserve the original distinctions.
