// Safe, dependency-free reference theme contract. Never evaluates merchant code.
export const pages = ["home","catalog","collection","product","search","cart","checkout","login","register","account","orders","confirmation","not-found"];
export const bindings = ["store","products","product","collections","cart","customer","orders","navigation"];
export const actions = ["cart.add","cart.update","cart.remove","checkout.quote","checkout.submit","customer.login","customer.register","customer.logout"];
const ids=/^[a-z][a-zA-Z0-9-]{0,47}$/;
const color=/^#[0-9a-f]{6}$/i;
export function validateValue(field,value){
 if(field.type==="text") return typeof value==="string"&&value.length<=160&&!/[<>\u0000-\u001f]/.test(value);
 if(field.type==="color") return typeof value==="string"&&color.test(value);
 if(field.type==="range") return Number.isInteger(value)&&value>=field.min&&value<=field.max;
 if(field.type==="boolean") return typeof value==="boolean";
 if(field.type==="select") return Array.isArray(field.options)&&field.options.includes(value);
 // Images are local, raster-only asset references. No arbitrary URLs, SVG or data URLs.
 if(field.type==="image") return value===""||(typeof value==="string"&&/^\/files\/[a-zA-Z0-9_-]+\.(png|jpe?g|webp|avif)$/i.test(value));
 return false;
}
export function validateSettings(schema,values){
 if(!values||typeof values!=="object"||Array.isArray(values))throw Error("Invalid settings");
 const keys=new Set(schema.map(f=>f.id));
 if(Object.keys(values).length!==keys.size||Object.keys(values).some(k=>!keys.has(k)))throw Error("Unknown or missing settings");
 for(const f of schema)if(!Object.hasOwn(values,f.id)||!validateValue(f,values[f.id]))throw Error("Invalid setting: "+f.id);
 return Object.fromEntries(schema.map(f=>[f.id,values[f.id]]));
}
export function validatePackage(manifest,schema,defaults,contract){
 if(manifest.schemaVersion!==1||manifest.engine!=="Webshop"||manifest.mode!=="reference-fixture"||!ids.test(manifest.id)||!/^\d+\.\d+\.\d+$/.test(manifest.version))throw Error("Unsupported package");
 for(const [actual,expected] of [[manifest.pages,pages],[manifest.bindings,bindings],[manifest.actions,actions]])if(!Array.isArray(actual)||actual.length!==expected.length||expected.some(x=>!actual.includes(x)))throw Error("Incomplete contract");
 if(!Array.isArray(schema)||new Set(schema.map(x=>x.id)).size!==schema.length||schema.some(f=>!ids.test(f.id)||!validateValue(f,f.default)))throw Error("Invalid schema");
 validateSettings(schema,defaults);
 if(!Array.isArray(manifest.sections)||!manifest.sections.length||new Set(manifest.sections.map(s=>s.id)).size!==manifest.sections.length||manifest.sections.some(s=>!ids.test(s.id)||!["hero","categories","product-grid","brands"].includes(s.type)||!bindings.includes(s.binding)))throw Error("Invalid sections");
 if(contract.version!==1||contract.mode!=="fixture-only"||contract.currency!=="IRR"||bindings.some(k=>!Object.hasOwn(contract.reads,k))||actions.some(k=>!Object.hasOwn(contract.actions,k)))throw Error("Invalid commerce contract");
 return true;
}
export function moveSection(order,id,delta){const i=order.indexOf(id),j=i+delta;if(i<0||j<0||j>=order.length||![-1,1].includes(delta))return [...order];const next=[...order];[next[i],next[j]]=[next[j],next[i]];return next;}
export function formatToman(irr){if(!Number.isSafeInteger(irr)||irr<0||irr%10!==0)throw Error("Invalid whole toman amount");return new Intl.NumberFormat("fa-IR").format(irr/10)+" تومان";}
