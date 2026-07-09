#!/usr/bin/env node
/**
 * Convert SVGs to high-quality PNGs using Playwright's Chromium.
 * Renders exactly like a browser — fonts, anti-aliasing, everything.
 *
 * Usage:
 *   node scripts/svg-to-png.js assets/architecture.svg assets/tech-stack.svg
 *   node scripts/svg-to-png.js assets/*.svg
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

async function convertSvgToPng(svgPath, outputPath, scale = 2) {
  const svgContent = fs.readFileSync(svgPath, 'utf-8');

  // Extract viewBox dimensions
  const viewBoxMatch = svgContent.match(/viewBox="([^"]+)"/);
  if (!viewBoxMatch) {
    console.error(`  ✗ No viewBox found in ${svgPath}`);
    return false;
  }
  const [, , vbWidth, vbHeight] = viewBoxMatch[1].split(/\s+/).map(Number);

  const browser = await chromium.launch();
  const page = await browser.newPage({
    viewport: { width: vbWidth, height: vbHeight },
    deviceScaleFactor: scale,
  });

  // Create a minimal HTML page that renders the SVG
  const html = `<!DOCTYPE html>
<html>
<head>
<style>
  * { margin: 0; padding: 0; }
  body { background: transparent; }
  svg { display: block; }
</style>
</head>
<body>${svgContent}</body>
</html>`;

  await page.setContent(html, { waitUntil: 'networkidle' });
  await page.waitForTimeout(500); // let fonts settle

  await page.screenshot({
    path: outputPath,
    fullPage: true,
    type: 'png',
  });

  await browser.close();
  return true;
}

async function main() {
  const args = process.argv.slice(2);
  if (args.length === 0) {
    console.error('Usage: node svg-to-png.js <input.svg> [input2.svg ...]');
    process.exit(1);
  }

  const scale = 2; // 2x for retina
  console.log(`Converting ${args.length} SVG(s) at ${scale}x scale...\n`);

  for (const svgPath of args) {
    const absPath = path.resolve(svgPath);
    const pngPath = absPath.replace(/\.svg$/, '.png');
    const name = path.basename(svgPath);

    process.stdout.write(`  ${name} → `);
    const ok = await convertSvgToPng(absPath, pngPath, scale);
    if (ok) {
      const stats = fs.statSync(pngPath);
      console.log(`${path.basename(pngPath)} (${(stats.size / 1024).toFixed(0)} KB)`);
    }
  }

  console.log('\nDone.');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
