package com.translator.tests;

import org.testng.Assert;
import org.testng.annotations.Test;

/**
 * Automates the 6 critical locked scenarios in Microsoft Edge via Page Object Model.
 */
public class TranslatorTests extends BaseTest {

    @Test(priority = 1)
    public void test01_ValidTextTranslation() {
        String input = "Where is the nearest railway station?";
        logStep("Entering valid English query: " + input);
        translatorPage.translateQuery(input);

        String output = translatorPage.waitForHindiOutput();
        logStep("Received Hindi output: " + output + " | Metrics: " + translatorPage.getMetricsText());

        Assert.assertFalse(output.isEmpty(), "Translated output should not be empty.");
        Assert.assertTrue(
                translatorPage.containsDevanagari(output),
                "Output should contain Devanagari Unicode characters."
        );
    }

    @Test(priority = 2)
    public void test02_LongSentenceTranslation() {
        String longInput =
                "Yesterday I visited the city library to borrow two science textbooks for my "
                + "upcoming semester exam. Because the main counter was closed for lunch, the "
                + "assistant asked me to wait for twenty minutes and complete the online renewal "
                + "form on my phone. Please let me know what time the library closes on Saturdays "
                + "and whether late fees apply during public holidays.";

        logStep("Entering long paragraph (" + longInput.length() + " chars) to verify chunking.");
        translatorPage.translateQuery(longInput);

        String output = translatorPage.waitForHindiOutput();
        int chunks = translatorPage.getChunksCount();
        logStep("Long paragraph translated across " + chunks + " chunk(s). Output length: " + output.length());

        Assert.assertTrue(chunks >= 2, "Expected long text to be split into >= 2 chunks, got " + chunks);
        Assert.assertTrue(translatorPage.containsDevanagari(output), "Output should contain Devanagari text.");
        Assert.assertTrue(output.length() > 100, "Translated paragraph should not be truncated.");
    }

    @Test(priority = 3)
    public void test03_SpecialCharactersHandling() {
        String input = "Urgent! Can you check my order (#ORD-2026 & ₹1,450/item) — is there a 10% discount?";
        logStep("Entering query with special characters: " + input);
        translatorPage.translateQuery(input);

        String output = translatorPage.waitForHindiOutput();
        logStep("Special characters Hindi output: " + output);

        Assert.assertTrue(translatorPage.containsDevanagari(output), "Output should contain Devanagari text.");
        Assert.assertFalse(output.contains("\ufffd"), "Output must not contain replacement glyphs.");
    }

    @Test(priority = 4)
    public void test04_EmptyInputValidation() {
        String emptyInput = "    \n\t   ";
        logStep("Submitting whitespace-only input to verify fail-fast validation.");
        translatorPage.translateQuery(emptyInput);

        String errorText = translatorPage.waitForValidationError();
        logStep("Validation alert displayed: " + errorText);

        Assert.assertTrue(
                errorText.contains("Validation Error"),
                "Expected Validation Error alert, got: " + errorText
        );
    }

    @Test(priority = 5)
    public void test05_NumericAndAlphanumericInputHandling() {
        String input = "Your OTP is 482910 and ID is AB123.";
        logStep("Entering mixed numeric and alphanumeric input: " + input);
        translatorPage.translateQuery(input);

        String output = translatorPage.waitForHindiOutput();
        logStep("Numeric/alphanumeric Hindi output: " + output);

        Assert.assertTrue(translatorPage.containsDevanagari(output), "Output should contain Devanagari text.");
        Assert.assertTrue(output.contains("482910"), "Numeric OTP '482910' must be preserved.");
        Assert.assertTrue(output.contains("AB123"), "Alphanumeric ID 'AB123' must be preserved.");
    }

    @Test(priority = 6)
    public void test06_UnicodeLanguageRenderingVerification() {
        String input = "Good morning! How are you doing today?";
        logStep("Verifying Unicode Devanagari rendering and font stack for: " + input);
        translatorPage.translateQuery(input);

        String output = translatorPage.waitForHindiOutput();
        String fontFamily = translatorPage.getOutputFontFamily();
        String metrics = translatorPage.getMetricsText();
        logStep("Rendered output: " + output + " | Font: " + fontFamily + " | Metrics: " + metrics);

        Assert.assertTrue(translatorPage.containsDevanagari(output), "Output must contain Devanagari glyphs.");
        Assert.assertTrue(metrics.contains("Valid"), "UTF-8 / NFC metric must report Valid.");
        Assert.assertTrue(
                fontFamily.toLowerCase().contains("devanagari"),
                "Expected Devanagari font family in CSS, got: " + fontFamily
        );
    }
}

