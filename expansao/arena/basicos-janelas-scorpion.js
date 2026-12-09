/* Measured late-entry boundary: source sample 16 is already recovery. */
(function(s){'use strict';const d=s.FIGHT_DATA.characters.scorpion,m=d.moves.normal_back_lk,fps=s.ARENA_ASSETS.characters.scorpion.fps,total=m.startup+m.active+m.recovery;
m.activeRanges=[[14,16]];m.active=2/fps;m.recovery=total-m.startup-m.active;
m.nativeWindowEvidence={source:'comparacao/passo-5/janelas-01 and limites-01/back_lk__late4',criterion:'No native contact on source sample 16, both facings; original first contacts on 14/15 retained.',unobservedBoundariesCertified:false};
// Original FFACB350 sets strike 12, FFACB370 loads A1=0x10; FFACBF90
// stores that sixteen-check lifetime, decremented at FFACC1C0 after windup.
for(const name of ['normal_airForward_lp','normal_airForward_hp']){const punch=d.moves[name],duration=punch.startup+punch.active+punch.recovery;punch.activeRanges=[[9,25]];punch.active=16/fps;punch.recovery=duration-punch.startup-punch.active;punch.nativeStrike={...punch.nativeStrike,index:12,bitAddress:'0xffaf3060'};punch.nativeWindowEvidence={controller:'0xffacb350',counterLoad:'0xffacb370',counterLoop:'0xffacc1c0',activeSamples:16,sourceWitness:'comparacao/passo-5/ar-tarde-01/airForward_lp__away20',fullWindowCertified:false};}
})(typeof window==='undefined'?globalThis:window);
