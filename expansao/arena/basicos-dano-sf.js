/* Original CPS2 basic damage arithmetic. Crossover contacts share a server RNG. */
(function(s){'use strict';const data=s.NATIVE_SF_BASIC_DAMAGE;
function nextRandom(state){return ((state>>>1)|((((state>>>1)^(state>>>9))&1)<<15))&65535;}
function calculate(tables,descriptor,attackerHealth,victimHealth,profile,defense,roll){
 if(descriptor.class>=32)throw Error('Unsupported life-dependent normal damage class');
 const group=attackerHealth<60?descriptor.rngLow:descriptor.rngHigh;
 let value=Math.max(1,tables.alternate[descriptor.class][profile]+tables.random[group][roll&31]);
 value=Math.max(1,value-((value*defense)>>>5));
 if(victimHealth<31)value=Math.max(1,value-((value*tables.lowHealth[Math.max(0,victimHealth|0)])>>>5));
 return value;
}
for(const[id,moves]of Object.entries(data.characters))for(const[name,timeline]of Object.entries(moves))s.FIGHT_DATA.characters[id].moves[name].nativeSFBasicDamage=timeline;
const Base=s.FightArena;s.FightArena=class NativeSfBasicDamageArena extends Base{
 hit(attacker,defender,move,source){
  const timeline=move.nativeSFBasicDamage,action=attacker.action;
  if(!timeline||!action||defender.health<=0||defender.invulnerable>0)return super.hit(attacker,defender,move,source);
  const index=Math.floor((action.time+1e-9)*(move.sampleRate||this.bank[attacker.id].fps)),descriptor=timeline[Math.min(index,timeline.length-1)];
  if(!descriptor)return super.hit(attacker,defender,move,source);
  this.sfDamageRandomState=nextRandom(this.sfDamageRandomState||0xace1);
  const own=data.defenses[attacker.id],target=data.defenses[defender.id]||data.defenses.ryu;
  const native=calculate(data.tables,descriptor,Math.round(attacker.health/this.rules.health*144),Math.round(defender.health/this.rules.health*144),own.profile,target.values[target.profile],this.sfDamageRandomState&31);
  const result=super.hit(attacker,defender,{...move,damage:native/144*this.rules.health},source);
  if(result&&attacker.action?.contactResult==='hit')this.events.at(-1).nativeBasicDamage={units:native,descriptor:descriptor.address,randomState:this.sfDamageRandomState,defenderProfile:data.defenses[defender.id]?'original-character':'standard-human-crossover'};
  return result;
 }
 snapshot(...args){return {...super.snapshot(...args),sfDamageRandomState:this.sfDamageRandomState||0xace1};}
};
s.NativeSfBasicDamage={nextRandom,calculate,data,status:'Original arithmetic and descriptors; server contact clock and standard human profile for MK targets are explicit crossover rules.'};
})(typeof window==='undefined'?globalThis:window);
