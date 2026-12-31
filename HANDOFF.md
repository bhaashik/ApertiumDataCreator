# Continuing BMM morphology in Codex Cloud

The project builds reversible Apertium dictionaries for Bhojpuri, Magahi and Maithili. The next milestone is human adjudication of contextual readings. No human decisions have been collected in this snapshot.

## Transfer to another Business seat

1. In the intended Business workspace, confirm that the member can use Codex and select the environment for [bhaashik/ApertiumDataCreator](https://github.com/bhaashik/ApertiumDataCreator). If unavailable, ask the workspace or environment owner to grant access where supported, or create a new environment for the same repository using the setup below. Have the member authorize their own GitHub connection with repository and LFS read access. Publishing also requires write access. Never transfer tokens, SSH keys, secret values or browser sessions.
2. Start a task from master. Check the checkout before changing anything. The published base at handoff was 73831a62ecbeeb569a8117c991e3cad2b4265c88. Local commit 60d16be adds the review data and Magahi diagnosis. This document follows it. Chat history, working files and build caches may be absent on another seat.
3. If HANDOFF.md and tools/morph_review.py are already on the selected branch, skip the bundle. Otherwise upload BMM-handoff.bundle from the transfer package to the new task and use its actual absolute path below. The incremental bundle requires the base commit. Fetch full history first if the checkout is shallow and lacks the base. Use a clean working tree. This creates a separate branch and leaves master unchanged.

```bash
git status -sb
git ls-remote origin refs/heads/master
bundle=/absolute/path/BMM-handoff.bundle
git bundle verify "$bundle"
git fetch "$bundle" refs/heads/work
git switch -c bmm-continuation FETCH_HEAD
git log -3 --oneline
```

If master has advanced, review the intervening commits before integrating. The bundle contains source changes, reports and blank workbooks. GitHub supplies the base repository and LFS objects. No cloud machine image is required.

## Rebuild from a clean checkout

Use Bash at the repository root. Allow setup access to GitHub, Git LFS and the package repositories. An Ubuntu 24.04 setup with package installation privileges can use the following commands (omit sudo as root). The original machine used JDK 21. The verifier uses lttoolbox directly.

```bash
sudo apt-get update
sudo apt-get install -y git git-lfs openjdk-21-jdk-headless apertium lttoolbox lttoolbox-dev python3 python3-openpyxl python3-xlsxwriter
git lfs install --local
git lfs pull --include='output/*-monodix.dix,output/hindi-extended/*-monodix.dix'
python3 -c 'import openpyxl, xlsxwriter'
command -v lt-comp lt-proc
```

If the active Python is separate from system Python, install openpyxl and XlsxWriter in its virtual environment. Run the [README build block](README.md#building-the-project) including JUnit. It fetches Sanscript separately. Check that lib/sanscript-source is at ef3ff1eebb749480cfd6ab3394baa008aa06753a even if cached. Recompile after Java changes.

On the original machine only, `source /workspace/.apertium/activate` enables the locally installed binaries. Its verify-all.sh wrapper runs only one profile per call. Prefer the repository command below for complete verification. Run it after initial setup and morphology changes. Allow temporary disk space for six dictionaries and twelve FSTs.

```bash
set -eo pipefail
run=$(mktemp -d)
TMPDIR="$run" bash tools/verify_profiles.sh 2>&1 | tee "$run/build.log"
export LEGACY=$(sed -n '1s/^Outputs and source audit reports in //p' "$run"/profiles.*/--all.log)
export EXTENDED=$(sed -n '1s/^Outputs and source audit reports in //p' "$run"/profiles.*/--extended.log)
export SENTENCES=$(sed -n 's/^Candidate records and reports in //p' "$run/build.log")
test -s "$SENTENCES/context/manifest.json"
python3 -B -m unittest discover -s tools -p 'test_*.py'
```

Keep these paths for the current shell. Temporary files can disappear between tasks. Expect 27 Python tests with zero skips at this snapshot. Five can silently skip without both FST directories. For a snapshot comparison the source verifier can also compare against LFS pointers. Compiling published files directly requires actual LFS content. The [morphology workflow](.github/workflows/morphology.yml) runs lightweight checks on matching PRs. Manually dispatch it for compiled snapshot checks. A master push alone does not run those checks.

## Decisions to preserve

- Treat slash-separated forms in .p files as dialectal variants. Preserve separate entries, correct stems and feature alignment. Retain every licensed analysis and generation alternative. Ranking must leave the candidate set intact.
- Keep legacy and Hindi-extended profiles losslessly aligned. Check [source audits](output/audit/), [notation evidence](reports/notation/) and [Apertium comparisons](reports/apertium/). Investigate mismatches before updating snapshots.
- Outstanding source questions, including incomplete Maithili Noun_f_e1.p, are in the [Varanasi request](reports/varanasi/team-request.md) and [spreadsheet](reports/varanasi/requests.xlsx). Record provenance for corrections. Never infer missing forms from frequency alone.
- [Magahi diagnosis](reports/sentences/ranking/magahi/README.md) found 17 gains and 30 losses against weak POS labels. Nine net losses came from spellings seen 1–4 times. Removing pair features tied the baseline on development data. Keep the frozen model and test set intact. Use development data for tuning.

## Next session

Give independent reviewers only the [guide](reports/sentences/review/README.md) and their language's blank XLSX. There are 120 training contexts per language, 1,150 total readings and 48 unknown targets. Keep manifests and diagnostics separate. Follow the [coordinator protocol](reports/sentences/review/coordinator.md) to validate two returns, adjudicate disagreements and import decisions outside the checkout. Keep multiple valid readings. Preserve uncertain and missing cases for investigation. The existing POS ranker does not ingest those labels automatically.

Suggested opening prompt for the new seat

> Read HANDOFF.md and inspect Git status. Confirm the review files and run both profile checks for all three languages. Report any skips or audit drift. If reviewed workbooks are available, validate them using the coordinator protocol. Otherwise prepare an evaluation plan for ranking complete readings using adjudicated labels, keeping the frozen splits and all FST alternatives. Do not invent annotations or publish changes.
