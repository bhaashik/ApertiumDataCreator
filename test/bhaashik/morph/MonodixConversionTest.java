package bhaashik.morph;

import bhaashik.morph.io.ApertiumMonodixWriter;
import bhaashik.morph.io.BmmRepairs;
import bhaashik.morph.io.CSVLexiconReader;
import bhaashik.morph.io.DotPFormatParadigmReader;
import bhaashik.morph.io.MarkdownFeatureStructureReader;
import bhaashik.morph.model.LexiconEntry;
import org.junit.Rule;
import org.junit.Test;
import org.junit.rules.TemporaryFolder;

import javax.xml.parsers.DocumentBuilderFactory;
import javax.xml.xpath.XPathFactory;
import java.io.File;
import java.nio.file.Files;
import java.util.List;

import static org.junit.Assert.*;

public class MonodixConversionTest {
    @Rule public TemporaryFolder folder = new TemporaryFolder();

    @Test
    public void selectsSpecificModelsAndPreservesVariantsAndLemmaEndings() throws Exception {
        File file = folder.newFile("Advrb_e.p");
        Files.writeString(file.toPath(), "Advrb_e\naba\nabbai/abai\nkala\nkalai/kAlhai\nkala\nkalE/kAlhE\n");
        var category = new DotPFormatParadigmReader().readParadigmCategory(file, 1);
        var features = new MarkdownFeatureStructureReader().readFeatureStructures(new File("."));
        var entries = List.of(new LexiconEntry("kala", "kala", "Advrb_e"),
                new LexiconEntry("mili", "kala", "Advrb_e"),
                new LexiconEntry("missing", "unknown", "Advrb_e"));
        File out = folder.newFile("result.dix");
        new ApertiumMonodixWriter().writeDictionary(out, List.of(category), features, entries);
        var xml = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(out);
        var xpath = XPathFactory.newInstance().newXPath();
        String par = "//pardef[@n=//section/e[@lm='kala']/par/@n]";
        assertEquals("4", xpath.evaluate("count(" + par + "/e/p/r[s/@n='emph'])", xml));
        assertEquals("1", xpath.evaluate("count(" + par + "/e/p[l='Alhai'])", xml));
        assertEquals("0", xpath.evaluate("count(//l[contains(.,'/')])", xml));
        assertEquals("0", xpath.evaluate("count(//section/e[@lm='missing'])", xml));
        String ref = "//section/e[@lm='mili']";
        assertEquals("mili", xpath.evaluate("concat(" + ref + "/i,//pardef[@n=" + ref + "/par/@n]/e/p/r)", xml));
    }

    @Test
    public void physicalSlotsIncludeUnavailableFormsButExcludeTranslationExamples() throws Exception {
        var features = new MarkdownFeatureStructureReader().readFeatureStructures(
                new File("input/B_M_M_Word-generation-ver-1.9.0.formatted.txt"));
        assertEquals(4, features.getWordFormCount("Noun_m"));
        assertEquals(12, features.getWordFormCount("Pro_u"));
        assertEquals(24, features.getWordFormCount("Future"));
        assertEquals(12, features.getWordFormCount("PstPerf_Minus_Aux_ila1"));
        assertEquals(1, features.getWordFormCount("Adj_All"));
    }

    @Test
    public void keepsQuotedCommasAndEscapedQuotesInLexicon() throws Exception {
        File file = folder.newFile();
        Files.writeString(file.toPath(), "\"\"\",\"\"\",\"3\",\"laikI\",\"Noun_f_e1\"\n");
        var entry = new CSVLexiconReader().readLexicon(file).get(0);
        assertEquals("\",\"", entry.getLemma());
        assertEquals("laikI", entry.getSpecificParadigm());
    }

    @Test
    public void keepsAlternateBaseOnModelOnly() throws Exception {
        File dir = new File("input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/maithili/paradigms");
        var repairs = BmmRepairs.forDirectory(dir);
        var category = new DotPFormatParadigmReader(repairs)
                .readParadigmCategory(new File(dir, "Adj_All_e.p"), 1);
        var features = new MarkdownFeatureStructureReader().readFeatureStructures(new File("."));
        var entries = List.of(new LexiconEntry("bAkpatu", "asawru", "Adj_All_e"));
        File out = folder.newFile("result.dix");
        new ApertiumMonodixWriter(repairs).writeDictionary(out, List.of(category), features, entries);
        var xml = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(out);
        var xpath = XPathFactory.newInstance().newXPath();
        String ref = "//section/e[@lm='bAkpatu']";
        String forms = "//pardef[@n=" + ref + "/par/@n]/e/p/l";
        assertEquals("bAkpatuye", xpath.evaluate("concat(" + ref + "/i," + forms + ")", xml));
        assertEquals("0", xpath.evaluate("count(" + forms + "[contains(.,'awru')])", xml));
        assertEquals("1", xpath.evaluate("count(//pardef[@n=//section/e[@lm='asawru']/par/@n]/e/p/l[.='Sawruye'])", xml));
    }

    @Test
    public void preservesOnlyAttestedSlotsOfTruncatedMaithiliNoun() throws Exception {
        File dir = new File("input/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/maithili/paradigms");
        var repairs = BmmRepairs.forDirectory(dir);
        var category = new DotPFormatParadigmReader(repairs)
                .readParadigmCategory(new File(dir, "Noun_f_e1.p"), 4);
        var features = new MarkdownFeatureStructureReader().readFeatureStructures(new File("."));
        File out = folder.newFile("partial.dix");
        new ApertiumMonodixWriter(repairs).writeDictionary(out, List.of(category), features,
                List.of(new LexiconEntry("ladZikI", "ladZikI", "Noun_f_e1")));
        var xml = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(out);
        var xpath = XPathFactory.newInstance().newXPath();
        assertEquals("27", xpath.evaluate("count(//pardef/e/p)", xml));
        assertEquals("0", xpath.evaluate("count(//pardef/e/p/r[s/@n='pl' and s/@n='o'])", xml));
    }
}
