#!/usr/bin/env node
/**
 * Generate architecture + tech-stack diagrams using Gemini 3 Pro Image.
 * Requires: GOOGLE_API_KEY or GEMINI_API_KEY env var.
 *
 * Usage:
 *   node scripts/gemini-diagrams.js
 */
const fs = require('fs');
const path = require('path');
const https = require('https');

const API_KEY = process.env.GEMINI_API_KEY || process.env.GOOGLE_API_KEY;
const MODEL = 'gemini-2.0-flash-preview-image-generation';
const ASSETS_DIR = path.join(__dirname, '..', 'assets');

const ARCH_PROMPT = `Generate a professional software architecture diagram image with these EXACT specifications:

STYLE: Dark navy blue background (#0d1b2a), white text, lighter blue card fills (#1b3a5c), white card borders, white arrows. Clean, minimal, modern tech diagram aesthetic. No gradients, no shadows, no decorative elements.

LAYOUT (6 horizontal layers, top to bottom):

Layer 1 (top row, horizontal): Four cards connected left-to-right with white arrows:
- "Browser" (subtitle: Next.js 15 · React 19)
- "Proxy Worker" (subtitle: TypeScript · Cloudflare)  
- "API Worker" (subtitle: Python · Pyodide/WASM)
- "FastAPI" (subtitle: Python 3.12 · REST API)

Layer 2 (below Browser): Two cards:
- "Tolgee" (subtitle: i18n · EN/DE/FR) - connected from Browser
- "Matrix Protocol" (subtitle: E2EE · Federated) - connected from Browser

Layer 3 (below FastAPI, three vertical columns):

LEFT COLUMN (AI Routing):
- "Not Diamond" (subtitle: Model Router) - arrow from FastAPI
- "Cloudflare AI Gateway" (subtitle: CI-enforced routing) - arrow from Not Diamond
- Three cards in a row: "Mistral Large" (Translation · France), "Apertus 8B" (RAG + Translation · Switzerland), "m2m100-1.2b" (Baseline Translation · Open-source) - arrow from AI Gateway

CENTER COLUMN (Storage):
- "Cloudflare D1" (subtitle: SQLite · EU Data Residency) - arrow from FastAPI
- "Hindsight RAG" (subtitle: Vector Search · SSE Streaming) - arrow from D1
- "Cloudflare Turnstile" (subtitle: Bot Protection) - arrow from Hindsight

RIGHT COLUMN (Observability):
- "Sentry" (subtitle: Errors) - arrow from FastAPI
- "Datadog" (subtitle: Metrics + RUM) - arrow from Sentry
- "New Relic" (subtitle: Browser APM) - arrow from Datadog
- "Laminar" (subtitle: Pipeline Tracing) - arrow from New Relic
- "Langfuse" (subtitle: LLM Quality) - arrow from Laminar

IMPORTANT: All text must be crisp and readable. Cards should have rounded corners. Arrows should be clean white lines with arrowheads. The three columns under FastAPI should be clearly separated horizontally with NO arrow crossings. Each column flows vertically downward.

Do NOT include any title text at the top of the image. Just the diagram.`;

const TECH_PROMPT = `Generate a professional tech stack diagram image with these EXACT specifications:

STYLE: Dark navy blue background (#0d1b2a), white text, lighter blue card fills (#1b3a5c), white card borders. Clean, minimal, modern tech diagram aesthetic. No gradients, no shadows, no decorative elements, no titles.

LAYOUT: 8 horizontal rows of cards, each row containing cards of that category. Cards in same row connected by subtle thin white lines. Clean vertical spacing between rows.

Row 1: Next.js 15 (React 19 · App Router), TypeScript 5 (Type-safe frontend), Tailwind CSS (Utility-first styling), Bun 1.3 (7× faster installs), Turborepo (Monorepo build), Storybook 8 (Component explorer), Playwright (E2E testing), Vitest (Unit testing)

Row 2: Python 3.12 (Pyodide/WASM runtime), FastAPI 0.111 (Async REST API), uv (Fast Python deps), BAML (Type-safe LLM gen), Hindsight (RAG pipeline)

Row 3: Mistral Large (Translation · France), Apertus 8B (RAG + Translation · Switzerland), m2m100-1.2b (Baseline · Open-source), Not Diamond (Model Router)

Row 4: Cloudflare D1 (SQLite · EU residency), Cloudflare R2 (Object storage), Cloudflare KV (Key-value cache)

Row 5: Cloudflare Workers (Edge compute), Cloudflare Pages (Static hosting), Cloudflare AI Gateway (LLM routing), Cloudflare Turnstile (Bot protection), Docker (Local dev stack), GitHub Actions (CI/CD pipeline)

Row 6: Sentry (Error tracking), Datadog (Metrics + RUM), New Relic (Browser APM), Laminar (Pipeline tracing), Langfuse (LLM quality), BrowserStack (Cross-browser E2E)

Row 7: Pytest (Backend tests), Vitest (Frontend tests), Playwright (E2E tests), Ruff (Python linter), ESLint (JS/TS linter), Chromatic (Visual regression), Locust + k6 (Load testing)

Row 8: Tolgee (i18n · EN/DE/FR)

IMPORTANT: All text must be crisp and readable. Cards should have rounded corners. No row labels on the left side - just cards in rows. Do NOT include any title text at the top of the image.`;

async function generateImage(prompt, outputPath) {
  const body = JSON.stringify({
    contents: [{ role: 'user', parts: [{ text: prompt }] }],
    generationConfig: {
      responseModalities: ['TEXT', 'IMAGE'],
    },
  });

  return new Promise((resolve, reject) => {
    const req = https.request(
      {
        hostname: 'generativelanguage.googleapis.com',
        path: `/v1beta/models/${MODEL}:generateContent?key=${API_KEY}`,
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Content-Length': Buffer.byteLength(body),
        },
      },
      (res) => {
        let data = '';
        res.on('data', (chunk) => (data += chunk));
        res.on('end', () => {
          try {
            const json = JSON.parse(data);
            if (json.error) {
              reject(new Error(json.error.message));
              return;
            }
            const parts = json.candidates?.[0]?.content?.parts || [];
            const imagePart = parts.find((p) => p.inlineData);
            if (imagePart) {
              const imgData = Buffer.from(imagePart.inlineData.data, 'base64');
              fs.writeFileSync(outputPath, imgData);
              resolve({ size: imgData.length, text: parts.find((p) => p.text)?.text || '' });
            } else {
              // Try lowercase key
              const imagePartLower = parts.find((p) => p.inline_data);
              if (imagePartLower) {
                const imgData = Buffer.from(imagePartLower.inline_data.data, 'base64');
                fs.writeFileSync(outputPath, imgData);
                resolve({ size: imgData.length, text: '' });
              } else {
                reject(new Error('No image in response. Parts: ' + JSON.stringify(parts.map((p) => Object.keys(p)))));
              }
            }
          } catch (e) {
            reject(new Error(`Parse error: ${e.message}\nRaw: ${data.slice(0, 500)}`));
          }
        });
      }
    );
    req.on('error', reject);
    req.write(body);
    req.end();
  });
}

async function main() {
  if (!API_KEY) {
    console.error('Error: Set GOOGLE_API_KEY or GEMINI_API_KEY environment variable.');
    process.exit(1);
  }

  console.log(`Using model: ${MODEL}`);
  console.log(`Output: ${ASSETS_DIR}\n`);

  // Generate architecture diagram
  console.log('Generating architecture diagram...');
  try {
    const archResult = await generateImage(ARCH_PROMPT, path.join(ASSETS_DIR, 'architecture-gemini.png'));
    console.log(`  ✓ architecture-gemini.png (${(archResult.size / 1024).toFixed(0)} KB)`);
    if (archResult.text) console.log(`  Text: ${archResult.text.slice(0, 100)}`);
  } catch (err) {
    console.error(`  ✗ Architecture failed: ${err.message}`);
  }

  // Generate tech stack diagram
  console.log('\nGenerating tech stack diagram...');
  try {
    const tsResult = await generateImage(TECH_PROMPT, path.join(ASSETS_DIR, 'tech-stack-gemini.png'));
    console.log(`  ✓ tech-stack-gemini.png (${(tsResult.size / 1024).toFixed(0)} KB)`);
    if (tsResult.text) console.log(`  Text: ${tsResult.text.slice(0, 100)}`);
  } catch (err) {
    console.error(`  ✗ Tech stack failed: ${err.message}`);
  }

  console.log('\nDone. Review the images and if satisfied, rename to replace the current PNGs.');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
