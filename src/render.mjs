import { chromium } from "playwright";
import { createServer } from "vite";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const server = await createServer({
  root,
  configFile: false,
  server: { host: "127.0.0.1", port: 4173, strictPort: true },
  logLevel: "error"
});
await server.listen();

let browser;
try {
  browser = await chromium.launch({
    headless: true,
    args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl"]
  });
  const page = await browser.newPage({ viewport: { width: 720, height: 1280 }, deviceScaleFactor: 1 });
  page.on("console", msg => console.log("[browser]", msg.text()));
  page.on("pageerror", err => console.error("[pageerror]", err));
  await page.addInitScript((sceneData) => {
    window.SCENE_TITLE = sceneData.title;
    window.SCENE_HOOK = sceneData.hook;
    window.SCENE_BODY = sceneData.body;
    window.SCENE_ENDING = sceneData.ending;
    window.SCENE_TYPE = sceneData.type;
  }, {
    title: process.env.SCENE_TITLE || "Dans cette ville...",
    hook: process.env.SCENE_HOOK || "Dans cette ville, une règle étrange existe.",
    body: process.env.SCENE_BODY || "Personne ne sait pourquoi.",
    ending: process.env.SCENE_ENDING || "Et toi, que ferais-tu ?",
    type: process.env.SCENE_TYPE || "default"
  });
  await page.goto("http://127.0.0.1:4173/scene.html", { waitUntil: "networkidle" });
  await page.evaluate(async () => {
    await window.startRecording(42);
  });
  const output = process.env.OUTPUT_WEBM || path.join(root, "output", "preview.webm");
  await page.waitForFunction(
  () => window.recordingDone === true,
  null,
  { timeout: 180000 }
  );
  const data = await page.evaluate(() => window.recordingData);
  const fs = await import("node:fs/promises");
  await fs.writeFile(output, Buffer.from(data, "base64"));
  console.log("Saved WebM:", output);
} finally {
  if (browser) await browser.close();
  await server.close();
}
