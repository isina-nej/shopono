import {copyFileSync, mkdirSync, readFileSync, readdirSync, existsSync} from "node:fs";
import {fileURLToPath,pathToFileURL} from "node:url";
import {resolve,dirname,basename} from "node:path";

// Use the already locked OFL font package. No CDN and no font binaries committed.
export function prepareLabFonts(){
  const frontend=fileURLToPath(new URL("../",import.meta.url));
  const source=resolve(frontend,"node_modules/@fontsource-variable/vazirmatn");
  const target=resolve(frontend,"public/lab/fonts");
  const css=readFileSync(resolve(source,"index.css"),"utf8");
  const refs=[...css.matchAll(/url\(\s*['"]?(\.\/files\/[^)'"]+\.woff2)['"]?\s*\)/g)].map(m=>m[1]);
  if(!refs.length||!css.includes("Vazirmatn Variable"))throw new Error("Unexpected Vazirmatn package layout");
  mkdirSync(resolve(target,"files"),{recursive:true});
  for(const path of new Set(refs)){
    const name=basename(path);if(!/^vazirmatn-[a-z-]+-wght-normal\.woff2$/.test(name))throw new Error("Unexpected font filename "+name);
    copyFileSync(resolve(source,"files",name),resolve(target,"files",name));
  }
  const license=readdirSync(source).find(name=>/^(license|ofl)(\.txt|\.md)?$/i.test(name));
  if(!license)throw new Error("Missing font license");
  copyFileSync(resolve(source,license),resolve(target,"LICENSE.txt"));
  copyFileSync(resolve(source,"index.css"),resolve(target,"index.css"));
  return {files:new Set(refs).size};
}
if(process.argv[1]&&pathToFileURL(resolve(process.argv[1])).href===import.meta.url)console.log("Orbit Lab fonts:",prepareLabFonts());
