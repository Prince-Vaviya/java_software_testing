package com.translator.utils;

import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.TakesScreenshot;
import org.openqa.selenium.WebDriver;

/**
 * Captures PNG screenshots into the reports/screenshots directory.
 */
public final class ScreenshotUtil {

    private static final DateTimeFormatter TS_FMT = DateTimeFormatter.ofPattern("yyyyMMdd_HHmmss");

    private ScreenshotUtil() {}

    public static Path capture(WebDriver driver, String testName) {
        try {
            Path screenshotsDir = ExtentReportManager.getReportsDir().resolve("screenshots");
            Files.createDirectories(screenshotsDir);
            String fileName = testName + "_" + LocalDateTime.now().format(TS_FMT) + ".png";
            Path target = screenshotsDir.resolve(fileName);
            byte[] png = ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES);
            Files.write(target, png);
            return target;
        } catch (Exception e) {
            throw new RuntimeException("Failed to capture screenshot for " + testName, e);
        }
    }
}

