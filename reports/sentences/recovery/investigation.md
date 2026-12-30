# Where the auxiliary lexicon came from and which gaps to review first

## What the evidence establishes

The two local copies of `lex2.t` and the copy inside
`paradigms-bho.zip` are byte-identical to the [Project Varanasi matrix](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/blob/f8e59647f4c12c85461a33b6f5c59e7b46f81d2d/bhojpuri/morphological-paradigms-and-lexicon/paradigms/lex2.t).
The [May 2022 import](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/commit/58ce853277b0f2e7c0144d08656542f10a3a71e4)
predates local commits e7eeef5 and 64d8135. The ZIP entry carries a 2018-05-04
timestamp, which cannot establish authorship. The same Git blob appears in
[BMMMorphAnalyzer](https://github.com/bhaashik/BMMMorphAnalyzer/tree/d31284ae865681191e72b932757a28e5165d37d8).
These copies provide one line of evidence. Git blob ID
`04a57334ca277df56cdf704aa1ca5b7c1fc253f0` and [SHA-256](investigation.json)
identify the file.

The [source README](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/blob/f8e59647f4c12c85461a33b6f5c59e7b46f81d2d/README.md)
credits the Project Varanasi researchers and annotators at NLPRL, IIT (BHU),
Varanasi. It specifies non-commercial research use under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Preserve attribution, source terms and a record of changes for derivatives.
The release provides no separate author, dialect assignment or explanation
of the matrix's relationship to dict.final.txt. Its file location alone
cannot establish that all entries were curated for Bhojpuri.

[Column comparison](matrix.tsv) counts distinct non-NW triples of headword,
category and model against the literal primary CSV and local paradigm headers.

* 13,382 of 28,657 distinct headwords also appear in dict.final.txt.
* 19,390 of 35,424 triples have a local category and model. Only 5,426
  triples recur verbatim in the primary lexicon.
* For subj and Future, 1,193 of 1,233 bindings each recur exactly.
  For Noun_m the figure is 1,072 of 13,630. The hE and WA columns use
  eponymous models, and Adj_const has 5,865 bindings without local models.
  These Hindi-like conventions suggest a legacy inventory. Its specific
  predecessor remains unverified.

Keep the auxiliary readings opt-in. Prioritize review of triples with
matching local models and multiple independent contexts. A shared spelling
alone cannot settle gender, paradigm or sense.

## Remaining words

Each list ranks the 50 most frequent WX forms after excluding both forms of
optional recovery. Together they account for **35,586 of 168,085** uncovered
positions. Context examples show the first occurrence with the most frequent
corpus tag. Line numbers refer to the bundled POS file. Groups count distinct
normalized sentences. Raw counts use whitespace boundaries in each language's
*-all.txt and may overlap the POS corpora. The spelling tables use all tagged
positions before exclusions. A dash in the analysis column means no exported
reading in those records, including cases requiring script review.

| Language | Positions in top 50 | Exact UD hits | Exact Apertium hits | Additional evidence |
|---|---:|---:|---:|---|
| [Bhojpuri](bhojpuri-priority.tsv) | 11,013 | 41 | 19 | [Spellings](bhojpuri-spellings.tsv), [contrasts](bhojpuri-contrasts.tsv) |
| [Magahi](magahi-priority.tsv) | 12,029 | 34 | 22 | [Spellings](magahi-spellings.tsv), [contrasts](magahi-contrasts.tsv) |
| [Maithili](maithili-priority.tsv) | 12,544 | unavailable | unavailable | [Spellings](maithili-spellings.tsv), [contrasts](maithili-contrasts.tsv) |

Hits count surface types in the pinned UD files and [upstream comparison](../../apertium/README.md).
UD labels and Apertium readings remain separate evidence. The contrast tables
match deduplicated sentences of five or more tokens differing at just one
position. Some pairs are unrelated substitutions or transcription errors.
No dialect geography is inferred from an unlabelled sentence.

### Bhojpuri

* **रहे** occurs 1,785 times. UD gives रह as both AUX (33) and VERB (3).
  Grierson item 134 records Southern *rah(ᵃl)ē* and Northern *rah(ᵃl)as*
  for “he was”. Review रहे alongside रहले while preserving the possible
  auxiliary and main verb functions. Copying all रहले features would
  assign person and gender without sufficient evidence.
* **ई** and **इ** alternate in two complete sentence frames. Both have
  pronoun and demonstrative uses in the POS data. UD has 56 DET tokens
  for ई while upstream Apertium lists noun readings. Review a separate
  long-vowel entry alongside the local short form. Avoid global vowel folding.
* **एगो** has 761 QC tokens and UD has 34 NUM and one DET. The upstream
  expression एगो और cannot establish a standalone reading. For **होखे**,
  preserve competing UD lemmas हो, होख and होखा for review alongside
  Apertium's बानी analysis.

### Magahi

* **आउ** is the strongest conjunction candidate. Local CC accounts for
  2,065 of 2,141 positions, UD has 138 CCONJ tokens plus three other uses,
  and upstream gives āu&lt;cnj&gt;. Grierson item 114 records *au* and
  *ǎǔr* for “and”. Local आउर already has a Conjctn binding under Aura.
  अउ has 18 CC tokens and an existing adjective reading. Review separate
  spellings and preserve that reading even if a conjunction is added.
* **नञ्**, **नञ**, **नइ** and **नय** have 315, 98, 201 and 51 NEG
  annotations respectively. नइ already has an emphatic adverb reading.
  Evaluate negation separately from orthographic equivalence.
* **हथ** has auxiliary and main verb uses. Item 131 records *hat’in*
  in a plural context. The existing हथिन readings include honorific and
  plural alternatives. The shorter form requires its own agreement evidence.

### Maithili

* **छथि**, **छथिन्ह** and **छथिन** have 562, 259 and 12 auxiliary
  tags plus main verb uses. Items 128 and 131 distinguish singular and
  plural copular contexts with several alternatives. The local hE.p
  includes अछि but cannot assign honorific or number features to this set.
* **टा** occurs after a numeral in “एहिमे 58 टा महिला उम्मीदवार”.
  Both CL and RP are frequent. Keep the single token एकटा distinct.
  **हुनका** has 561 PRP tags. The genitive readings of हुनकर do not
  establish the case of हुनका.
* **स** and **भ** need a transcription review. Raw counts are 11 and 55,
  while सँ and भऽ occur 1,736 and 1,209 times. Check nasalization and
  avagraha against aligned source lines before proposing substitutions.

Historical forms above are from the [digitized Linguistic Survey of India](https://github.com/lexibank/lsi/blob/133bcfcc416933d686ab0d111b693f7e47c7a7fa/cldf/forms.csv),
items 114, 128, 131 and 134. They support comparison across varieties
without establishing a one-to-one mapping to modern WX.

## Reproduction

Use the [sentence verification workflow](../README.md) for baseline JSONL.
Obtain the pinned [BHTB](https://github.com/UniversalDependencies/UD_Bhojpuri-BHTB/blob/437892516af811c92df320b4c66801e5c7efea06/bho_bhtb-ud-test.conllu)
and [MGTB](https://github.com/UniversalDependencies/UD_Magahi-MGTB/blob/1cf15e349c236f6e6100796d92d74baa9cae26d3/mag_mgtb-ud-test.conllu)
files from Universal Dependencies (CC BY-SA 4.0). The script verifies both
Git blob IDs. Counts include duplicate treebank tokens and are descriptive.
Keep these test data out of model training and evaluation decisions.

```bash
python3 -B tools/investigate_unknowns.py "$SENTENCES" "$BHTB" "$MGTB"
```

## Maithili restoration trial

The Project Varanasi release places Maithili .p files under `lexicon/`.
Its [PstPerf_Plus_Aux_e1_yale.p](https://github.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/blob/f8e59647f4c12c85461a33b6f5c59e7b46f81d2d/maithili/morphological-paradigms-and-lexicon/lexicon/PstPerf_Plus_Aux_e1_yale.p)
has been restored to the active local paradigm directory. The other 120 .p files
and dict.final match by Git blob ID. The restored category has ten models
and 184 slash-separated alternatives across their single feature slots.
The local feature table already supplies `v yale yA emph1`.

After building the Java classes, run `bash tools/trial_maithili.sh`.
The script verifies both the file and the lexicon by Git blob ID, regenerates
in a temporary directory, compiles both directions, runs the exhaustive audit,
and checks the seven formerly unknown spellings below. The trial leaves the published profiles untouched.

| WX surface | Corpus spelling | Positions | Lemma |
|---|---|---:|---|
| pahuzcalahUz | पहुँचलहूँ | 11 | pahuzca |
| bEsalo | बैसलो | 2 | bEsa |
| xabocalO | दबोचलौ | 2 | xaboca |
| xeKalahUz | देखलहूँ | 2 | xeKa |
| BetalO | भेटलौ | 1 | Beta |
| uTalO | उठलौ | 1 | uTa |
| liKalo | लिखलो | 1 | liKa |

These 20 positions are outside the top 50. Eighteen carry VM and two are
untagged. Both profiles now include the 20 positions in their baseline analyses.
The Maithili corpus gained 186 candidate readings in all, including new
alternatives on already recognized tokens. The incomplete Noun_f_e1 block remains unchanged.

The [trial audit](maithili-trial.json) resolved all 6,585 references in
this category. Unresolved Maithili references fell from 28,964 to 22,379.
All 5,399,140 analyzer inputs and 1,694,095 generator inputs matched the
expected sets in the legacy profile. The audit found zero conversion errors.

### Integrated release checks

The [source audit](../../../output/audit/maithili.json) for each profile
reproduces the trial report byte for byte. Relative to commit `4b65e26`,
both XML files gained ten paradigm definitions and 6,585 entries. Removing
these additions and aligning renumbered internal paradigm identifiers
reproduced the previous XML exactly. The number of distinct lemma strings
remains 127,243.

The [profile comparison](../../notation/maithili-profiles.json) counts
11,247,216 distinct surface–analysis pairs, up by 81,782. The additional
78,441 analyzer inputs and 6,584 generator inputs are distinct keys.
Repeated lexicon rows and shared surfaces need not add distinct keys.
