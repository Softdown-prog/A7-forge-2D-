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
    metal.addColorStop(0,rgb(base,.63));metal.addColorStop(.24,rgb(base,1.38));
    metal.addColorStop(.48,rgb(base,1.06));metal.addColorStop(1,rgb(base,.42));
    ctx.beginPath();ctx.moveTo(.02,-.105);
    ctx.quadraticCurveTo(.37,-.18,.66,-.083);
    ctx.quadraticCurveTo(.77,-.04,.77,0);
    ctx.quadraticCurveTo(.77,.04,.66,.083);
    ctx.quadraticCurveTo(.37,.18,.02,.105);
    ctx.quadraticCurveTo(-.08,0,.02,-.105);
    ctx.closePath();ctx.fillStyle=metal;ctx.fill();
    ctx.strokeStyle=rgb(base,.32);ctx.lineWidth=.018;ctx.stroke();
    A.line(ctx,[[.12,-.079],[.36,-.098],[.60,-.057]],rgb(accent,1.25,.85),.027);
    A.line(ctx,[[.16,.072],[.51,.079],[.65,.042]],rgb(base,.46,.86),.018);
    const x=.18+.27*pulse;
    A.line(ctx,[[x,-.09],[x+.10,-.073]],rgb([255,255,235],1,.4+.5*pulse),.027);
    // Small deterministic glowing motes behind the capsule.
    for(let i=0;i<5;i++){
      const a=phase+i*1.71, x=-.23-i*.125+.036*Math.sin(a);
      const y=(i%2?1:-1)*(.045+.018*i+.025*Math.cos(a));
      A.glow(ctx,x,y,.036+.009*(i%2),accent,.40+.30*Math.sin(a)**2);
    }
  };
})();
