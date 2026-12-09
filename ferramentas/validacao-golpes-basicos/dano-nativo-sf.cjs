// Arithmetic translated from the local game's 68k routines, without emulation.
exports.nextRandom=state=>((state>>>1)|((((state>>>1)^(state>>>9))&1)<<15))&65535;
exports.calculate=function(tables,descriptor,{attackerHealth=144,victimHealth=144,attackerProfile=16,defense=5,roll=0,alternate=true}={}){
 if(descriptor.class>=32)throw Error('Life-dependent damage class is not supported by this normal-attack evaluator');
 const base=(alternate?tables.alternate:tables.normal)[descriptor.class][attackerProfile],group=attackerHealth<60?descriptor.rngLow:descriptor.rngHigh;
 if(!tables.random[group])throw Error('Missing native damage random table '+group);
 let damage=Math.max(1,base+tables.random[group][roll&31]);damage=Math.max(1,damage-((damage*defense)>>>5));
 if(victimHealth<31){const coefficient=tables.lowHealth[Math.max(0,victimHealth|0)];damage=Math.max(1,damage-((damage*coefficient)>>>5));}
 return damage;
};
