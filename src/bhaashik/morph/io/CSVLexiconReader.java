package bhaashik.morph.io;

import bhaashik.morph.model.LexiconEntry;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;

/**
 * Reader for CSV-format lexicon files.
 * Expected format: "lemma","field2","specific_paradigm","paradigm_category",...
 */
public class CSVLexiconReader implements LexiconReader {

    private final BmmRepairs repairs;

    public CSVLexiconReader() {
        this(new BmmRepairs());
    }

    public CSVLexiconReader(BmmRepairs repairs) {
        this.repairs = repairs;
    }

    @Override
    public List<LexiconEntry> readLexicon(File file) throws IOException {
        List<LexiconEntry> entries = new ArrayList<>();

        try (BufferedReader reader = new BufferedReader(new FileReader(file))) {
            String line;
            while ((line = reader.readLine()) != null) {
                String[] fields = firstFourFields(repairs.csv(line));
                if (fields == null || fields[0].isEmpty()) continue;

                // Historical category spellings in the BMM dictionaries.
                String category = switch (fields[3]) {
                    case "Pst_Perf_Prtcpl_yal" -> "Pst_Perf_Prtcpl_yala";
                    case "Noun_f_e_rednt" -> "Noun_f_rednt_e";
                    default -> fields[3];
                };
                LexiconEntry entry = new LexiconEntry(fields[0], repairs.reference(category, fields[2]), category);
                entries.add(entry);
            }
        }

        System.out.println("✓ Read " + entries.size() + " lexicon entries from " + file.getName());
        return entries;
    }

    // BMM records occupy one line. Quoted commas and doubled quotes
    // belong to the field. The remaining columns are free-text metadata.
    private static String[] firstFourFields(String line) {
        String[] fields = new String[4];
        int index = 0;
        boolean quoted = false;
        StringBuilder field = new StringBuilder();
        for (int i = 0; i <= line.length(); i++) {
            char ch = i == line.length() ? ',' : line.charAt(i);
            if (ch == '"') {
                if (quoted && i + 1 < line.length() && line.charAt(i + 1) == '"') {
                    field.append('"');
                    i++;
                } else {
                    quoted = !quoted;
                }
            } else if (ch == ',' && !quoted) {
                fields[index++] = field.toString().trim();
                if (index == fields.length) return fields;
                field.setLength(0);
            } else {
                field.append(ch);
            }
        }
        return null;
    }

    @Override
    public String getFormatName() {
        return "CSV Lexicon Format";
    }
}
