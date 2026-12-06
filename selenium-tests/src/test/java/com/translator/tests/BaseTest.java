package com.translator.tests;

import com.aventstack.extentreports.ExtentReports;
import com.aventstack.extentreports.ExtentTest;
import com.aventstack.extentreports.MediaEntityBuilder;
import com.translator.pages.TranslatorPage;
import com.translator.utils.ExtentReportManager;
import com.translator.utils.ScreenshotUtil;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.logging.FileHandler;
import java.util.logging.Logger;
import java.util.logging.SimpleFormatter;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.edge.EdgeDriver;
import org.openqa.selenium.edge.EdgeOptions;
import org.testng.ITestResult;
import org.testng.annotations.AfterClass;
import org.testng.annotations.AfterMethod;
import org.testng.annotations.AfterSuite;
import org.testng.annotations.BeforeClass;
import org.testng.annotations.BeforeMethod;
import org.testng.annotations.BeforeSuite;

/**
 * Base TestNG lifecycle managing Edge WebDriver, logging, screenshots, and Extent Reports.
 */
public abstract class BaseTest {

    protected static final Logger LOGGER = Logger.getLogger("TranslatorSeleniumTests");
    private static FileHandler logFileHandler;
    protected static ExtentReports extent;

    protected WebDriver driver;
    protected TranslatorPage translatorPage;
    protected ExtentTest test;
    protected String appUrl;

    @BeforeSuite
    public void setupSuite() throws Exception {
        Path reportsDir = ExtentReportManager.getReportsDir();
        Files.createDirectories(reportsDir);

        Path logPath = reportsDir.resolve("selenium_execution.log");
        logFileHandler = new FileHandler(logPath.toString(), false);
        logFileHandler.setFormatter(new SimpleFormatter());
        LOGGER.addHandler(logFileHandler);

        extent = ExtentReportManager.getInstance();
        LOGGER.info("Initialized ExtentReports and execution logger at " + reportsDir);
    }

    @BeforeClass
    public void setupBrowser() {
        String configuredUrl = System.getProperty("app.url");
        appUrl = (configuredUrl != null && !configuredUrl.isBlank())
                ? configuredUrl
                : "http://localhost:8501";

        String headlessProp = System.getProperty("headless", "true");
        boolean isHeadless = !"false".equalsIgnoreCase(headlessProp);

        EdgeOptions options = new EdgeOptions();
        if (isHeadless) {
            options.addArguments("--headless=new");
        }
        options.addArguments("--window-size=1440,900");
        options.addArguments("--disable-gpu");
        options.addArguments("--no-sandbox");

        LOGGER.info("Launching Microsoft Edge (headless=" + isHeadless + ") for " + appUrl);
        driver = new EdgeDriver(options);
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(3));
        translatorPage = new TranslatorPage(driver);
    }

    @BeforeMethod
    public void startTest(Method method) {
        test = extent.createTest(method.getName());
        LOGGER.info("Starting scenario: " + method.getName());
        translatorPage.open(appUrl);
        test.info("Opened application at " + appUrl);
    }

    protected void logStep(String message) {
        LOGGER.info(message);
        if (test != null) {
            test.info(message);
        }
    }

    @AfterMethod
    public void recordOutcome(ITestResult result) {
        String testName = result.getMethod().getMethodName();
        Path screenshotPath = ScreenshotUtil.capture(driver, testName);
        String relativePath = "screenshots/" + screenshotPath.getFileName().toString();

        if (result.getStatus() == ITestResult.FAILURE) {
            LOGGER.severe("FAILED: " + testName + " - " + result.getThrowable());
            test.fail(
                    result.getThrowable(),
                    MediaEntityBuilder.createScreenCaptureFromPath(relativePath).build()
            );
        } else if (result.getStatus() == ITestResult.SKIP) {
            LOGGER.warning("SKIPPED: " + testName);
            test.skip("Test skipped");
        } else {
            LOGGER.info("PASSED: " + testName + " (screenshot: " + relativePath + ")");
            test.pass(
                    "Scenario passed",
                    MediaEntityBuilder.createScreenCaptureFromPath(relativePath).build()
            );
        }
    }

    @AfterClass(alwaysRun = true)
    public void tearDownBrowser() {
        if (driver != null) {
            LOGGER.info("Closing Microsoft Edge browser.");
            driver.quit();
        }
    }

    @AfterSuite(alwaysRun = true)
    public void flushSuite() {
        if (extent != null) {
            extent.flush();
            LOGGER.info("ExtentReport flushed successfully.");
        }
        if (logFileHandler != null) {
            logFileHandler.close();
        }
    }
}

