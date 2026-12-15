#!/usr/bin/env bash
# Builds paper.pdf from paper.md: pandoc makes the HTML, headless Chromium prints it.
set -euo pipefail
cd "$(dirname "$0")"
pandoc paper.md -s --css style.css --metadata pagetitle="paper" -o paper.html
node -e '
const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto("file://" + process.cwd() + "/paper.html", { waitUntil: "load" });
  await p.pdf({ path: "paper.pdf", preferCSSPageSize: true, printBackground: true });
  await b.close();
})();'
python3 -c "import re;print(len(re.findall(rb'/Type\s*/Page[^s]', open('paper.pdf','rb').read())), 'pages')"
