import { chromium } from "playwright";
import { createServer } from "vite";
import path from "node:path";
import { fileURLToPath } from "node:url";
import fs from "node:fs/promises";

const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,"..");
const output=process.env.OUTPUT_WEBM||path.join(root,"output","preview.webm");
const duration=Number(process.env.VIDEO_DURATION||40);
const server=await createServer({
  root, configFile:false,
  server:{host:"127.0.0.1",port:4173,strictPort:true},
  logLevel:"error"
});
await server.listen();
let browser;
try{
 browser=await chromium.launch({headless:true,args:[
  "--no-sandbox","--disable-dev-shm-usage","--use-gl=angle",
  "--use-angle=swiftshader","--enable-webgl"
 ]});
 const page=await browser.newPage({viewport:{width:720,height:1280},deviceScaleFactor:1});
 page.on("console",m=>console.log("[browser]",m.text()));
 page.on("pageerror",e=>console.error("[pageerror]",e));
 await page.addInitScript(data=>{
  window.SCENE_TITLE=data.title;window.SCENE_HOOK=data.hook;
  window.SCENE_BODY=data.body;window.SCENE_ENDING=data.ending;
 },{
  title:process.env.SCENE_TITLE||"Dans cette ville",
  hook:process.env.SCENE_HOOK||"Une règle étrange existe.",
  body:process.env.SCENE_BODY||"Personne ne sait pourquoi.",
  ending:process.env.SCENE_ENDING||"Et toi, que ferais-tu ?"
 });
 await page.goto("http://127.0.0.1:4173/scene.html",{waitUntil:"networkidle",timeout:60000});
 await page.waitForFunction(()=>typeof window.startRecording==="function",{timeout:60000});
 await page.evaluate(d=>window.startRecording(d),duration);
 await page.waitForFunction(()=>window.recordingDone===true||!!window.recordingError,null,{timeout:(duration+180)*1000});
 const state=await page.evaluate(()=>({done:window.recordingDone,error:window.recordingError,data:window.recordingData}));
 if(!state.done||!state.data)throw new Error("Recording failed: "+(state.error||"no video data"));
 await fs.mkdir(path.dirname(output),{recursive:true});
 await fs.writeFile(output,Buffer.from(state.data,"base64"));
 console.log("Saved WebM:",output);
}finally{
 if(browser)await browser.close();
 await server.close();
}
