// Original procedural UI sound design; no external audio or network requests.
export const scrollMix=speed=>Math.max(0,Math.min(1,(Math.abs(speed)-450)/1950));
export function rainProfile(speed){
 const m=scrollMix(speed);return {gain:.25*Math.pow(m,.85),cutoff:1000+1600*m,thunder:m>=.72};
}
export function thunderEligible(speed,now,next){return rainProfile(speed).thunder&&now>=next;}
export class AmbientAudio {
 constructor(){this.ctx=null;this.active=false;this.last={};this.nextThunder=Infinity;}
 async toggle(){if(this.active){this.stop();return false;}return this.start();}
 async start(){
  if(this.active&&this.ctx?.state==='running')return true;
  const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;
  if(!this.ctx){
   const c=this.ctx=new AC();
   this.master=c.createGain();this.master.gain.value=0;
   const limiter=c.createDynamicsCompressor();limiter.threshold.value=-18;limiter.ratio.value=8;
   this.master.connect(limiter).connect(c.destination);
   const buffer=c.createBuffer(2,c.sampleRate*8,c.sampleRate);
   for(let channel=0;channel<2;channel++){const data=buffer.getChannelData(channel);let rain=0,drop=0;for(let i=0;i<data.length;i++){const noise=Math.random()*2-1;rain=.6*rain+.4*noise;if(Math.random()<.002)drop=.25+Math.random()*.45;drop*=.96;data[i]=rain*(.5+drop);}}
   this.scrollFilter=c.createBiquadFilter();this.scrollFilter.type='lowpass';this.scrollFilter.frequency.value=1000;this.scrollFilter.Q.value=.3;
   this.scrollGain=c.createGain();this.scrollGain.gain.value=0;this.scrollFilter.connect(this.scrollGain).connect(this.master);this.rainBuffer=buffer;
   this.thunderBuffer=c.createBuffer(1,c.sampleRate*4,c.sampleRate);const rumble=this.thunderBuffer.getChannelData(0);let low=0;for(let i=0;i<rumble.length;i++){low=.985*low+.015*(Math.random()*2-1);rumble[i]=low*3;}
  }
  if(this.ctx.state!=='running'){await Promise.race([this.ctx.resume(),new Promise(resolve=>setTimeout(resolve,350))]);if(this.ctx.state!=='running')return false;}
  this.master.gain.setTargetAtTime(.68,this.ctx.currentTime,.25);this.active=true;this.nextThunder=this.ctx.currentTime+8+Math.random()*7;return true;
 }
 stop(){if(!this.ctx)return;this.master.gain.setTargetAtTime(0,this.ctx.currentTime,.06);this.scrollGain.gain.setTargetAtTime(0,this.ctx.currentTime,.03);this.cancelThunder();this.active=false;clearTimeout(this.scrollTimer);clearTimeout(this.rainStopTimer);this.endRain(.06);}
 startRain(){if(this.rainVoice)return;const source=this.ctx.createBufferSource();source.buffer=this.rainBuffer;source.loop=true;source.connect(this.scrollFilter);source.onended=()=>source.disconnect();source.start();this.rainVoice=source;}
 endRain(delay=.35){if(!this.rainVoice)return;const source=this.rainVoice,t=this.ctx.currentTime;this.rainVoice=null;try{source.stop(t+delay);}catch{} }
 silenceRain(){clearTimeout(this.scrollTimer);const t=this.ctx.currentTime;this.scrollGain.gain.cancelScheduledValues(t);this.scrollGain.gain.setTargetAtTime(0,t,.045);this.cancelThunder();clearTimeout(this.rainStopTimer);this.rainStopTimer=setTimeout(()=>{if(this.rainVoice){this.scrollGain.gain.cancelScheduledValues(this.ctx.currentTime);this.scrollGain.gain.setValueAtTime(0,this.ctx.currentTime);this.endRain(0);}},260);}
 scroll(speed){
  if(!this.active)return;
  const t=this.ctx.currentTime,p=rainProfile(speed);
  if(p.gain===0){this.silenceRain();return;}
  clearTimeout(this.rainStopTimer);this.startRain();
  this.scrollFilter.frequency.setTargetAtTime(p.cutoff,t,.18);
  this.scrollGain.gain.setTargetAtTime(p.gain,t,p.gain===0?.12:.16);
  if(thunderEligible(speed,t,this.nextThunder)){this.nextThunder=t+14+Math.random()*12;this.thunder();}
  clearTimeout(this.scrollTimer);this.scrollTimer=setTimeout(()=>{if(this.active)this.silenceRain();},180);
 }
 cancelThunder(){if(this.thunderVoice){const {source,gain}=this.thunderVoice;const t=this.ctx.currentTime;gain.gain.cancelScheduledValues(t);gain.gain.setTargetAtTime(0,t,.12);try{source.stop(t+.6);}catch{}this.thunderVoice=null;}}
 thunder(){
  this.cancelThunder();const c=this.ctx,t=c.currentTime,source=c.createBufferSource(),filter=c.createBiquadFilter(),gain=c.createGain();
  source.buffer=this.thunderBuffer;filter.type='lowpass';filter.frequency.value=180;filter.Q.value=.2;
  gain.gain.setValueAtTime(0,t);gain.gain.linearRampToValueAtTime(.14,t+.35);gain.gain.linearRampToValueAtTime(.065,t+1.1);gain.gain.linearRampToValueAtTime(.09,t+1.6);gain.gain.linearRampToValueAtTime(0,t+3.8);
  source.connect(filter).connect(gain).connect(this.master);this.thunderVoice={source,gain};source.onended=()=>{source.disconnect();filter.disconnect();gain.disconnect();if(this.thunderVoice?.source===source)this.thunderVoice=null;};source.start(t);source.stop(t+4);
 }
 tone(f,to,amp,duration,delay=0,type='sine'){
  const c=this.ctx,t=c.currentTime+delay,o=c.createOscillator(),g=c.createGain();
  o.type=type;o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(to,t+duration);
  g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(amp,t+.008);g.gain.exponentialRampToValueAtTime(.0001,t+duration);
  o.connect(g).connect(this.master);o.onended=()=>{o.disconnect();g.disconnect();};o.start(t);o.stop(t+duration+.01);
 }
 pulse(kind='click'){
  if(!this.active)return;
  const t=this.ctx.currentTime,interval=kind.startsWith('hover')?.09:.18;
  const key=kind.startsWith('hover')?'hover':kind;
  if(t-(this.last[key]??-Infinity)<interval)return;this.last[key]=t;
  if(kind==='hover-card'){this.tone(740,680,.018,.13);this.tone(1110,1040,.009,.16,.025);}
  else if(kind==='hover-nav'){this.tone(1046,980,.014,.085);this.tone(1568,1440,.005,.11,.015);}
  else if(kind==='hover'){this.tone(880,820,.014,.09);this.tone(1320,1240,.006,.12,.018);}
  else if(kind==='section'){this.tone(165,110,.025,.5);this.tone(247,220,.012,.4,.045);}
  else {this.tone(280,115,.035,.15,0,'triangle');this.tone(660,400,.008,.09);}
 }
}
