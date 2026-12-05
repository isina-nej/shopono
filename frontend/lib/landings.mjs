export const landings=[
 {slug:"cinematic",number:"01",name:"Cinematic",label:"سینمایی",description:"تجربه فعلی با روایت اسکرول و صحنه سه‌بعدی.",href:"/",accent:"#d5f277"},
 {slug:"launch",number:"02",name:"Launch",label:"استارتاپی",description:"تمرکز بر شروع سریع، انتخاب طرح و مسیر ساخت فروشگاه.",href:"/landings/launch/",accent:"#b9fa57"},
 {slug:"atelier",number:"03",name:"Atelier",label:"لوکس و استودیویی",description:"تایپوگرافی تحریریه‌ای، هویت برند و طراحی اختصاصی.",href:"/landings/atelier/",accent:"#b8814d"},
 {slug:"command",number:"04",name:"Command",label:"تکنولوژی و SaaS",description:"نمای معماری، استقلال فروشگاه و امکانات مدیریتی.",href:"/landings/command/",accent:"#92a8ff"},
 {slug:"orbit",number:"05",name:"Orbit",label:"سینمایی WebGL",description:"روایت سه‌بعدی ساخت برند با صحنه تعاملی و چهار فصل.",href:"/landings/orbit/",accent:"#c8ed98"},
 {slug:"classic",number:"06",name:"V1 Classic",label:"نسخه کلاسیک",description:"طراحی اولیه روشن و بدون انیمیشن پیچیده.",href:"/landings/classic/",accent:"#174e43"},
 {slug:"creative",number:"07",name:"V2 Creative",label:"خلاق سه‌بعدی",description:"هروی بنفش اصلی با مجسمه WebGL و پیش‌نمایش تعاملی.",href:"/landings/creative/",accent:"#c6b2ff"},
 {slug:"green",number:"08",name:"V4 Green",label:"استودیوی سبز تعاملی",description:"Canvas، تغییر قالب، رنگ و نوع دستگاه.",href:"/landing-green/index.html",accent:"#d9fb84",kind:"static"},
 {slug:"resonance",number:"09",name:"V4 Resonance — Night Walk",label:"قدم‌زنی سینمایی",description:"قدم‌زدن اسکرول‌محور، صدای هماهنگ قدم‌ها و نوبار پویا.",href:"/landing/index.html",accent:"#d9a77f",kind:"static"},
 {slug:"orbit-lab",number:"10",name:"Orbit Lab",label:"آزمایشگاه تجارت مستقل",description:"طراحی مشکی و سبز اسیدی، WebGL، استودیو تعاملی و تغییر زبان فارسی و انگلیسی.",href:"/lab/index.html",accent:"#d9ff43",kind:"static"},
 {slug:"resonance-original",number:"11",name:"Resonance Original",label:"نسخه سینمایی اصلی",description:"نسخه مسی اولیه با گالری و جلوه‌های صوتی اختیاری.",href:"/landing-resonance-original/index.html",accent:"#d9a77f",kind:"static"},
 {slug:"resonance-sensory",number:"12",name:"Resonance Sensory",label:"تجربه حسی",description:"طراحی سرمه‌ای، کنترل شدت صدا و صفحات اختصاصی.",href:"/landing-sensory/index.html",accent:"#92a8ff",kind:"static"}
];
export const alternativeLandings=landings.filter(x=>x.slug!=="cinematic"&&x.kind!=="static");
