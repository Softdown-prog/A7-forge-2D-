// Layered magical orb: luminous core, curved wake and revolving energy filaments.
(() => {
  "use strict";
  const A=window.A7CanvasDetail, tau=2*Math.PI;
  A.orb=(ctx,r,phase)=>{
    const base=r.baseColor, accent=r.accentColor, rgb=A.rgb;
    const pulse=.5+.5*Math.cos(phase), cx=.23, rad=.235+.022*pulse;
    const tail=ctx.createLinearGradient(-.86,0,cx,0);
    tail.addColorStop(0,rgb(base,1,0));tail.addColorStop(.45,rgb(base,1,.43));
    tail.addColorStop(1,rgb(accent,1,.88));
    ctx.beginPath();ctx.moveTo(-.86,0);
    ctx.bezierCurveTo(-.52,-.025,-.14,-.22,cx,-.15);
    ctx.lineTo(cx,.15);ctx.bezierCurveTo(-.14,.22,-.52,.025,-.86,0);
    ctx.fillStyle=tail;ctx.fill();
    for(let k=0;k<3;k++){
      const side=k-1;
      ctx.beginPath();ctx.moveTo(-.75,side*.035);
      ctx.bezierCurveTo(-.48,side*.09+.025*Math.sin(phase+k),
        -.19,side*.14+.03*Math.cos(phase+k),cx,side*.085);
      ctx.strokeStyle=rgb(accent,1,.30+.35*Math.sin(phase+k)**2);
      ctx.lineWidth=.018+.006*(k===1);ctx.stroke();
    }
    A.glow(ctx,cx,0,.43,base,.76);
    const core=ctx.createRadialGradient(cx-.065,-.07,.015,cx,0,rad);
    core.addColorStop(0,rgb([255,255,255]));
    core.addColorStop(.20,rgb(accent,1.15));
    core.addColorStop(.48,rgb(A.mix(base,accent,.70)));
    core.addColorStop(.73,rgb(A.mix(base,accent,.20)));
    core.addColorStop(.93,rgb(base,.64));
    core.addColorStop(1,rgb(base,.39));
    ctx.beginPath();ctx.arc(cx,0,rad,0,tau);ctx.fillStyle=core;ctx.fill();
    // Refracted internal filaments: clipped to the sphere and never to the halo.
    ctx.save();ctx.beginPath();ctx.arc(cx,0,rad,0,tau);ctx.clip();
    for(let k=0;k<3;k++){
      const a=phase+k*tau/3;
      const x=cx+Math.cos(a)*rad*.55, y=Math.sin(a)*rad*.55;
      ctx.beginPath();ctx.moveTo(cx-rad*.95,y*.55);
      ctx.bezierCurveTo(x-rad*.38,y-rad*.48,x+rad*.30,y+rad*.43,cx+rad*.95,-y*.55);
      ctx.strokeStyle=rgb(accent,1,.38);ctx.lineWidth=.035;ctx.stroke();
      ctx.strokeStyle=rgb(base,.48,.50);ctx.lineWidth=.012;ctx.stroke();
    }
    // A dark rim and a bright crescent communicate curvature at 64 px.
    ctx.beginPath();ctx.arc(cx,0,rad*.95,.15,2.45);
    ctx.strokeStyle=rgb(base,.40,.68);ctx.lineWidth=.035;ctx.stroke();
    ctx.beginPath();ctx.arc(cx,0,rad*.88,3.62,4.95);
    ctx.strokeStyle=rgb(accent,1.22,.92);ctx.lineWidth=.028;ctx.stroke();
    ctx.restore();
    // Rotating arcs wrap around the core and remain periodic across the loop.
    for(let k=0;k<3;k++){
      const a=phase+k*tau/3;
      ctx.beginPath();ctx.ellipse(cx,0,rad*1.16,rad*.78,a,0,1.55);
      ctx.strokeStyle=rgb(accent,1,.66);ctx.lineWidth=.018;ctx.stroke();
    }
    A.glow(ctx,cx-.065,-.07,.115,[255,255,255],.64);
    // Orbital motes trace short curved paths, with depth-dependent intensity.
    for(let i=0;i<6;i++){
      const a=phase+i*tau/6, distance=.30+.035*Math.sin(2*a+i);
      const depth=.5+.5*Math.sin(a);
      const x=cx+Math.cos(a)*distance,y=Math.sin(a)*distance*.82;
      ctx.beginPath();
      ctx.ellipse(cx,0,distance,distance*.82,0,a-.34,a);
      ctx.strokeStyle=rgb(base,1.25,.16+.24*depth);
      ctx.lineWidth=.018;ctx.stroke();
      A.glow(ctx,x,y,.028+.012*depth,accent,.34+.42*depth);
    }
    // Energy sheds into the wake, fading at both ends of each lifetime.
    for(let i=0;i<5;i++){
      const age=(phase/tau+i/5)%1, fade=Math.sin(Math.PI*age)**2;
      const x=cx-.12-.91*age;
      const y=(i%2?1:-1)*(.07+.055*age)*Math.sin(Math.PI*age)
        +.035*Math.sin(phase+i)*Math.sin(Math.PI*age);
      const c=A.mix(accent,base,age);
      A.glow(ctx,x,y,.042-.015*age,c,.60*fade);
      A.line(ctx,[[x-.045*(1-age),y],[x+.015,y]],rgb(c,1.16,.65*fade),.018);
    }
  };
})();
