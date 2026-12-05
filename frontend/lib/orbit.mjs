export const chapters=[
 {id:"identity",label:"هویت",title:"از یک ایده، یک برند بساز.",description:"زبان بصری کسب‌وکارت را در طرح‌های مفهومی پیدا کن.",href:"/stores/",action:"کشف طرح‌ها",color:"#c8ed98"},
 {id:"design",label:"طراحی",title:"ظاهر، به انتخاب تو.",description:"مسیر آماده، نیمه‌اختصاصی یا اختصاصی را براساس نیازت مقایسه کن.",href:"/compare/",action:"مقایسه مسیرها",color:"#ffc39f"},
 {id:"independence",label:"استقلال",title:"فروشگاهت، فضای مستقل تو.",description:"هسته مشترک و دیتابیس مستقل؛ جداسازی داده در آزمایش محلی بررسی شده است.",href:"/about/",action:"درباره شاپونو",color:"#a9b9ff"},
 {id:"launch",label:"شروع",title:"قدم بعدی را انتخاب کن.",description:"نیازسنجی محلی، بدون ثبت سفارش یا ارسال اطلاعات.",href:"/request/",action:"شروع نیازسنجی",color:"#e5f6c6"}
];
const poses=[{spread:.28,rotation:-.32,tilt:.16,zoom:1},{spread:1.04,rotation:.46,tilt:.28,zoom:.88},{spread:.78,rotation:1.05,tilt:-.14,zoom:.93},{spread:.18,rotation:Math.PI*2,tilt:.08,zoom:1.04}];
export function clampProgress(p){return Number.isFinite(p)?Math.min(1,Math.max(0,p)):0}
export function chapterAt(p){return Math.min(3,Math.floor(clampProgress(p)*4))}
export function poseAt(p){const progress=clampProgress(p);if(progress===0)return {...poses[0]};if(progress===1)return {...poses[3]};const v=progress*3,i=Math.min(2,Math.floor(v)),t=v-i,e=t*t*(3-2*t);return Object.fromEntries(Object.keys(poses[i]).map(k=>{const a=poses[i][k],b=poses[i+1][k];return [k,Math.min(Math.max(a,b),Math.max(Math.min(a,b),a+(b-a)*e))]}))}
