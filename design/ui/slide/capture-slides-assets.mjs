import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..", "..", "..");
const ASSETS_DIR = path.join(__dirname, "assets");
const BASE_URL = "http://127.0.0.1:5174";

const require = createRequire(import.meta.url);
const { chromium } = require(path.join(REPO_ROOT, "apps", "web", "node_modules", "playwright"));

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function main() {
  fs.mkdirSync(ASSETS_DIR, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({
    viewport: { width: 1600, height: 900 },
    deviceScaleFactor: 1,
    colorScheme: "dark",
  });
  await context.addInitScript(() => {
    try {
      localStorage.setItem("avrig-theme", "dark");
    } catch {}
  });
  const page = await context.newPage();

  // 1. Landing Page
  await page.goto(`${BASE_URL}/`, { waitUntil: "domcontentloaded" });
  await sleep(600);
  await page.screenshot({ path: path.join(ASSETS_DIR, "slide-landing.png") });

  // 2. Overview Board (Software Engineering with Board/Gantt + Late filter)
  await page.goto(`${BASE_URL}/workspace`, { waitUntil: "domcontentloaded" });
  await sleep(500);
  await page.locator('[data-tab="overview"], [data-view="overview"], button:has-text("Overview")').first().click();
  await sleep(400);
  await page.screenshot({ path: path.join(ASSETS_DIR, "slide-overview.png") });

  // 3. Overview > Analytics (Cost & Cache observability)
  await page.locator('#ov-tabs button, .ov-tab').filter({ hasText: 'Analytics' }).first().click();
  await sleep(450);
  await page.screenshot({ path: path.join(ASSETS_DIR, "slide-analytics.png") });

  // 4. Artifact > Data Modelling (Interactive Crow's Foot ERD)
  await page.locator('[data-tab="artifact"], [data-view="artifact"], button:has-text("Artifact")').first().click();
  await sleep(350);
  const erdItem = page.locator('button:has-text("enterprise-data-model.erd"), button:has-text("Enterprise Data Model")').first();
  if ((await erdItem.count()) > 0) {
    await erdItem.click();
    await sleep(450);
    await page.screenshot({ path: path.join(ASSETS_DIR, "slide-erd.png") });
  }

  // 5. Standalone Workflow Designer
  await page.goto(`${BASE_URL}/workflow`, { waitUntil: "domcontentloaded" });
  await sleep(500);
  await page.screenshot({ path: path.join(ASSETS_DIR, "slide-workflow.png") });

  await context.close();
  await browser.close();

  // Copy already-verified dark-mode live DeskRPG screenshot if present
  const voSrc = "C:/Users/wwidj/.gemini/antigravity/brain/c99f9d8b-bef0-4448-91bb-79a3ac617a90/scratch/demo-vo-check.png";
  const voFallback = path.join(REPO_ROOT, "design", "ui", "prototype", "vo-deskrpg-preview.jpg");
  if (fs.existsSync(voSrc)) {
    fs.copyFileSync(voSrc, path.join(ASSETS_DIR, "slide-vo.png"));
  } else if (fs.existsSync(voFallback)) {
    fs.copyFileSync(voFallback, path.join(ASSETS_DIR, "slide-vo.jpg"));
  }
  console.log("Captured slide assets in:", ASSETS_DIR);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
