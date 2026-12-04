// Original reversible scroll choreography. No elapsed time or external assets.
export const marks=[0,.24,.50,.74,.92,1];
export const channels={
  turn:[-32,0,14,0,0,0], tilt:[12,2,-8,0,0,0],
  scale:[.86,1,1.02,1.08,3.8,4.2],
  left:[0,-22,-185,-170,-70,0],right:[0,22,185,170,70,0],
  depth:[-28,-38,55,45,-45,-90],
  wings:[.40,.75,1,1,0,0],
  platform:[1,1,1,1,1,0],
  wash:[0,0,0,0,.4,1]
};
export const chapters=[
  {id:"assemble",number:"01",title:"از یک ایده شروع کن.",description:"یک فروشگاه، با هویت مخصوص برند تو."},
  {id:"reveal",number:"02",title:"فروشگاهت را باز کن.",description:"طراحی، محصولات و تجربه خرید در کنار هم."},
  {id:"inside",number:"03",title:"همه چیز، یکپارچه.",description:"از ظاهر فروشگاه تا مدیریت کسب‌وکار."},
  {id:"launch",number:"04",title:"جهان خودت را بساز.",description:"مسیر مناسب برندت را انتخاب کن."}
];
export function clamp(value){return Number.isFinite(value)?Math.min(1,Math.max(0,value)):0}
export function chapterIndex(value){const p=clamp(value);return p<.24?0:p<.50?1:p<.79?2:3}
export function sample(channel,value){
  const values=channels[channel];
  if(!values)throw new Error("Unknown motion channel");
  const p=clamp(value);
  const exact=marks.indexOf(p);
  if(exact!==-1)return values[exact];
  let i=marks.findIndex((mark,index)=>index>0&&p<=mark);
  if(i<0)i=marks.length-1;
  const t=(p-marks[i-1])/(marks[i]-marks[i-1]);
  const smooth=t*t*(3-2*t);
  return values[i-1]+(values[i]-values[i-1])*smooth;
}
