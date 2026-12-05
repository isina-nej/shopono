// Original procedural UI sound design; no external audio or network requests.
export const scrollMix=speed=>Math.max(0,Math.min(1,Math.abs(speed)/1800));
export class AmbientAudio {
 constructor(){this.ctx=null;this.active=false;this.last={};}
 async toggle(){if(this.active){this.stop();return false;}return this.start();}
 async start(){
  if(this.active)return true;
  const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;
  if(!this.ctx){
   const c=this.ctx=new AC();
   this.master=c.createGain();this.master.gain.value=0;
   const limiter=c.createDynamicsCompressor();limiter.threshold.value=-18;limiter.ratio.value=8;
   this.master.connect(limiter).connect(c.destination);
   this.filter=c.createBiquadFilter();this.filter.type='lowpass';this.filter.frequency.value=240;this.filter.connect(this.master);
   for(const [freq,amp] of [[55,.12],[82.4,.045],[110,.035],[164.8,.017]]){const o=c.createOscillator(),g=c.createGain();o.frequency.value=freq;g.gain.value=amp;o.connect(g).connect(this.filter);o.start();}
   const buffer=c.createBuffer(1,c.sampleRate*2,c.sampleRate),data=buffer.getChannelData(0);let last=0;
   for(let i=0;i<data.length;i++){last=.96*last+.04*(Math.random()*2-1);data[i]=last;}
   const source=c.createBufferSource();source.buffer=buffer;source.loop=true;
   this.scrollFilter=c.createBiquadFilter();this.scrollFilter.type='bandpass';this.scrollFilter.frequency.value=380;this.scrollFilter.Q.value=.7;
   this.scrollGain=c.createGain();this.scrollGain.gain.value=0;source.connect(this.scrollFilter).connect(this.scrollGain).connect(this.master);source.start();
  }
  if(this.ctx.state!=='running'){await Promise.race([this.ctx.resume(),new Promise(resolve=>setTimeout(resolve,350))]);if(this.ctx.state!=='running')return false;}
  this.master.gain.setTargetAtTime(.42,this.ctx.currentTime,.25);this.active=true;return true;
 }
 stop(){if(!this.ctx)return;this.master.gain.setTargetAtTime(0,this.ctx.currentTime,.06);this.scrollGain.gain.setTargetAtTime(0,this.ctx.currentTime,.03);this.active=false;clearTimeout(this.scrollTimer);}
 update(p){if(this.active)this.filter.frequency.setTargetAtTime(180+p*540,this.ctx.currentTime,.1);}
 scroll(speed){
  if(!this.active)return;
  const t=this.ctx.currentTime,m=scrollMix(speed);
  this.scrollFilter.frequency.setTargetAtTime((speed<0?300:440)+m*800,t,.06);
  this.scrollGain.gain.setTargetAtTime(m*.16,t,.045);
  clearTimeout(this.scrollTimer);this.scrollTimer=setTimeout(()=>{if(this.active)this.scrollGain.gain.setTargetAtTime(0,this.ctx.currentTime,.08);},110);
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
