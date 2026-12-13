// Print cards.html and rulebook.html to PDF with Chromium.  node game/print_pdf.js
// (Playwright comes from the global install; NODE_PATH is set below if needed.)
const path = require("path");
const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage();
  for (const name of ["cards", "rulebook"]) {
    await pg.goto("file://" + path.join(__dirname, name + ".html"), { waitUntil: "networkidle" });
    await pg.evaluate(() => document.fonts.ready);
    await pg.pdf({ path: path.join(__dirname, name + ".pdf"), preferCSSPageSize: true, printBackground: true });
    console.log(name + ".pdf written");
  }
  await b.close();
})();
