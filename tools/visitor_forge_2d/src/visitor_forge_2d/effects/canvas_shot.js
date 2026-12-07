// Stylized golden projectile sprite. Art only, with a luminous wake.
(() => {
  "use strict";
  const A=window.A7CanvasDetail;
  A.shot=(ctx,r,phase)=>{
    const base=r.baseColor, accent=r.accentColor, rgb=A.rgb;
    const pulse=.5+.5*Math.cos(phase);
    // Tapered layered wake; the central sprite anchor stays fixed.
    const wake=ctx.createLinearGradient(-.86,0,.28,0);
    wake.addColorStop(0,rgb(accent,1,0));
    wake.addColorStop(.62,rgb(accent,.85,.48));
    wake.addColorStop(1,rgb(accent,1,.85));
    ctx.beginPath();ctx.moveTo(-.86,0);
    ctx.quadraticCurveTo(-.18,-.05,.26,-.14);
    ctx.lineTo(.26,.14);ctx.quadraticCurveTo(-.18,.05,-.86,0);
    ctx.fillStyle=wake;ctx.fill();
    A.glow(ctx,.26,0,.28,accent,.28+.12*pulse);
    // Rounded game-art capsule with shading and a narrow specular edge.
    const metal=ctx.createLinearGradient(0,-.15,0,.15);
    // Deep shadow, warm midtone and a compact bright reflection band.
    metal.addColorStop(0,rgb(base,.45));
    metal.addColorStop(.19,rgb(base,.95));
    metal.addColorStop(.32,rgb(A.mix(base,accent,.42),1.28));
    metal.addColorStop(.43,rgb(base,1.06));
    metal.addColorStop(.66,rgb(base,.76));
    metal.addColorStop(.83,rgb(base,.48));
    metal.addColorStop(1,rgb(base,.29));
    ctx.beginPath();ctx.moveTo(.02,-.105);
    ctx.quadraticCurveTo(.37,-.18,.66,-.083);
    ctx.quadraticCurveTo(.77,-.04,.77,0);
    ctx.quadraticCurveTo(.77,.04,.66,.083);
    ctx.quadraticCurveTo(.37,.18,.02,.105);
    ctx.quadraticCurveTo(-.08,0,.02,-.105);
    ctx.closePath();ctx.fillStyle=metal;ctx.fill();
    ctx.strokeStyle=rgb(base,.25);ctx.lineWidth=.024;ctx.stroke();
    // A clipped surface sheen gives depth without widening the silhouette.
    ctx.save();ctx.clip();
    const sheen=ctx.createLinearGradient(.02,0,.76,0);
    sheen.addColorStop(0,rgb(base,.28,.42));
    sheen.addColorStop(.35,rgb(base,1,0));
    sheen.addColorStop(.77,rgb(accent,1.16,.19));
    sheen.addColorStop(1,rgb(base,.33,.60));
    ctx.fillStyle=sheen;ctx.fillRect(-.08,-.18,.86,.36);
    ctx.restore();
    A.line(ctx,[[.12,-.079],[.36,-.098],[.60,-.057]],rgb(accent,1.25,.95),.032);
    A.line(ctx,[[.16,.072],[.51,.079],[.65,.042]],rgb(base,.46,.86),.018);
    const x=.18+.27*pulse;
    A.line(ctx,[[x,-.09],[x+.10,-.073]],rgb([255,255,235],1,.4+.5*pulse),.032);
    // Fine hot center in the wake; wider colored layer remains visible.
    A.line(ctx,[[-.68,0],[-.33,-.008],[-.09,0]],rgb(accent,1.18,.38+.22*pulse),.024);
    // Small deterministic glowing motes behind the capsule.
    for(let i=0;i<5;i++){
      const a=phase+i*1.71, x=-.23-i*.125+.036*Math.sin(a);
      const y=(i%2?1:-1)*(.045+.018*i+.025*Math.cos(a));
      A.glow(ctx,x,y,.036+.009*(i%2),accent,.40+.30*Math.sin(a)**2);
    }
  };
})();
