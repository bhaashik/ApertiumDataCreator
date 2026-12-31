# Bhaashik Morphological Analysis API

[Codex Cloud handoff and current research status](HANDOFF.md)

A comprehensive Java API for morphological analysis and generation, with support for multiple Indic languages and output formats including Apertium monodix (for FST-based analysis/generation).

## Overview

This API provides a complete framework for:
- **Morphological Analysis**: Analyzing word forms to extract lemma + morphological features
- **Morphological Generation**: Generating inflected forms from lemma + features
- **Data Conversion**: Converting linguistic data from various formats
- **FST Integration**: Exporting to Apertium monodix format for compilation to FSTs

## Dependencies

- **Java 17+** - Required for compilation and execution
- **Sanscript Java** - For WX notation and Indic script transliteration
  - Repository: https://github.com/indic-transliteration/sanscript.java
  - Compiled into `bin/` by the commands below
- **JUnit 4.13.2** - For running unit tests (included in `lib/`)
- **Hamcrest 1.3** - For test assertions (included in `lib/`)

## Building the Project

```bash
# From the repository root, use Bash and JDK 17+.
if [ ! -d lib/sanscript-source ]; then
    git clone https://github.com/indic-transliteration/sanscript.java lib/sanscript-source
    git -C lib/sanscript-source checkout --detach ef3ff1eebb749480cfd6ab3394baa008aa06753a
fi
java -m jdk.compiler/com.sun.tools.javac.Main -encoding UTF-8 -d bin -cp 'lib/jackson-annotations-2.19.0.jar:lib/jackson-core-2.19.0.jar:lib/jackson-databind-2.19.0.jar:lib/jackson-dataformat-xml-2.19.0.jar:lib/junit-4.13.2.jar:lib/hamcrest-core-1.3.jar' lib/sanscript-source/src/main/java/com/wellebee/sanskrit/Sanscript.java $(find src test -name '*.java')
java -cp 'bin:lib/junit-4.13.2.jar:lib/hamcrest-core-1.3.jar' org.junit.runner.JUnitCore bhaashik.morph.MonolingualDictionaryTest bhaashik.morph.MorphologicalUnitTest bhaashik.morph.StemExtractionTest bhaashik.morph.TAMMapperTest bhaashik.morph.WXConverterTest bhaashik.morph.CSVLexiconReaderTest bhaashik.morph.MonodixConversionTest
```

**Note:** On Windows, use semicolons (`;`) instead of colons (`:`) in classpaths.

## Architecture

### Core Components

#### 1. Data Model (`bhaashik.morph.model`)
- **`MorphologicalUnit`** - Represents single-word or multi-word morphological units
- **`MorphologicalAnalysis`** - Single analysis with lemma, features, probability, frequency
- **`MonolingualDictionary`** - Maps word forms to analyses (supports ambiguity)
- **`ParadigmCategory`** - Represents paradigm categories (e.g., Noun_m, Verb_Past)
- **`SpecificParadigm`** - Specific paradigm for a lemma with word forms
- **`FeatureStructure`** - Morphological features (category, gender, number, person, case, vibhakti, TAM)
- **`LexiconEntry`** - Lexicon mapping from lemma to paradigm category

#### 2. I/O Layer (`bhaashik.morph.io`)

**Readers** (Input):
- **`ParadigmReader`** - Interface for reading paradigm data
  - `DotPFormatParadigmReader` - Reads .p format files
- **`FeatureStructureReader`** - Interface for reading feature structures
  - `MarkdownFeatureStructureReader` - Reads markdown format (ApertiumDataCreator-part-*.md)
- **`LexiconReader`** - Interface for reading lexicon data
  - `CSVLexiconReader` - Reads CSV format lexicon files

**Writers** (Output):
- **`DictionaryWriter`** - Interface for writing morphological dictionaries
  - `ApertiumMonodixWriter` - Exports to Apertium monodix XML format

#### 3. Algorithms (`bhaashik.morph.algorithm`)
- **`StemExtractionStrategy`** - Interface for stem/affix extraction
  - `LongestCommonPrefixStrategy` - LCP algorithm (for suffixing languages)
  - `LongestCommonSubsequenceStrategy` - LCS algorithm (for complex morphology)

#### 4. Utilities (`bhaashik.morph.util`, `bhaashik.morph.encoding`)
- **`TAMMapper`** - Cross-language TAM (Tense-Aspect-Mood) mapping
- **`WXConverter`** - WX notation ↔ Devanagari/Indic scripts encoding conversion (powered by Sanscript library)

## Input Data Format

### 1. Paradigm Files (.p)
Format:
```
ParadigmCategoryName
lemma1
wordform1_1
wordform1_2
...
lemma2
wordform2_1
wordform2_2
...
```

Example from Bhojpuri Advrb_e.p:

```
Advrb_e
aba
abbai/abai/aBI/abahi/abahI
kala
kalai/kAlhai/kalE/kAlhE
```

### 2. Feature Structure Files (Markdown)
Format:
```markdown
ParadigmCategoryName
<fs af='lemma,cat,gen,num,per,case,vibh,tam' attr='value'>
surface_form_in_target_language

<fs af='...'>
surface_form
```

Example:
```markdown
Noun_m
<fs af='XX,n,m,sg,,d,0,0'>
घर

<fs af='XX,n,m,pl,,o,0,0'>
घरों
```

### 3. Lexicon File (CSV)
Format: `"lemma","field2","specific_paradigm","paradigm_category","meaning","author"`

Example:
```csv
"घर","1","Gara","Noun_m","house","Author"
"लड़का","1","ladZikA","Noun_m","boy","Author"
```

### 4. TAM Mapping File (Optional)
Maps TAM markers from source languages to target language (e.g., Hindi).

Format:
```
SL	TL
ba	nA
yeke	nA
ilA	wA_hE
wa	rahA
```

## Usage

### Command line

After compiling, run `bash tools/verify_monodix.sh` to rebuild and check all three
WX dictionaries in a fresh directory. To create one dictionary separately:

```bash
base=input/bhojpuri/morphological-paradigms-and-lexicon
d=$(mktemp -d)
java -cp bin bhaashik.morph.ApertiumCreatorMain "$base/paradigms" \
  "$base/lexicon/dict.final.txt" . "$d/bhojpuri.dix" Bhojpuri
```

The third argument points at the repository root for the shared structured
feature table. Run from the root so the generator can also read `TAM-Mapping.md`.
The existing `create-all-monodix.sh` wrapper overwrites the three files in
`output/`. Use Git LFS when updating those artifacts.

### Programmatic API

```java
import bhaashik.morph.io.*;
import bhaashik.morph.algorithm.*;
import bhaashik.morph.util.TAMMapper;

// Step 1: Read feature structures
FeatureStructureReader fsReader = new MarkdownFeatureStructureReader();
ParadigmCategoryToFSSetMap fsMap = fsReader.readFeatureStructures(new File("."));

// Step 2: Read paradigms
ParadigmReader paradigmReader = new DotPFormatParadigmReader();
List<ParadigmCategory> categories = paradigmReader.readAllParadigms(
    new File("paradigms"),
    paradigmCatName -> fsMap.getWordFormCount(paradigmCatName)
);

// Step 3: Read lexicon
LexiconReader lexiconReader = new CSVLexiconReader();
List<LexiconEntry> lexicon = lexiconReader.readLexicon(new File("lexicon.txt"));

// Step 4: Configure and write output
ApertiumMonodixWriter writer = new ApertiumMonodixWriter();
writer.setStemExtractionStrategy(new LongestCommonPrefixStrategy());
writer.setScriptName("Devanagari");
writer.setVibhaktiHandling(ApertiumMonodixWriter.VibhaktiHandling.ATTACHED);

TAMMapper tamMapper = TAMMapper.createDefaultBMMToHindiMapper();
writer.setTAMMapper(tamMapper);

writer.writeDictionary(new File("output.dix"), categories, fsMap, lexicon);
```

## Configuration Options

### Stem Extraction Strategy
Choose the algorithm for separating stems from affixes:
- **`LongestCommonPrefixStrategy`** - Best for suffixing languages (default for Indic)
- **`LongestCommonSubsequenceStrategy`** - For non-concatenative morphology

### Vibhakti Handling
Configure how case markers/postpositions are handled:
- **`ATTACHED`** - Vibhakti is part of the word (e.g., घरमें) - Bhojpuri/Magahi/Maithili
- **`SEPARATE`** - Vibhakti is a separate word (e.g., घर में) - Hindi
- **`AUTO`** - Auto-detect based on feature structure attributes

### Script/Alphabet and Encoding Conversion
Specify the Unicode script range for the alphabet section:
- `Devanagari` (default)
- `Bengali`, `Gurmukhi`, `Gujarati`, `Oriya`, `Tamil`, `Telugu`, `Kannada`, `Malayalam`

The WXConverter (powered by Sanscript) supports transliteration between:
- **Brahmic scripts**: Devanagari, Bengali, Gujarati, Gurmukhi, Kannada, Malayalam, Oriya, Tamil, Telugu
- **Roman schemes**: WX, IAST, ITRANS, Harvard-Kyoto (HK), SLP1, Velthuis

Example usage:
```java
WXConverter converter = new WXConverter();
String devanagari = converter.convert("namaskAra", "WX", "Devanagari");
// Output: नमस्कार

String wx = converter.convert("नमस्कार", "Devanagari", "WX");
// Output: namaskAra

String iast = converter.convert("namaskAra", "WX", "IAST");
// Output: namaskāra
```

## Output Format

The API generates Apertium monodix XML files (.dix) with:
- **`<alphabet>`** - Character set (Unicode block + additional characters from data)
- **`<sdefs>`** - Symbol definitions (morphological tags)
- **`<pardefs>`** - Paradigm definitions (inflection patterns)
- **`<section id="main">`** - Lexicon entries

### Regenerating and checking the WX dictionaries

Build first. In the cloud environment run `source /workspace/.apertium/activate`.
From the repository root, run:

```bash
bash tools/verify_monodix.sh
```

This builds all three dictionaries in a fresh directory, compares them with
the working tree XML or Git LFS pointers, compiles both directions and writes
per-language JSON reports. It requires Bash, Python 3.10+, Git LFS and lttoolbox.
Use the printed directory as `d` in the commands below.

The audit compares each available model with the source forms and tags, checks
CSV-to-model bindings and tests complete candidate sets for inputs from the
paradigms and repaired lexicon rows. Pass `--all` to include every distinct input expanded from the XML
(uses several GB of RAM). Pass `--strict` to fail on missing source models and
truncated blocks as well as conversion errors. To reuse an existing build:

```bash
python3 tools/audit_monodix.py "$d" --all --strict
```

### Hindi-extended v1

See [sentence candidates and full profile checks](reports/sentences/README.md) for the unranked readings used in contextual disambiguation experiments.

Run `bash tools/verify_monodix.sh --extended --all` for the separate
[Hindi-extended dictionaries](output/hindi-extended/). The
[notation guide and reversible mapping tables](reports/notation/README.md)
describe how to convert existing files and lexical forms. Legacy output
remains the default.

### Candidate lookup for disambiguation

Send one pretokenized WX form or one lemma with tags per line. Each JSON line
retains its input and lists the distinct candidates in sorted order. Unknown
inputs return an empty array. Preserve input order when attaching sentence
context. Ordering carries no ranking information.

```bash
printf '%s\n' kalai Gara | python3 tools/morph_candidates.py "$d/bhojpuri.lr.bin"
echo 'kala<adv><emph>' | python3 tools/morph_candidates.py --generate "$d/bhojpuri.rl.bin"
```

The second query returns `kAlhE`, `kAlhai`, `kalE` and `kalai`. The helper
uses case-sensitive lexical-unit lookup. Standard Apertium stream processing
also supports ambiguity with `lt-proc -c` for analysis and `lt-proc -c -g`
for generation.

### Source conventions

The bundled resources use [language-specific corrections](input/repairs/README.md).
The audit reports counts by category and model, with the first CSV record
number and lemma for each unresolved group.

- The third and fourth CSV fields identify the specific model and its category.
  The reader recognizes `Pst_Perf_Prtcpl_yal` as `Pst_Perf_Prtcpl_yala` and
  `Noun_f_e_rednt` as `Noun_f_rednt_e`. Unresolved references are reported
  and skipped. Models without their own CSV entry remain directly queryable.
- Each slash-separated variant gets a separate rule with the slot's tags.
  Repeated model blocks contribute alternatives. A dash consumes a slot without
  adding a form. The shared structured Markdown supplies features for all three
  languages. Source/translation pairs, reserved positions and combined tables
  are handled by the BMM reader. Agreement attributes use tags such as
  `agr_gen_m`. The Magahi plural slot in `Pro_d_a_e1` follows `Pro_d_a`.
- Each variant changes a suffix of the model, measured from its longest common
  prefix with the model. For a documented alternate base, only the suffix
  following that base transfers to other lemmas. Otherwise the same cut
  length and replacement apply to all assigned lemmas. The lexical side always restores the actual lemma.
  The audit verifies this transfer mechanically. Non-model inflections still
  require linguistic evaluation.

## Extending the API

### Adding a New Input Format

Implement the appropriate reader interface:

```java
public class MyCustomParadigmReader implements ParadigmReader {
    @Override
    public ParadigmCategory readParadigmCategory(File file, int numForms) throws IOException {
        // Your parsing logic
    }

    @Override
    public List<ParadigmCategory> readAllParadigms(File directory, FormCountProvider formCountProvider) throws IOException {
        // Your parsing logic
    }

    @Override
    public String getFormatName() {
        return "My Custom Format";
    }
}
```

### Adding a New Output Format

Implement the DictionaryWriter interface:

```java
public class JSONDictionaryWriter implements DictionaryWriter {
    @Override
    public void writeDictionary(File outputFile, List<ParadigmCategory> categories,
                               ParadigmCategoryToFSSetMap fsMap, List<LexiconEntry> lexicon) throws IOException {
        // Your export logic
    }

    @Override
    public String getFormatName() {
        return "JSON";
    }

    @Override
    public String getFileExtension() {
        return "json";
    }
}
```

### Adding a New Stem Extraction Algorithm

Implement the StemExtractionStrategy interface:

```java
public class MyCustomStrategy implements StemExtractionStrategy {
    @Override
    public StemAffixResult extract(String lemma, String inflectedForm) {
        // Your algorithm
    }

    @Override
    public String getStrategyName() {
        return "My Custom Algorithm";
    }
}
```

## Testing

The project includes comprehensive unit tests covering:
- **MorphologicalUnitTest** - Single-word and multi-word units, equality
- **MonolingualDictionaryTest** - Dictionary operations, ambiguity handling
- **StemExtractionTest** - LCP and LCS algorithms, edge cases
- **TAMMapperTest** - TAM mapping, default mappings
- **WXConverterTest** - WX/Devanagari conversion, encoding support

**Running tests:**
```bash
# Windows
java -cp "bin;lib/junit-4.13.2.jar;lib/hamcrest-core-1.3.jar;lib/sanscript-classes" org.junit.runner.JUnitCore bhaashik.morph.MonolingualDictionaryTest bhaashik.morph.MorphologicalUnitTest bhaashik.morph.StemExtractionTest bhaashik.morph.TAMMapperTest bhaashik.morph.WXConverterTest bhaashik.morph.CSVLexiconReaderTest bhaashik.morph.MonodixConversionTest

# Linux/Mac
java -cp "bin:lib/junit-4.13.2.jar:lib/hamcrest-core-1.3.jar:lib/sanscript-classes" org.junit.runner.JUnitCore bhaashik.morph.MonolingualDictionaryTest bhaashik.morph.MorphologicalUnitTest bhaashik.morph.StemExtractionTest bhaashik.morph.TAMMapperTest bhaashik.morph.WXConverterTest bhaashik.morph.CSVLexiconReaderTest bhaashik.morph.MonodixConversionTest
```

Run the source and FST checks above separately from JUnit.

## Supported Languages

Currently tested with:
- **Bhojpuri** (भोजपुरी)
- **Maithili** (मैथिली)
- **Magahi** (मगही)

The API is designed to work with any language given appropriate paradigm and feature structure data.

## Project Structure

```
ApertiumDataCreator/
├── src/
│   └── bhaashik/
│       └── morph/
│           ├── ApertiumCreatorMain.java      # Main entry point
│           ├── model/                         # Data models
│           │   ├── MorphologicalUnit.java
│           │   ├── MorphologicalAnalysis.java
│           │   ├── MonolingualDictionary.java
│           │   ├── ParadigmCategory.java
│           │   ├── SpecificParadigm.java
│           │   ├── WordForm.java
│           │   ├── FeatureStructure.java
│           │   └── LexiconEntry.java
│           ├── io/                            # I/O layer
│           │   ├── ParadigmReader.java
│           │   ├── DotPFormatParadigmReader.java
│           │   ├── FeatureStructureReader.java
│           │   ├── MarkdownFeatureStructureReader.java
│           │   ├── LexiconReader.java
│           │   ├── CSVLexiconReader.java
│           │   ├── DictionaryWriter.java
│           │   └── ApertiumMonodixWriter.java
│           ├── algorithm/                     # Algorithms
│           │   ├── StemExtractionStrategy.java
│           │   ├── LongestCommonPrefixStrategy.java
│           │   └── LongestCommonSubsequenceStrategy.java
│           ├── encoding/                      # Encoding converters
│           │   └── WXConverter.java
│           ├── util/                          # Utilities
│           │   └── TAMMapper.java
│           └── api/                           # API interfaces
│               ├── MorphologicalAnalyzer.java
│               ├── MorphologicalGenerator.java
│               ├── EncodingConverter.java
│               ├── DataLoader.java
│               └── MorphologyExporter.java
├── input/                                     # Input data
│   └── Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/
├── output/                                    # Generated files
├── ApertiumDataCreator-part-*.md             # Feature structure data (13 parts)
├── TAM-Mapping.md                            # TAM mapping file
└── README.md                                 # This file
```

## Technical Details

### Feature Structure Format

The 8-field feature structure (af='...') contains:
1. **Lemma** - Base form (or placeholder like 'XX')
2. **Category** - POS tag (n=noun, v=verb, pn=pronoun, adj=adjective, etc.)
3. **Gender** - m/f/any
4. **Number** - sg/pl/any
5. **Person** - 1/2/3/any
6. **Case** - d (direct), o (oblique), any
7. **Vibhakti** - Case marker/postposition (ko, se, meM, para, kA, 0)
8. **TAM** - Tense-Aspect-Mood marker (gA, wa, yala, hE, etc.)

Additional attributes (emph, emph1, agr_gen, etc.) are also supported.

### Apertium Monodix Format

The generated .dix file follows Apertium's monodix format:
- **`<l>` (left side)**: Surface form suffix - used for ANALYSIS
- **`<r>` (right side)**: Morphological tags - used for GENERATION

Example paradigm entry:
```xml
<pardef n="Noun_m">
  <e>
    <p>
      <l>ों</l>  <!-- Surface suffix -->
      <r><s n="n"/><s n="m"/><s n="pl"/><s n="o"/></r>  <!-- Tags -->
    </p>
  </e>
</pardef>
```

## License

[Add your license information here]

## Contributors

[Add contributor information here]

## References

- Apertium: https://www.apertium.org/
- Sanscript Java Library: https://github.com/indic-transliteration/sanscript.java
- Universal Dependencies: https://universaldependencies.org/
- UniMorph: https://unimorph.github.io/
- Computational Paninian Grammar (CPG)
- WX Notation: https://en.wikipedia.org/wiki/WX_notation
