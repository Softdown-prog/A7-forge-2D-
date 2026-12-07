// Ice burst: ground shockwave, rising faceted crystals and deterministic fragments.
(() => {
  "use strict";
  const A=window.A7CanvasDetail, tau=2*Math.PI;
  const clamp=(x)=>Math.max(0,Math.min(1,x));
  function crystal(ctx,x,y,w,h,lean,base,accent,alpha){
    const top=[x+lean,y-h], left=[x-w,y-h*.31], right=[x+w,y-h*.25], foot=[x,y];
    const ridge=[x+lean*.65,y-h*.43], rgb=A.rgb;
    A.polygon(ctx,[foot,left,top,right],rgb(base,.58,alpha),rgb(base,.40,alpha),.015);
    A.polygon(ctx,[foot,left,top,ridge],rgb(base,1.1,alpha));
    A.polygon(ctx,[foot,ridge,top,right],rgb(A.mix(base,accent,.56),1,alpha));
    A.polygon(ctx,[left,top,ridge],rgb(accent,1,alpha));
    A.line(ctx,[left,top,ridge,foot],rgb(accent,1,.82*alpha),.014);
    A.line(ctx,[[x-w*.55,y-h*.25],[x+lean*.25,y-h*.48]],rgb(accent,1,.5*alpha),.012);
  }
  A.frost=(ctx,r,t)=>{
    const base=r.baseColor, accent=r.accentColor, rgb=A.rgb;
    const env=Math.sin(Math.PI*t)**.72, radius=r.radius, aspect=r.groundAspect;
    const front=radius*(.18+.72*t);
    // Layered ground projection and expanding elliptical shockwave.
    ctx.save();ctx.scale(1,aspect);
    A.glow(ctx,0,0,front+.06,base,.36*env);
    for(const [scale,width,alpha,c] of [[1,.095,.22,base],[1,.038,.85,accent],[.70,.019,.56,base]]){
      ctx.beginPath();ctx.arc(0,0,front*scale,0,tau);
      ctx.strokeStyle=rgb(c,1,alpha*env);ctx.lineWidth=width;ctx.stroke();
    }
    for(let i=0;i<12;i++){
      const angle=i*tau/12+.12;
      const p=(d,a=angle)=>[Math.cos(a)*d,Math.sin(a)*d];
      A.line(ctx,[p(front*.31),p(front*.55,angle+.07),p(front*.91)],
        rgb(accent,1,.68*env),.018);
      A.line(ctx,[p(front*.55,angle+.07),p(front*.69,angle+.20)],
        rgb(base,1.25,.7*env),.017);
    }
    ctx.restore();
    // Each crystal has a fixed place; staggered growth and fade keep motion coherent.
    const crystals=[];
    for(let i=0;i<10;i++){
      const angle=i*tau/10+.31, dist=radius*(.33+.33*((i*7)%5)/4);
      const delay=.04+.035*(i%4), age=clamp((t-delay)/.34);
      const grow=Math.sin(age*Math.PI/2);
      const fade=clamp((1-t)/.23);
      if(age<=0||fade<=0)continue;
      const x=Math.cos(angle)*dist, y=Math.sin(angle)*dist*aspect+.07;
      const h=(.23+.13*((i*3)%5)/4)*grow;
      crystals.push({x,y,w:(.042+.025*(i%3))*grow,h,lean:.035*Math.cos(angle),alpha:env*fade});
    }
    // Back crystals first; ground anchor is never moved.
    crystals.sort((a,b)=>a.y-b.y).forEach(c=>crystal(ctx,c.x,c.y,c.w,c.h,c.lean,base,accent,c.alpha));
    // Small airborne ice shards, with stable positions derived solely from frame time.
    for(let i=0;i<16;i++){
      const angle=i*tau/16+.23, speed=.55+.2*((i*11)%7)/6;
      const dist=radius*(.12+speed*t), x=Math.cos(angle)*dist;
      const y=Math.sin(angle)*dist*aspect-.18*Math.sin(Math.PI*t);
      const a=env*(.45+.45*((i*5)%7)/6), w=.017+.008*(i%3);
      A.polygon(ctx,[[x,y-w*2],[x+w,y],[x,y+w*1.4],[x-w,y]],rgb(accent,1,a));
    }
    A.glow(ctx,0,-.06,.25,accent,.24*env*(1-t));
  };
})();
