package bhaashik.morph.io;

import bhaashik.morph.algorithm.LongestCommonPrefixStrategy;
import bhaashik.morph.algorithm.StemExtractionStrategy;
import bhaashik.morph.model.*;
import bhaashik.morph.util.TAMMapper;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.util.*;

/**
 * Writer for Apertium monodix (.dix) XML format.
 * Uses proper stem extraction algorithms and supports paradigm definitions.
 *
 * Correctly implements Apertium's <l> and <r> semantics:
 * - <l> (left): surface form suffix - used for ANALYSIS (surface → lemma+tags)
 * - <r> (right): morphological tags - used for GENERATION (lemma+tags → surface)
 */
public class ApertiumMonodixWriter implements DictionaryWriter {

    private StemExtractionStrategy stemExtractor;
    private TAMMapper tamMapper;
    private boolean includeAlphabet = true;
    private String scriptName = "Devanagari"; // Default for Indic languages
    private VibhaktiHandling vibhaktiHandling = VibhaktiHandling.ATTACHED; // Default

    /**
     * Enum for vibhakti (case marker) handling modes.
     */
    public enum VibhaktiHandling {
        /** Vibhakti is attached to the word (e.g., घरमें, लड़कावा) - common in Bhojpuri/Magahi/Maithili */
        ATTACHED,

        /** Vibhakti is a separate word (e.g., घर में) - common in Hindi */
        SEPARATE,

        /** Auto-detect based on feature structure or data */
        AUTO
    }

    // Unicode ranges for common Indic scripts
    private static final Map<String, int[]> SCRIPT_RANGES = new HashMap<>();
    static {
        SCRIPT_RANGES.put("Devanagari", new int[]{0x0900, 0x097F});
        SCRIPT_RANGES.put("Bengali", new int[]{0x0980, 0x09FF});
        SCRIPT_RANGES.put("Gurmukhi", new int[]{0x0A00, 0x0A7F});
        SCRIPT_RANGES.put("Gujarati", new int[]{0x0A80, 0x0AFF});
        SCRIPT_RANGES.put("Oriya", new int[]{0x0B00, 0x0B7F});
        SCRIPT_RANGES.put("Tamil", new int[]{0x0B80, 0x0BFF});
        SCRIPT_RANGES.put("Telugu", new int[]{0x0C00, 0x0C7F});
        SCRIPT_RANGES.put("Kannada", new int[]{0x0C80, 0x0CFF});
        SCRIPT_RANGES.put("Malayalam", new int[]{0x0D00, 0x0D7F});
    }

    private final BmmRepairs repairs;

    public ApertiumMonodixWriter() {
        this(new BmmRepairs());
    }

    public ApertiumMonodixWriter(BmmRepairs repairs) {
        this.repairs = repairs;
        // Default to LCP strategy (most common for Indic languages)
        this.stemExtractor = new LongestCommonPrefixStrategy();
        this.tamMapper = null;
    }

    public void setStemExtractionStrategy(StemExtractionStrategy strategy) {
        this.stemExtractor = strategy;
    }

    public void setTAMMapper(TAMMapper mapper) {
        this.tamMapper = mapper;
    }

    public void setIncludeAlphabet(boolean include) {
        this.includeAlphabet = include;
    }

    public void setScriptName(String scriptName) {
        this.scriptName = scriptName;
    }

    public void setVibhaktiHandling(VibhaktiHandling handling) {
        this.vibhaktiHandling = handling;
    }

    @Override
    public void writeDictionary(File outputFile, List<ParadigmCategory> categories,
                               ParadigmCategoryToFSSetMap fsMap, List<LexiconEntry> lexicon) throws IOException {

        try (FileWriter writer = new FileWriter(outputFile)) {
            writeHeader(writer);

            if (includeAlphabet) {
                Set<Character> alphabet = collectAlphabetFromUnicodeBlockAndData(categories, lexicon);
                writeAlphabet(writer, alphabet);
            }

            writeSymbolDefinitions(writer, fsMap);

            writePatterns(writer, categories, fsMap, lexicon);
            writeFooter(writer);
        }

        System.out.println("✓ Exported Apertium monodix to: " + outputFile.getAbsolutePath());
    }

    private record Key(String category, String model) {}
    private record Rule(int remove, String replacement, String tags) {}
    private record Pattern(Key key, int width, List<Rule> rules, String alternate) {}
    private record Binding(Pattern pattern, String ending, boolean transfer) {}

    // Keep the edit for each dialect separately. One irregular variant can
    // shorten the shared prefix without changing the other variants' edits.
    private Pattern pattern(Key key, List<SpecificParadigm> models, ParCatFeatureStructures features) {
        var slots = new ArrayList<>(features.getEntries());
        List<Rule> rules = new ArrayList<>();
        int width = 0;
        for (SpecificParadigm model : models) {
            List<WordForm> forms = model.getWordForms();
            if (forms.size() != slots.size()) {
                System.err.println("Incomplete paradigm " + key + ": " + forms.size() + "/" + slots.size());
            }
            for (int i = 0; i < forms.size(); i++) {
                String tags = generateTagsFromFeatureStructure(slots.get(i).getFeatureStructure());
                for (String variant : forms.get(i).getVariants()) {
                    if (variant.equals("-")) continue;
                    int prefix = stemExtractor.extract(key.model(), variant).getStem().length();
                    int remove = key.model().length() - prefix;
                    width = Math.max(width, remove);
                    rules.add(new Rule(remove, variant.substring(prefix), tags));
                }
            }
        }
        return new Pattern(key, width, rules, repairs.alternate(key.category(), key.model()));
    }

    private Binding bind(Pattern pattern, String lemma) {
        // A model can apply to a lemma with a different ending. Share a
        // definition only when its lexical suffix reconstructs that lemma.
        int start = Math.max(0, lemma.length() - pattern.width());
        boolean transfer = pattern.alternate() != null && !lemma.equals(pattern.key().model());
        return new Binding(pattern, lemma.substring(start), transfer);
    }

    private void writePatterns(FileWriter writer, List<ParadigmCategory> categories,
                               ParadigmCategoryToFSSetMap features, List<LexiconEntry> lexicon) throws IOException {
        Map<Key, List<SpecificParadigm>> groups = new LinkedHashMap<>();
        for (var category : categories) {
            for (var model : category.getParadigms()) {
                Key key = new Key(category.getCategoryName(), model.getLemma().getLemmaString());
                groups.computeIfAbsent(key, k -> new ArrayList<>()).add(model);
            }
        }
        Map<Key, Pattern> patterns = new LinkedHashMap<>();
        Map<Binding, String> names = new LinkedHashMap<>();
        Set<Key> standalone = new LinkedHashSet<>();
        for (var group : groups.entrySet()) {
            Key key = group.getKey();
            Pattern p = pattern(key, group.getValue(), features.getParadigmCategoryFSSet(key.category()));
            if (p.rules().isEmpty()) continue;
            patterns.put(key, p);
            standalone.add(key);
            Binding b = bind(p, key.model());
            String stem = key.model().substring(0, key.model().length() - b.ending().length());
            names.put(b, stem + "/" + b.ending() + "__" + key.category());
        }

        Map<Key, Integer> missing = new LinkedHashMap<>();
        for (var entry : lexicon) {
            Key key = new Key(entry.getParadigmCategory(), entry.getSpecificParadigm());
            Pattern p = patterns.get(key);
            if (p == null) {
                missing.merge(key, 1, Integer::sum);
                continue;
            }
            if (entry.getLemma().equals(key.model())) standalone.remove(key);
            Binding b = bind(p, entry.getLemma());
            names.computeIfAbsent(b, k -> key.model() + "#edit" + names.size() + "__" + key.category());
        }
        missing.forEach((k, n) -> System.err.println("Unresolved " + k + ": " + n));

        writer.write("  <pardefs>\n");
        for (var def : names.entrySet()) {
            Binding b = def.getKey();
            String ending = b.ending();
            writer.write("    <pardef n=\"" + escapeXml(def.getValue()) + "\">\n");
            for (Rule rule : b.pattern().rules()) {
                String left = ending.substring(0, Math.max(0, ending.length() - rule.remove())) + rule.replacement();
                // Keep literal dialect spellings on the model. Transfer only
                // the suffix after a documented alternate base to other lemmas.
                if (b.transfer()) {
                    String base = b.pattern().key().model();
                    String variant = base.substring(0, base.length() - rule.remove()) + rule.replacement();
                    String alt = b.pattern().alternate();
                    if (variant.startsWith(alt)) left = ending + variant.substring(alt.length());
                }
                writer.write("      <e><p><l>" + escapeXml(left) + "</l><r>" + escapeXml(ending)
                        + rule.tags() + "</r></p></e>\n");
            }
            writer.write("    </pardef>\n");
        }
        writer.write("  </pardefs>\n  <section id=\"main\" type=\"standard\">\n");
        for (var entry : lexicon) {
            Pattern p = patterns.get(new Key(entry.getParadigmCategory(), entry.getSpecificParadigm()));
            if (p != null) writeEntry(writer, names, bind(p, entry.getLemma()), entry.getLemma());
        }
        // Keep every source model reachable even if absent from the CSV.
        for (Key key : standalone) {
            writeEntry(writer, names, bind(patterns.get(key), key.model()), key.model());
        }
        writer.write("  </section>\n");
    }

    private void writeEntry(FileWriter writer, Map<Binding, String> names, Binding b, String lemma) throws IOException {
        String stem = lemma.substring(0, lemma.length() - b.ending().length());
        writer.write("    <e lm=\"" + escapeXml(lemma) + "\"><i>" + escapeXml(stem)
                + "</i><par n=\"" + escapeXml(names.get(b)) + "\"/></e>\n");
    }

    private void writeHeader(FileWriter writer) throws IOException {
        writer.write("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n");
        writer.write("<!-- Morphological dictionary generated by Bhaashik Morph API -->\n");
        writer.write("<!-- Script: " + scriptName + " -->\n");
        writer.write("<!-- Vibhakti handling: " + vibhaktiHandling + " -->\n");
        writer.write("<!-- Using stem extraction: " + stemExtractor.getStrategyName() + " -->\n");
        writer.write("<dictionary>\n");
    }

    private void writeAlphabet(FileWriter writer, Set<Character> alphabet) throws IOException {
        writer.write("  <alphabet>");
        for (Character c : alphabet) {
            writer.write(escapeXml(c.toString()));
        }
        writer.write("</alphabet>\n\n");
    }

    /**
     * Collects alphabet from Unicode block range first, then adds any additional characters
     * found in the data that aren't in the default range.
     */
    private Set<Character> collectAlphabetFromUnicodeBlockAndData(List<ParadigmCategory> categories,
                                                                  List<LexiconEntry> lexicon) {
        Set<Character> alphabet = new LinkedHashSet<>();

        // First, add all characters from the Unicode block for the script
        if (SCRIPT_RANGES.containsKey(scriptName)) {
            int[] range = SCRIPT_RANGES.get(scriptName);
            int start = range[0];
            int end = range[1];

            for (int codePoint = start; codePoint <= end; codePoint++) {
                alphabet.add((char) codePoint);
            }

            System.out.println("✓ Added " + (end - start + 1) + " characters from " + scriptName +
                             " Unicode block (U+" + Integer.toHexString(start).toUpperCase() +
                             " to U+" + Integer.toHexString(end).toUpperCase() + ")");
        }

        // Then add any additional characters from the actual data
        Set<Character> additionalChars = new LinkedHashSet<>();

        for (ParadigmCategory category : categories) {
            for (SpecificParadigm paradigm : category.getParadigms()) {
                collectAdditionalChars(alphabet, additionalChars, paradigm.getLemma().getLemmaString());
                for (WordForm wf : paradigm.getWordForms()) {
                    for (String v : wf.getVariants()) collectAdditionalChars(alphabet, additionalChars, v);
                }
            }
        }

        for (LexiconEntry entry : lexicon) {
            collectAdditionalChars(alphabet, additionalChars, entry.getLemma());
        }

        if (!additionalChars.isEmpty()) {
            alphabet.addAll(additionalChars);
            System.out.println("✓ Added " + additionalChars.size() + " additional characters from data");
        }

        return alphabet;
    }

    private void collectAdditionalChars(Set<Character> alphabet, Set<Character> additionalChars, String str) {
        if (str != null) {
            for (char c : str.toCharArray()) {
                if (!Character.isWhitespace(c) && !alphabet.contains(c)) {
                    additionalChars.add(c);
                }
            }
        }
    }

    private void writeSymbolDefinitions(FileWriter writer, ParadigmCategoryToFSSetMap fsMap) throws IOException {
        writer.write("  <sdefs>\n");

        Set<String> symbols = new LinkedHashSet<>();

        // Collect all unique symbols from feature structures
        for (String catName : fsMap.getParadigmCategoryNames()) {
            ParCatFeatureStructures parCatFS = fsMap.getParadigmCategoryFSSet(catName);
            if (parCatFS != null) {
                for (FeatureStructureEntry entry : parCatFS.getEntries()) {
                    collectSymbolsFromFeatureStructure(entry.getFeatureStructure(), symbols);
                }
            }
        }

        // Write symbol definitions
        for (String symbol : symbols) {
            if (!symbol.equals("0") && !symbol.equals("any") && !symbol.isEmpty()) {
                writer.write("    <sdef n=\"" + escapeXml(symbol) + "\"/>\n");
            }
        }

        writer.write("  </sdefs>\n\n");
    }

    private void collectSymbolsFromFeatureStructure(FeatureStructure fs, Set<String> symbols) {
        if (!fs.getCategory().isEmpty()) symbols.add(fs.getCategory());
        if (!fs.getGender().isEmpty()) symbols.add(fs.getGender());
        if (!fs.getNumber().isEmpty()) symbols.add(fs.getNumber());
        if (!fs.getPerson().isEmpty()) symbols.add(fs.getPerson());
        if (!fs.getGrammaticalCase().isEmpty()) symbols.add(fs.getGrammaticalCase());

        // Vibhakti (case marker) - always included as a tag
        if (!fs.getVibhakti().isEmpty()) {
            symbols.add(fs.getVibhakti());
        }

        // TAM with mapping if available
        String tam = fs.getTam();
        if (!tam.isEmpty()) {
            symbols.add(tamMapper != null && tamMapper.hasMapping(tam) ? tamMapper.map(tam) : tam);
        }

        // Additional features - add both keys and values as symbols
        for (Map.Entry<String, String> entry : fs.getAdditionalFeatures().entrySet()) {
            String key = entry.getKey();
            String value = entry.getValue();
            // Add the feature name itself as a symbol (e.g., "emph", "mood", "rdp")
            if (!key.isEmpty() && !key.equals("af")) {
                symbols.add(key);
            }
            // Also add the value if it's not just a flag like 'y'
            if (!value.isEmpty() && !value.equals("y") && !value.equals("n")) {
                symbols.add(key + "_" + value);
            }
        }
    }

    private String generateTagsFromFeatureStructure(FeatureStructure fs) {
        StringBuilder tags = new StringBuilder();

        // Add core morphological features
        addTag(tags, fs.getCategory());
        addTag(tags, fs.getGender());
        addTag(tags, fs.getNumber());
        addTag(tags, fs.getPerson());
        addTag(tags, fs.getGrammaticalCase());

        // Vibhakti (case marker/postposition)
        // Check if we should include it based on handling mode
        String vibhakti = fs.getVibhakti();
        if (shouldIncludeVibhaktiTag(vibhakti, fs)) {
            addTag(tags, vibhakti);
        }

        // TAM with mapping if available
        String tam = fs.getTam();
        if (!tam.isEmpty() && !tam.equals("0")) {
            String mappedTam = (tamMapper != null && tamMapper.hasMapping(tam)) ? tamMapper.map(tam) : tam;
            addTag(tags, mappedTam);
        }

        // Additional features
        for (Map.Entry<String, String> entry : fs.getAdditionalFeatures().entrySet()) {
            if (!entry.getValue().isEmpty() && entry.getValue().equals("y")) {
                addTag(tags, entry.getKey());
            } else if (!entry.getValue().isEmpty() && !entry.getValue().equals("n")) {
                addTag(tags, entry.getKey() + "_" + entry.getValue());
            }
        }

        return tags.toString();
    }

    /**
     * Determines whether vibhakti should be included as a tag based on handling mode.
     */
    private boolean shouldIncludeVibhaktiTag(String vibhakti, FeatureStructure fs) {
        if (vibhakti == null || vibhakti.isEmpty() || vibhakti.equals("0")) {
            return false;
        }

        switch (vibhaktiHandling) {
            case ATTACHED:
                // Always include vibhakti as a tag (it's in the surface form)
                return true;

            case SEPARATE:
                // Always include vibhakti as a tag (it's a separate word)
                return true;

            case AUTO:
                // Check if feature structure has an explicit marker
                String vibhaktiType = fs.getAdditionalFeatures().get("vibhakti_type");
                if ("separate".equals(vibhaktiType)) {
                    return true; // Separate word
                } else if ("attached".equals(vibhaktiType)) {
                    return true; // Attached
                }
                // Default: assume attached for Indic languages
                return true;

            default:
                return true;
        }
    }

    private void addTag(StringBuilder sb, String value) {
        if (value != null && !value.isEmpty() && !value.equals("0") && !value.equals("any")) {
            sb.append("<s n=\"").append(escapeXml(value)).append("\"/>");
        }
    }

    private void writeFooter(FileWriter writer) throws IOException {
        writer.write("</dictionary>\n");
    }

    private String escapeXml(String text) {
        if (text == null) return "";
        return text.replace("&", "&amp;")
                   .replace("<", "&lt;")
                   .replace(">", "&gt;")
                   .replace("\"", "&quot;")
                   .replace("'", "&apos;");
    }

    @Override
    public String getFormatName() {
        return "Apertium Monodix (XML)";
    }

    @Override
    public String getFileExtension() {
        return "dix";
    }
}
