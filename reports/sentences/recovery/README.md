# Unknowns in the v1.3 POS corpora

[Machine-readable totals](summary.json) and frequency tables cover all baseline
unknowns. Counts are token positions, including repeated sentences. The tables
group identical WX strings, preserve the corpus POS histogram and show exact
primary lexicon references. Empty binding columns mean no matching headword.
The scope excludes empty fields and tokens flagged for script review.

| Frequency table | Unknown | Auxiliary lexicon | In verified two-token spans | Union | Still uncovered |
|---|---:|---:|---:|---:|---:|
| [Bhojpuri](bhojpuri-unknown.tsv) | 63,995 | 15,796 | 971 | 16,487 | 47,508 |
| [Magahi](magahi-unknown.tsv) | 55,005 | 0 | 391 | 391 | 54,614 |
| [Maithili](maithili-unknown.tsv) | 66,223 | 0 | 240 | 240 | 65,983 |
| Total | 185,223 | 15,796 | 1,602 | 17,118 | 168,105 |

Of the Bhojpuri positions, 280 have both kinds of evidence. A span covers
the expression as a whole. It does not license a standalone reading for either
component. These are candidate counts. Contextual correctness remains untested.

## Source evidence

* No unknown WX word is an exact standalone variant from a populated, mapped
  slot in that language's .p files. Model headers are excluded. The archived
  Bhojpuri .p files have the same whitespace-separated data. The three
  dict.final copies match their respective lexicon.txt files byte for byte.
* The [Bhojpuri supplement](bhojpuri-lex2.tsv) uses the auxiliary matrix in
  input/bhojpuri/morphological-paradigms-and-lexicon/paradigms/lex2.t.
  Each evidence field identifies the lemma line, category, model and actual
  .p variant. Require the same category and model in the local .p file, a
  matching suffix for each edit and an exact unknown surface in the corpus.
  Split slash variants before applying edits. For example, line 30954 binds
  loga to Noun_m/Gara. The four slots give three readings of लोग (1,033
  occurrences) and one plural oblique reading of लोगन (253). Other matches
  include बात (547) and समाज (409). The matrix includes categories outside
  the primary inventory and has uncertain provenance. Keep its readings
  optional. Even a matching inflection can coincide with an unrelated word.
* [Bhojpuri](bhojpuri-spans.tsv), [Magahi](magahi-spans.tsv) and
  [Maithili](maithili-spans.tsv) spans use only adjacent tokens with an
  unknown component. Try literal ZWNJ and underscore boundaries. Require
  exact analysis in both profiles and generation back to the joined form
  for every reading. Count each matched spelling once per occurrence,
  regardless of how many analysis rows share its count. Magahi Pro_a.p
  line 76 lists sabake/sabaZWNJke. This supports सब के (62 occurrences),
  while the model header saba alone cannot supply a missing bare form.
  Maithili examples include भारत सरकार and एहि ठामक.

## Priority gaps

Bhojpuri रहे (1,785), ई (959) and एगो (876), Magahi आउ (2,141) and ई
(700), and Maithili छथि (879), टा (599) and हुनका (568) lack a verified
standalone analysis here. The Magahi corpus labels 2,065 occurrences of आउ
as CC, useful evidence for review but insufficient for a paradigm binding.
Do not merge short i and long I, borrow a neighboring language's entries or
infer a complete morphological bundle from POS. Maithili प्रति (121) points
to the absent rAwi model in Noun_f and its emphatic categories. The distinct
rAwa and sakwi models cannot establish which paradigm was intended.

## Reproduce and use

Follow the [build instructions](../README.md) and run
`bash tools/verify_sentences.sh`. The printed temporary directory contains
recovery/bhojpuri-lex2.dix and its lr and rl binaries. The verifier checks
all 4,977 distinct supplemental pairs in both directions, and compares the
regenerated reports to this directory. To rerun just the audit on existing
baseline JSON Lines files, use

```bash
python3 -B tools/unknowns.py "$SENTENCES" "$EXTENDED" "$LEGACY" /tmp/recovery
printf 'लोग लोगन ओकरा के\n' | python3 -B tools/sentence_candidates.py "$EXTENDED" bhojpuri --recover
```

The optional supplemental array uses zero-based start and exclusive end
token offsets. Preserve overlapping matches and original token readings.
The base status and stderr statistics stay unchanged. The lookup tables
cover the observed corpus spellings only. They do not generalize to unseen
forms. When evaluating on held-out sentences, derive the supplement on
training data alone to avoid vocabulary leakage.

See the [provenance investigation and ranked review](investigation.md) for the upstream source, dialect evidence and Maithili trial.
