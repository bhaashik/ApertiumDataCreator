# Why Magahi lost 13 correct POS decisions

The [frozen ranker](../README.md) agreed with the mapped corpus tag on
1,386 of 1,449 eligible test positions (95.65%). Word majority matched
1,399 (96.55%). Context fixed 17 baseline errors and introduced 30.
These are changes in weak POS agreement. Only a human can determine
whether the preferred analysis is linguistically appropriate.

## Where the difference occurs

Each row counts distinct normalized sentence and token positions. Support
counts eligible training contexts for that spelling. Gains and losses are
paired against the word-majority baseline.

| Training support | Test positions | Gains | Losses | Net | Development net |
|---|---:|---:|---:|---:|---:|
| Unseen | 22 | 4 | 4 | 0 | +5 |
| 1–4 | 85 | 4 | 13 | −9 | −4 |
| 5–49 | 206 | 8 | 12 | −4 | 0 |
| 50 or more | 1,136 | 1 | 1 | 0 | −3 |

All 13 net losses fall on seen words with fewer than 50 eligible training
contexts. Among the changed class pairs, adverb versus postposition accounts
for five net losses and adjective versus verb for three. The adverb versus
postposition comparison gained two on development, so a rule forcing one
class here would be poorly supported. Test counts are retrospective.
No model variant was selected on test data.

## Controlled development checks

Retrained on the same 11,109 examples with six passes and seed 42 in each
run. The only change was the feature subset. Counts are out of 1,432
eligible development positions. The word-majority reference got 1,386.

| Perceptron features | Correct | Gains | Losses |
|---|---:|---:|---:|
| Bias and word | 1,376 | 10 | 20 |
| Bias, word and suffix | 1,376 | 9 | 19 |
| Full except word endings | 1,380 | 17 | 23 |
| Full except word pairs | 1,386 | 18 | 18 |
| Full | 1,385 | 20 | 21 |

Context helps relative to the word-only perceptron. Removing pair features
merely ties majority on development. The evidence points to weak support
and the learning rule as contributors. It does not isolate a single cause.

The [41 changed development positions](changes.tsv) include both directions
of change. The two margins add up to the model score of its chosen class
minus the score of the baseline class. Word margin includes bias, current
word and suffix. A negative value means neighbor evidence reversed that
preference. This occurred for 14 of 21 losses and 9 of 20 gains.

* **अब** has 75 adv, 24 bmm_avy and one post training label. All three
  losses above 49 observations involve this word. Neighbor evidence
  overrode the adverb preference each time.
* **अच्छा** at sentence start followed by a comma has both adj and
  bmm_avy labels in different sentences. The model sees the same local
  window in these cases. Wider context or annotation differences matter.
* The mapping pools conjunctions and interjections into bmm_avy and
  auxiliary and main verbs into bmm_v. Of 2,101 multi-POS development
  positions, 468 lack a mapped label, 39 have conflicting labels and 162
  lack the target class. The experiment cannot resolve those gaps.

Keep the baseline available. Use independent reviews of sparse words and
function-word contrasts in training data before testing any fallback,
wider window or relabeling policy. Report new evaluations on fresh held-out
contexts. Do not use the development error rows as training labels.

Reproduce from the versioned partitions with
`python3 -B tools/diagnose_magahi.py "$SENTENCES/context" /tmp/magahi-diagnosis`.
[Counts and ablations](diagnosis.json) include aggregate test diagnostics
for the original full model only.
