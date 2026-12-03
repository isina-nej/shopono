export const services = [
 {id:"ready",name:"آماده",en:"READY",number:"01",title:"سریع و ساده شروع کن",description:"یک طرح پایه انتخاب کن و مسیر راه‌اندازی فروشگاهت را مشخص کن.",href:"/stores/",action:"دیدن فروشگاه‌ها",features:["انتخاب طرح پایه","راه‌اندازی استاندارد","مدیریت مستقل فروشگاه"]},
 {id:"studio",name:"نیمه‌اختصاصی",en:"STUDIO",number:"02",title:"هم‌سو با هویت برند تو",description:"از یک طرح پایه شروع کن؛ طراحی را با رنگ، ساختار و نیازهای برندت هماهنگ کن.",href:"/studio/",action:"آشنایی با استودیو",features:["انتخاب طرح پایه","شخصی‌سازی حرفه‌ای","تأیید طرح قبل از تحویل"]},
 {id:"custom",name:"اختصاصی",en:"CUSTOM",number:"03",title:"ساخته‌شده برای کسب‌وکار تو",description:"نیازهای خاصت را تعریف کن تا مسیر طراحی و توسعه اختصاصی بررسی شود.",href:"/custom/",action:"بررسی طراحی اختصاصی",features:["نیازسنجی","طراحی و توسعه اختصاصی","تحویل مرحله‌ای"]}
];
export const categories = [{id:"all",name:"همه"},{id:"fashion",name:"پوشاک"},{id:"beauty",name:"زیبایی"},{id:"home",name:"خانه و دکور"},{id:"tech",name:"دیجیتال"}];
export const stores = [
 {slug:"atelier",name:"آتلیه",latin:"atelier.",category:"fashion",tag:"پوشاک و مد",tone:"clay",headline:"سادگی، هر روز.",summary:"چیدمان تحریریه‌ای برای برندهای پوشاک و اکسسوری؛ مجموعه‌ها، تصویر محصول و روایت برند.",products:["کت روزمره","کیف شهری","پیراهن لینن"]},
 {slug:"bloom",name:"بلوم",latin:"bloom",category:"beauty",tag:"زیبایی و مراقبت",tone:"rose",headline:"مراقبت، یک عادت زیبا.",summary:"هویت نرم و آرام برای معرفی محصولات مراقبتی، روتین‌ها و جزئیات محصول.",products:["سرم صورت","کرم روز","روغن بدن"]},
 {slug:"forma",name:"فرما",latin:"forma",category:"home",tag:"خانه و دکور",tone:"sage",headline:"خانه، به سبک تو.",summary:"فضای مینیمال برای دکوراسیون، مبلمان و مجموعه‌های منتخب.",products:["صندلی فرم","چراغ رومیزی","گلدان سنگی"]},
 {slug:"pulse",name:"پالس",latin:"pulse",category:"tech",tag:"کالای دیجیتال",tone:"ink",headline:"فناوری برای هر روز.",summary:"چیدمان واضح برای محصولات دیجیتال و معرفی مشخصات فنی.",products:["هدفون","بلندگو","ساعت هوشمند"]}
];
export function filterStores(category="all", query="") {
 const normalized=String(query).trim().toLocaleLowerCase("fa").replace(/ي/g,"ی").replace(/ك/g,"ک");
 return stores.filter(s=>(category==="all"||s.category===category)&&[s.name,s.latin,s.tag,s.summary].join(" ").toLocaleLowerCase("fa").includes(normalized));
}
export function recommend({customization,budget,assistance}) {
 if(customization==="high") return "custom";
 if(customization==="medium"||assistance==="yes") return "studio";
 return budget==="high"&&assistance==="unsure"?"studio":"ready";
}
export function createBrief({business,customization,budget,assistance}) {
 const options={business:["fashion","beauty","home","tech","other"],customization:["low","medium","high"],budget:["low","medium","high"],assistance:["yes","no","unsure"]};
 for(const [key,allowed] of Object.entries(options)) if(!allowed.includes({business,customization,budget,assistance}[key])) throw new Error("Invalid brief selection");
 const choice=recommend({customization,budget,assistance});
 const label={fashion:"پوشاک",beauty:"زیبایی",home:"خانه و دکور",tech:"دیجیتال",other:"سایر",low:"کم",medium:"متوسط",high:"زیاد",yes:"بله",no:"خیر",unsure:"نامشخص"};
 return {choice,text:["خلاصه نیازسنجی Shopono (آزمایشی)","صنف: "+label[business],"میزان شخصی‌سازی: "+label[customization],"بودجه نسبی: "+label[budget],"نیاز به طراح: "+label[assistance],"پیشنهاد اولیه: "+services.find(s=>s.id===choice).name,"این خلاصه فقط روی دستگاه شما آماده شده و ارسال نشده است."].join("\n")};
}
