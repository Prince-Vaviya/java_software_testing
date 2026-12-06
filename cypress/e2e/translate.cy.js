describe("English to Hindi Translator - Cypress E2E Scenario", () => {
  it("translates a valid English query into Devanagari Hindi", () => {
    cy.visit("/");

    cy.get("textarea[aria-label='Enter English query']", { timeout: 20000 })
      .should("be.visible")
      .click()
      .clear()
      .type("Where is the nearest railway station?")
      .blur();

    cy.contains("button", "Translate to Hindi").click();

    cy.get(".hindi-output", { timeout: 25000 })
      .should("be.visible")
      .invoke("text")
      .then((text) => {
        const trimmed = text.trim();
        expect(trimmed.length).to.be.greaterThan(0);
        // Verify Devanagari Unicode range (U+0900 - U+097F)
        expect(/[\u0900-\u097F]/.test(trimmed)).to.equal(true);
      });
  });
});

