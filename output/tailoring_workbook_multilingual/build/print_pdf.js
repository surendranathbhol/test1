// Prints an HTML file to an A4 PDF with the pre-installed Chromium.
// Usage: node print_pdf.js <input.html> <output.pdf>
// Page size and margins come from the CSS @page rules.
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const [input, output] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(input), { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: output, preferCSSPageSize: true, printBackground: true });
  await browser.close();
})();
