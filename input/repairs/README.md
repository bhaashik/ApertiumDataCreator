# BMM source corrections

The original lexicons and paradigm files remain unchanged. The command-line
converter loads the TSV for each bundled paradigm directory. For direct Java
use, pass the same `BmmRepairs.forDirectory(paradigms)` instance to
`CSVLexiconReader`, `DotPFormatParadigmReader` and `ApertiumMonodixWriter`.
Default constructors use the input verbatim for these corrections.

Each line has four tab-separated fields. Comments describe the source evidence.

* `csv` replaces one exact malformed line before parsing.
* `header` corrects a model label in one category while retaining every
  surface variant in the original block.
* `ref` redirects an exact lexicon category and model to a documented model.
* `identity` reuses a category's sole invariant template. The audit checks
  that its only form equals its model, so the output is the input lemma.
* `alternate` identifies an additional spelling of the base within a model.
  For example, Maithili `asawru` retains both `aSawruye` and `asawruye`.
  Both supply the suffix `ye` to `bAkpatu`. WX is case sensitive, so there
  is no general case folding or approximate matching.

## Remaining gaps

[The unresolved reference list](unresolved.tsv) groups the 44,807 remaining rows
by language, category and model, with a one-based CSV record number and lemma
for each group. Missing categories account for 28,825 rows and missing models
within existing categories account for 15,982.

Counts refer to lexicon rows, including repeated references. The largest
groups require additional source material.

| Language | Before | Recovered | Unresolved |
|---|---:|---:|---:|
| Bhojpuri | 7,466 | 324 | 7,142 |
| Magahi | 8,776 | 75 | 8,701 |
| Maithili | 29,704 | 740 | 28,964 |
| Total | 45,946 | 1,139 | 44,807 |

* All three lexicons distinguish `Adv_Time_e1_wai` from `Adv_Time_e_wai`.
  The former has 22,239 references and no matching paradigm file.
* Maithili lacks `PstPerf_Plus_Aux_e1_yale.p` for 6,585 references.
  The separate `PstPerf_Plus_Aux_yale1.p` only supplies `jA` → `gela`.
* Maithili `Noun_f_e1.p` contains only `ladZikI`. The feature table calls
  for four slots. The only version in Git history (81a6dab) gives 5 singular
  direct, 18 plural direct and 4 singular oblique variants. There is no
  plural oblique row. The 8,649 unresolved references in this category
  concern other models. The missing slot is counted separately.
* Maithili has 5,964 references to `COMdZiyA` across the three
  `Noun_f_rednt` categories. None contains that model.

After compiling Java, run `bash tools/verify_monodix.sh --all` with
lttoolbox and Git LFS available. This regenerates the XML, compares it to
the saved dictionaries, compiles both directions and checks all distinct
inputs and their complete candidate sets. Each language's JSON report lists
repaired and unresolved groups, example CSV records, incomplete blocks and
conversion errors. Add `--strict` to also fail on unresolved or incomplete
source data.
