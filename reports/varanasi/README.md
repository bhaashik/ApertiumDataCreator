# Project Varanasi source gaps after the Maithili restoration

**No additional complete paradigm or missing slot was found.** The active
362 paradigm files and three primary lexicons match the [Project Varanasi
release](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/tree/f8e59647f4c12c85461a33b6f5c59e7b46f81d2d)
byte for byte. Across all 11 commits reachable from that revision each of
those paths has only one blob, and no older .p path disappeared. The public
fork under rashiranjan22 also pointed to the same revision when checked.
This leaves open the possibility of unpublished working files.

## Unresolved lexicon rows

The [group inventory](groups.tsv) checks the first record, lemma and count
of each unresolved binding against the original CSV after the documented
[parsing repairs](../../input/repairs/README.md). Distinct bindings count
each language, lemma, normalized category and model once. The last two
columns identify other categories with the same model name and the number
of local feature rows for the requested category. A header in another
category cannot establish the required inflection.

| Language | Groups | Rows | Distinct bindings |
|---|---:|---:|---:|
| Bhojpuri | 38 | 7,142 | 7,142 |
| Magahi | 33 | 8,701 | 8,701 |
| Maithili | 107 | 22,379 | 18,965 |
| Total | 178 | 38,222 | 34,808 |

* **22,239 Adv_Time_e1_wai rows.** Every row has a corresponding
  Adv_Time_e_wai row with the same lemma and model in that language,
  including multiplicity. None of the three source trees supplies the e1
  file. The [local feature specification](../../input/B_M_M_Word-generation-ver-1.9.0.formatted-structured-for-csv-for-dix-generation.md#L5682)
  specifies emph for the e category and supplies no e1 table. Mapping both
  to e would erase the distinction. One additional missing-category row
  is Magahi hE_neg, model ha.
* **8,649 Maithili Noun_f_e1 rows** reference 18 absent models. BAsA,
  Orawa and rAwa account for 7,177. Recovering just the fourth slot for
  ladZikI would resolve none of these rows.
* **5,964 Maithili COMdZiyA rows** represent 4,473 distinct bindings
  across three feminine categories. Noun_f_e_rednt and Noun_f_rednt_e
  normalize to the same category, accounting for 1,491 repeated rows.
  No Maithili paradigm has the model header. Preserve both source labels.
* The other **1,370 rows** include that Magahi hE_neg row, Maithili
  rAwi in Noun_f and Noun_f_e (516 each), and possible spelling
  differences. For example, Maithili uses suwavAz in Noun_m_rednt
  and Noun_m_rednt_e, whereas the corresponding e1 header is suwazvA.
  Its variants also move the nasal marker. Review the 12 bindings with
  a speaker before treating this as a header typo. Likewise Magahi
  bahubA and bahuvA differ in the stem. No global spelling substitution
  or cross-language borrowing was applied.

## Incomplete Maithili Noun_f_e1

The [original file](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/blob/286b19d405c8031534d7b9e7396abc7667abebf5/maithili/morphological-paradigms-and-lexicon/lexicon/Noun_f_e1.p)
was added on 24 November 2023. Its 431 bytes end after the third row of
ladZikI. The [feature order](../../input/B_M_M_Word-generation-ver-1.9.0.formatted-structured-for-csv-for-dix-generation.md#L154)
requires four rows. **8,095 bound records covering 6,448 different lemmas**
use the partial model. These records are separate from the unresolved rows.

| Slot | Number and case | Explicit alternatives |
|---|---|---:|
| 1 | Singular direct | 5 |
| 2 | Plural direct | 18 |
| 3 | Singular oblique | 4 |
| 4 | Plural oblique, emph1 | Missing |

Of 77 models across five related Maithili tables, 75 have equal direct and
oblique plural sets. Two counterexamples matter. Noun_m_e1 ladZikA has
24 direct and 16 oblique variants. Noun_f_e BAsA has 12 in each set
but changes nasal spelling between them. Neither analogy licenses copying
slot 2 into slot 4. The missing legacy sequence is
`<n><f><pl><3><o><emph1>`.

Only three of the 116,036 distinct slot 2 surfaces produced by the existing
suffix rule matched [whole tokens](plural-hits.tsv) in the original combined
raw, POS and chunked corpora. All three also occur under slot 1. The
[POS file](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/blob/f8e59647f4c12c85461a33b6f5c59e7b46f81d2d/maithili/pos-tagged/maithili-pos-tagged-ver-1.3.txt)
labels कनिओ JJ once and QF twice, and पढ़ाइयो VM once. कनियो occurs only
in the raw sample. None establishes plural oblique case. The search uses
whitespace tokens for raw text and second tab fields for annotated text,
preserving ZWNJ. It excludes multi-token reconstructions and spelling
guesses. The corpora overlap and counts are reported separately.

## What to request from the source team

Prioritize the three Adv_Time_e1_wai tables with their feature mapping,
the complete Maithili Noun_f_e1 table including the final ladZikI row,
and the COMdZiyA blocks for all three feminine categories. Ask for dialect
labels and explicit confirmation of whether any missing slots are deliberately
empty. Continue exposing all attested alternatives in the meantime.

## Reproduce

From this repository's root, use a full clone with the pinned revision.
The [audit](../../tools/audit_varanasi.py) reads Git objects directly.
[Summary](summary.json) and TSVs are derived from Project Varanasi,
NLPRL, IIT (BHU), under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

```bash
git clone --no-checkout https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources.git /tmp/varanasi-source
python3 -B tools/audit_varanasi.py /tmp/varanasi-source
```

## Team review

Use the [request letter](team-request.md) with the [editable workbook](requests.xlsx). To create a fresh blank workbook, install XlsxWriter and run `python3 -B tools/varanasi_requests.py /tmp/requests.xlsx`. Save returned answers separately.
