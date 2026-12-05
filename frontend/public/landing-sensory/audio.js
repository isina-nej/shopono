// Original procedural audio; never autoplays.
export const clamp=(n,min=0,max=1)=>Math.min(max,Math.max(min,n));
export function scrollVoice(delta,ms){
 const speed=clamp(Math.abs(delta)/Math.max(8,ms)/2.4);
 return {speed,gain:Math.abs(delta)<.5?0:.095*Math.pow(speed,.65),frequency:260+speed*1900,pan:Math.sign(delta)*.28};
}
export class AmbientAudio{
 constructor(){this.ctx=null;this.active=false;this.lastFx=new Map();this.volume=.65;}
 build(){
  const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;
  const c=this.ctx=new AC(),master=this.master=c.createGain();master.gain.value=0;
  const limiter=c.createDynamicsCompressor();limiter.threshold.value=-16;limiter.ratio.value=5;master.connect(limiter).connect(c.destination);
  const bed=this.bed=c.createBiquadFilter();bed.type='lowpass';bed.frequency.value=420;bed.connect(master);
  for(const [freq,amp] of [[55,.07],[82.407,.028],[130.813,.016],[164.814,.012]]){
   const o=c.createOscillator(),g=c.createGain();o.type='sine';o.frequency.value=freq;g.gain.value=amp;o.connect(g).connect(bed);o.start();
  }
  const length=c.sampleRate*3,buffer=c.createBuffer(1,length,c.sampleRate),data=buffer.getChannelData(0);
  let last=0;for(let i=0;i<length;i++){last=(last+(Math.random()*2-1)*.025)/1.025;data[i]=last*3;}
  const source=c.createBufferSource();source.buffer=buffer;source.loop=true;
  const filter=this.scrollFilter=c.createBiquadFilter();filter.type='bandpass';filter.frequency.value=620;filter.Q.value=.75;
  const gain=this.scrollGain=c.createGain();gain.gain.value=0;source.connect(filter).connect(gain);
  if(c.createStereoPanner){this.pan=c.createStereoPanner();gain.connect(this.pan).connect(master);}else gain.connect(master);
  source.start();return true;
 }
 async toggle(){
  if(this.active){this.stop();return false;}
  if(!this.ctx&&!this.build())return false;
  await this.ctx.resume();if(this.ctx.state!=='running')return false;
  this.active=true;this.master.gain.setTargetAtTime(this.volume,this.ctx.currentTime,.12);this.pulse('section');return true;
 }
 setVolume(value){this.volume=clamp(value);if(this.active)this.master.gain.setTargetAtTime(this.volume,this.ctx.currentTime,.06);}
 stop(){if(!this.ctx)return;this.active=false;const t=this.ctx.currentTime;this.master.gain.setTargetAtTime(0,t,.045);this.scrollGain.gain.cancelScheduledValues(t);this.scrollGain.gain.setTargetAtTime(0,t,.045);}
 update(p){if(this.active)this.bed.frequency.setTargetAtTime(250+clamp(p)*580,this.ctx.currentTime,.15);}
 scroll(delta,ms){
  if(!this.active)return;const t=this.ctx.currentTime,v=scrollVoice(delta,ms),g=this.scrollGain.gain;
  this.scrollFilter.frequency.setTargetAtTime(v.frequency,t,.045);if(this.pan)this.pan.pan.setTargetAtTime(v.pan,t,.065);
  g.cancelScheduledValues(t);g.setTargetAtTime(v.gain,t,.035);g.setTargetAtTime(0,t+.075,.095);
 }
 pulse(kind='click'){
  if(!this.active)return;const c=this.ctx,t=c.currentTime,previous=this.lastFx.get(kind)??-Infinity;
  if(t-previous<(kind==='hover'?.12:kind==='section'?.7:.065))return;this.lastFx.set(kind,t);
  const notes=kind==='hover'?[660]:kind==='section'?[220,329.63,440]:[440,659.25];
  notes.forEach((f,i)=>{const start=t+i*.035,o=c.createOscillator(),g=c.createGain();o.type='sine';o.frequency.setValueAtTime(f,start);o.frequency.exponentialRampToValueAtTime(f*.89,start+.18);g.gain.setValueAtTime(.0001,start);g.gain.exponentialRampToValueAtTime(kind==='hover'?.012:.031,start+.012);g.gain.exponentialRampToValueAtTime(.0001,start+.25);o.connect(g).connect(this.master);o.onended=()=>{o.disconnect();g.disconnect();};o.start(start);o.stop(start+.27);});
 }
}
