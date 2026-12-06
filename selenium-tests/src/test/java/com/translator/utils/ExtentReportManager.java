package com.translator.utils;

import com.aventstack.extentreports.ExtentReports;
import com.aventstack.extentreports.reporter.ExtentSparkReporter;
import com.aventstack.extentreports.reporter.configuration.Theme;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

/**
 * Configures and provides a shared ExtentReports instance.
 */
public final class ExtentReportManager {

    private static ExtentReports extent;

    private ExtentReportManager() {}

    public static Path getReportsDir() {
        String configured = System.getProperty("reports.dir");
        if (configured != null && !configured.isBlank()) {
            return Paths.get(configured).toAbsolutePath();
        }
        // Default: <project_root>/reports when running inside selenium-tests/
        return Paths.get("..", "reports").toAbsolutePath().normalize();
    }

    public static synchronized ExtentReports getInstance() {
        if (extent == null) {
            try {
                Path reportsDir = getReportsDir();
                Files.createDirectories(reportsDir);
                Path reportPath = reportsDir.resolve("ExtentReport.html");

                ExtentSparkReporter spark = new ExtentSparkReporter(reportPath.toString());
                spark.config().setTheme(Theme.STANDARD);
                spark.config().setDocumentTitle("English-to-Hindi Translator — STQA Extent Report");
                spark.config().setReportName("Selenium Edge POM Test Execution (6 Critical Scenarios)");
                spark.config().setEncoding("utf-8");

                extent = new ExtentReports();
                extent.attachReporter(spark);
                extent.setSystemInfo("Application", "English-to-Hindi Query Translator (Python/Streamlit)");
                extent.setSystemInfo("Browser", "Microsoft Edge");
                extent.setSystemInfo("Framework", "Selenium 4 POM + TestNG");
            } catch (Exception e) {
                throw new RuntimeException("Failed to initialize ExtentReports", e);
            }
        }
        return extent;
    }
}

