package bhaashik.morph;

import bhaashik.morph.io.CSVLexiconReader;
import bhaashik.morph.model.LexiconEntry;
import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.util.Arrays;
import java.util.List;

import static org.junit.Assert.assertEquals;

public class CSVLexiconReaderTest {
    @Rule
    public TemporaryFolder folder = new TemporaryFolder();

    @Test
    public void skipsEmptyAndWhitespaceLemmasButKeepsValidRows() throws IOException {
        File file = folder.newFile();
        Files.write(file.toPath(), Arrays.asList(
                "\"\",\"1\",\"aba\",\"Advrb\"",
                "\"  \",\"1\",\"aneka\",\"Adj_case\"",
                "\" aba \",\"1\",\"aba\",\"Advrb\""));

        List<LexiconEntry> entries = new CSVLexiconReader().readLexicon(file);
        assertEquals(1, entries.size());
        assertEquals("aba", entries.get(0).getLemma());
    }
}
