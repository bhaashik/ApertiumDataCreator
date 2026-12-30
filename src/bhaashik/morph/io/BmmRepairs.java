package bhaashik.morph.io;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;

/** Exact, language-local corrections for the bundled resources. No changes to surface slots. */
public final class BmmRepairs {
    private record Key(String category, String model) {}

    private final Map<String, String> csv = new HashMap<>();
    private final Map<Key, String> alternates = new HashMap<>();
    private final Map<Key, String> headers = new HashMap<>();
    private final Map<Key, String> references = new HashMap<>();

    public static BmmRepairs forDirectory(File paradigms) throws IOException {
        Path base = paradigms.toPath().toAbsolutePath().normalize().getParent();
        if (base != null && base.endsWith("input/bhojpuri/morphological-paradigms-and-lexicon")) {
            return read(base.getParent().getParent().resolve("repairs/bhojpuri.tsv"));
        }
        if (base != null && base.getParent() != null &&
                base.getParent().endsWith("input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources") &&
                (base.endsWith("magahi") || base.endsWith("maithili"))) {
            return read(base.getParent().getParent().resolve("repairs/" + base.getFileName() + ".tsv"));
        }
        return new BmmRepairs();
    }

    static BmmRepairs read(Path path) throws IOException {
        BmmRepairs repairs = new BmmRepairs();
        for (String line : Files.readAllLines(path)) {
            if (line.isBlank() || line.startsWith("#")) continue;
            String[] f = line.split("\t", -1);
            if (f.length != 4) throw new IOException("Invalid repair in " + path + ": " + line);
            Key key = new Key(f[1], f[2]);
            String previous = switch (f[0]) {
                case "csv" -> repairs.csv.put(f[2], f[3]);
                case "alternate" -> repairs.alternates.put(key, f[3]);
                case "header" -> repairs.headers.put(key, f[3]);
                case "ref", "identity" -> repairs.references.put(key, f[3]);
                default -> throw new IOException("Unknown repair in " + path + ": " + line);
            };
            if (previous != null) throw new IOException("Duplicate repair in " + path + ": " + line);
        }
        return repairs;
    }

    String csv(String line) {
        return csv.getOrDefault(line, line);
    }

    String header(String category, String model) {
        return headers.getOrDefault(new Key(category, model), model);
    }

    String alternate(String category, String model) {
        return alternates.get(new Key(category, model));
    }

    String reference(String category, String model) {
        return references.getOrDefault(new Key(category, model), model);
    }
}
