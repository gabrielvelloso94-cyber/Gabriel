// Print an HTML document to PDF with a branded running footer.
// Usage: node render.js <in.html> <out.pdf> <footer label> <pin.png>
// Page 1 (the cover) is printed without the footer; pdfunite joins the parts.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

(async () => {
  const [html, pdf, label, pinPath] = process.argv.slice(2);
  const pin = 'data:image/png;base64,' + fs.readFileSync(pinPath).toString('base64');
  const footer = `
  <div style="width:100%; margin:0 15mm; padding-top:2mm; border-top:0.5px solid #d6d6d6;
       display:flex; align-items:center; gap:6px; font-family:Helvetica,Arial,sans-serif;
       font-size:7px; letter-spacing:1.4px; text-transform:uppercase; color:#8a8a8a;">
    <img src="${pin}" style="height:9px">
    <span style="color:#1a1a1a; letter-spacing:1.6px">Pinpoint <b>Cafe</b></span>
    <span style="margin-left:auto">${label} &nbsp;·&nbsp; <span class="pageNumber"></span></span>
  </div>`;
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(html), { waitUntil: 'load' });
  const cover = pdf + '.cover.pdf', body = pdf + '.body.pdf';
  await page.pdf({ path: cover, preferCSSPageSize: true, printBackground: true, pageRanges: '1' });
  await page.pdf({ path: body, preferCSSPageSize: true, printBackground: true, pageRanges: '2-',
                   displayHeaderFooter: true, headerTemplate: '<span></span>', footerTemplate: footer });
  await browser.close();
  execFileSync('pdfunite', [cover, body, pdf]);
  fs.unlinkSync(cover); fs.unlinkSync(body);
})();
