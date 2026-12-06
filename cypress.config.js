const { defineConfig } = require("cypress");

module.exports = defineConfig({
  e2e: {
    baseUrl: "http://localhost:8501",
    defaultCommandTimeout: 20000,
    viewportWidth: 1440,
    viewportHeight: 900,
    video: false,
    supportFile: false,
  },
});

