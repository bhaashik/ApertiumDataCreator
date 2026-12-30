# Nominal variation and analyzer-only experiment

**Decision.** Keep the production dictionaries, feature tables and generators unchanged. Test a separate [47-reading list](nominal-pilot.tsv) at lookup time. One Bhojpuri reading has same-word support in a treebank. The 46 Magahi readings have Apertium support and only pattern-level evidence from independent references. No region is assigned to any individual candidate. The other 102 conflicting pairs remain outside the experiment.

The [original review](nominals.md) gives the BMM evidence for all 149 conflicts. [UD token matches](ud-nominals.tsv) record sentence and token IDs, lemmas and morphological features for follow-up. Exact spelling and POS matches do not guarantee the same sense. An unattested alternative remains possible.

## Magahi

* Grierson's survey records both suffixes and separate plural words. In the Magahi column, item 82 gives both *g’ōṛan* and *g’ōṛā sab* for horses. Items 79 and 83 also show alternatives. Our analyzer already returns both direct and oblique plural for `GodZana`. These vocabulary prompts do not identify syntactic case.
* Grambank codes productive morphological plural and separate plural marking (GB044, GB318), citing Sheela Verma, “Magahi” (2003), pp. 507–508. Its GB046 discussion of Anil Chandra Sinha, *Phonology and morphology of a Magahi dialect* (1966), p. 135, also distinguishes associative meaning. Do not treat every group expression as an ordinary count plural.
* The [UD Magahi development data](https://github.com/UniversalDependencies/UD_Magahi-MGTB/blob/1cf15e349c236f6e6100796d92d74baa9cae26d3/mag_mgtb-ud-test.conllu) mark परियन (s1628, token 3) and ठगवन (s1994, token 1) as nominative plural subjects. These are examples of final न in that function. Neither is one of the 46 spellings, and the latter has an identical surface and lemma in UD. Neither proves a general suffix rule. No exact noun token matched those 46 spellings in this snapshot.
* Apertium accepts both cases for each of the 46. The pilot adds only the precise direct plural counterpart to an existing oblique reading. The retained gender and person come from BMM. Do not infer that upstream supplies those features. Do not extend the rule to every noun under Gara and rAwa. Homographs such as फलन and हजारन require context, and the local POS evidence includes non-noun uses.

## Bhojpuri

Grierson distinguishes Northern and Southern Standard Bhojpuri. In item 90 the northern response is *kuttan* and the southern response is *kūkur sab*. The noun also differs. Item 91 offers a closer comparison, *kuttin* versus *kuttī sab*. Both varieties give *g’ōṛan* in item 82. Items 98–101 illustrate varying adjective choices, including southern *niman* across gender and number. These historical observations argue against projecting one paradigm onto every variety. They cannot geographically locate individual modern tokens.

Grambank GB051, GB321 and GB170, citing Shaligram Shukla, *Bhojpuri Grammar* (1981), pp. 68–75 and 84–87, support lexical gender and the possibility of adjective agreement. They do not require every adjective to overtly agree. Direct comparison with [Bhojpuri BHTB](https://github.com/UniversalDependencies/UD_Bhojpuri-BHTB/blob/437892516af811c92df320b4c66801e5c7efea06/bho_bhtb-ud-test.conllu) yielded 30 noun tokens across 14 disputed spellings.

| Evidence | Disposition |
|---|---|
| मदद has masculine nominative singular in BHTB f2-41 and f3-39, token 8. The same sentence appears twice. Apertium also has this reading and feminine readings. | Add only the masculine singular direct candidate to the experiment. Retain all three local feminine analyses. One repeated compound example cannot establish a dialect boundary. |
| भाव is masculine in f1-8 and f1-28. जगह is feminine in f2-36 and f3-34. जान is feminine in f1-33. | These observations favor BMM gender. Keep it. UD accusative does not automatically establish BMM oblique. |
| आदि, फेर and लइका have differing gender annotations. Single-token plural readings cannot be established by singular examples of भरोसा or टाइम. | Leave these open. Check sense, agreement and annotation quality in varied contexts. |
| Neither disputed adjective had an exact adjective hit in this treebank. | Retain पुरनका and बड़ा as supplied. Avoid inventing feminine slots or adding gender to the 98 underspecified pairs. |

## Maithili

Grambank GB044, GB318, GB051 and GB170 summarize Ramawatar Yadav, *A Reference Grammar of Maithili* (1996), pp. 63–70, including restrictions on agreement in formal and literary styles. Grierson items 79, 82 and 83 illustrate *lokᵃni* and *sab’*. Keep the inherited BMM labels for reversibility. Neither these generalizations nor a neighboring language supplies the missing emphatic plural oblique row for `ladZikI`. There are no experimental additions for Maithili.

## Sources and limits

The grammar page references above are **secondary citations** from the [Grambank coded observations](https://github.com/grambank/grambank/blob/37f73da55cf8b426c82383f46a972bc59ce6cf76/cldf/values.csv) and [bibliography](https://github.com/grambank/grambank/blob/37f73da55cf8b426c82383f46a972bc59ce6cf76/cldf/sources.bib), language IDs bhoj1244, maga1260 and mait1250. The full grammars were unavailable. Historical forms were checked in G. A. Grierson (1928), *Linguistic Survey of India. Comparative Vocabulary*, [CLDF v1.1](https://doi.org/10.5281/zenodo.23216028), [forms](https://github.com/lexibank/lsi/blob/v1.1/cldf/forms.csv), CC BY 4.0. The two linked Universal Dependencies treebanks are CC BY-SA 4.0. The derived UD token table is shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), restricted to matching tokens and fields. See the upstream repositories for contributors. Magahi uses a development snapshot. Neither treebank provides speaker-level dialect evidence for these disputed forms. The upstream Apertium comparisons and licensing are described [here](../apertium/README.md).

## Use and verification

Use the directory printed by `bash tools/verify_monodix.sh --extended`. From the project root with lttoolbox activated, run

```bash
printf 'Garana\n' | python3 -B tools/nominal_pilot.py "$extended" magahi
printf 'maxaxa\n' | python3 -B tools/nominal_pilot.py "$extended" bhojpuri
EXTENDED="$extended" python3 -B tools/test_nominal_pilot.py
```

The opt-in command takes one WX surface per line. It unions candidates with the existing analysis, records new readings under `experimental` and emits null for unknown dialect. It refuses a missing prerequisite reading. The ordinary analyzer and generator are untouched. Keep experimental readings separate from gold labels. The tests check preservation over the 685 pilot rows plus controls, every addition and the absence of each new pair from generation.

To regenerate the reference tables after the [source trace](nominals.md), run `python3 -B tools/nominal_references.py PATH_TO_BHTB.conllu PATH_TO_MGTB.conllu` on the linked files. Surface matching uses NFD and noun or adjective POS. Review the pinned sentence evidence before changing the list. A production decision requires independent examples with region, register, sense and syntactic context.
