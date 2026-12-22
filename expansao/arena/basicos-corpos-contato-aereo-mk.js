/* Native late aerial contacts: the collision clock keeps running during owner pause. */
(function(s){
 const M=s.FightMovement,resolve=M.resolve;
 M.resolve=function(g){
  const owner=g.players.length===2&&g.players.find(p=>p.id==='scorpion'&&!p.airborne&&p.action&&g.definition(p).moves[p.action.name]?.air&&p.jumpKind==='jumpForward');
  const target=owner&&g.players.find(p=>p!==owner&&g.bank[p.id].universe==='mk');
  const rt=target?.reaction,profile=rt&&s.FightReactions.profile(g,rt.profile);
  const relevant=owner&&target&&(target.input.down||rt?.nativePriorVisual?.preparedCrouch)&&(!rt||rt.owner===owner.index&&['scorpion_airForward_hp','scorpion_airForward_hk'].includes(profile?.id));
  if(!relevant)return resolve(g);
  const collidable=g.bodyCollidable;g.bodyCollidable=()=>false;
  try{resolve(g);}finally{if(collidable)g.bodyCollidable=collidable;else delete g.bodyCollidable;}
  if(!rt||rt.controlFree||rt.index===0||rt.nativeAerialBodyIndex===rt.index)return;
  const row=profile.samples[rt.index],previous=profile.samples[rt.nativeAerialBodyIndex??0];rt.nativeAerialBodyIndex=rt.index;
  if(profile.knockdown&&rt.index===1)return;
  const a=M.profile(g,owner),b=M.profile(g,target),clearance=((a?.bodyClearanceHeight||38)+(b?.bodyClearanceHeight||38))/2;
  const step=g.definition(owner).nativeGroundPush?.maximumPerSample||3;
  const minimum=(a?.pushHalfWidth||23)+(b?.pushHalfWidth||23)+(profile.knockdown?step:0),direction=target.x>=owner.x?1:-1;
  if(Math.abs(target.y-owner.y)>=clearance||Math.abs(target.x-owner.x)>=minimum)return;
  // Native body separation replaces a smaller reaction displacement in that
  // sample. Keep the accumulated correction in the reaction origin, so a
  // sub-frame update cannot overwrite it with the captured absolute path.
  const displacement=Math.max(0,row.x-previous.x),targetShift=Math.max(0,step-displacement);
  owner.x-=step*direction;target.x+=targetShift*direction;rt.originX+=targetShift*direction;
  const edge=s.ARENA_RULES.edge,max=s.ARENA_RULES.width-edge;
  owner.x=Math.max(edge,Math.min(max,owner.x));target.x=Math.max(edge,Math.min(max,target.x));
 };
 s.NATIVE_AERIAL_BODY_CONTACT_STATUS={scope:'Two MK fighters; late Scorpion forward aerial contact against crouching target',independentValidationComplete:false};
})(typeof window==='undefined'?globalThis:window);
