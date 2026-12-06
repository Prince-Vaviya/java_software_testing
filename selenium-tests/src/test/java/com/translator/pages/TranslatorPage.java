package com.translator.pages;

import java.time.Duration;
import org.openqa.selenium.By;
import org.openqa.selenium.JavascriptExecutor;
import org.openqa.selenium.Keys;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

/**
 * Page Object Model for the Streamlit English-to-Hindi Translator UI.
 */
public class TranslatorPage {

    private final WebDriver driver;
    private final WebDriverWait wait;

    private final By queryTextArea = By.cssSelector("textarea[aria-label='Enter English query']");
    private final By translateButton = By.xpath(
            "//button[.//p[normalize-space()='Translate to Hindi'] or normalize-space()='Translate to Hindi']"
    );
    private final By hindiOutputBox = By.cssSelector(".hindi-output");
    private final By validationErrorAlert = By.cssSelector("[data-testid='stAlert']");
    private final By metricCards = By.cssSelector("[data-testid='stMetric']");

    public TranslatorPage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(30));
    }

    public void open(String url) {
        driver.get(url);
        wait.until(ExpectedConditions.visibilityOfElementLocated(queryTextArea));
        wait.until(ExpectedConditions.elementToBeClickable(translateButton));
    }

    public void enterQuery(String text) {
        WebElement input = wait.until(ExpectedConditions.visibilityOfElementLocated(queryTextArea));
        input.click();
        String os = System.getProperty("os.name", "").toLowerCase();
        Keys selectAllModifier = os.contains("mac") ? Keys.COMMAND : Keys.CONTROL;
        input.sendKeys(Keys.chord(selectAllModifier, "a"));
        input.sendKeys(Keys.BACK_SPACE);
        if (text != null && !text.isEmpty()) {
            input.sendKeys(text);
        }
        // Blur the textarea so Streamlit commits its React state before clicking Translate.
        input.sendKeys(Keys.TAB);
    }

    public void clickTranslate() {
        WebElement button = wait.until(ExpectedConditions.elementToBeClickable(translateButton));
        ((JavascriptExecutor) driver).executeScript("arguments[0].scrollIntoView({block: 'center'});", button);
        button.click();
    }

    public void translateQuery(String text) {
        enterQuery(text);
        clickTranslate();
    }

    public String waitForHindiOutput() {
        WebElement output = wait.until(ExpectedConditions.visibilityOfElementLocated(hindiOutputBox));
        wait.until(d -> !output.getText().trim().isEmpty());
        return output.getText().trim();
    }

    public String waitForValidationError() {
        WebElement alert = wait.until(ExpectedConditions.visibilityOfElementLocated(validationErrorAlert));
        return alert.getText().trim();
    }

    public String getOutputFontFamily() {
        WebElement output = wait.until(ExpectedConditions.visibilityOfElementLocated(hindiOutputBox));
        return output.getCssValue("font-family");
    }

    public String getMetricsText() {
        wait.until(ExpectedConditions.numberOfElementsToBeMoreThan(metricCards, 3));
        StringBuilder sb = new StringBuilder();
        for (WebElement metric : driver.findElements(metricCards)) {
            sb.append(metric.getText().replace("\n", ": ")).append(" | ");
        }
        return sb.toString();
    }

    public int getChunksCount() {
        for (WebElement metric : driver.findElements(metricCards)) {
            String txt = metric.getText();
            if (txt.contains("Chunks")) {
                String digits = txt.replaceAll("[^0-9]", "");
                if (!digits.isEmpty()) {
                    return Integer.parseInt(digits);
                }
            }
        }
        return 0;
    }

    public boolean containsDevanagari(String text) {
        return text != null && text.codePoints().anyMatch(cp -> cp >= 0x0900 && cp <= 0x097F);
    }
}

