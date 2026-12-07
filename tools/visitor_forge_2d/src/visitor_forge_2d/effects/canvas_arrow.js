// Detailed game arrow: layered wood, feather vanes, bindings and faceted steel.
(() => {
  "use strict";
  const A=window.A7CanvasDetail;
  A.arrow=(ctx,r,phase)=>{
    const wood=r.baseColor, metal=r.accentColor, rgb=A.rgb;
    const outline=rgb(wood,.29), steelOutline=rgb(metal,.31);
    const feather=A.mix(wood,metal,.75);
    const p=(points,fill,stroke=outline,w=.018)=>A.polygon(ctx,points,fill,stroke,w);
    // Shaft silhouette, cylindrical gradient and grain.
    const shaft=ctx.createLinearGradient(0,-.052,0,.052);
    shaft.addColorStop(0,rgb(wood,1.42));shaft.addColorStop(.30,rgb(wood,1.15));
    shaft.addColorStop(.65,rgb(wood,.8));shaft.addColorStop(1,rgb(wood,.42));
    p([[-.84,-.052],[.43,-.052],[.43,.052],[-.84,.052]],shaft);
    for(let i=0;i<7;i++){
      const x=-.46+i*.103;
      A.line(ctx,[[x,-.021],[x+.055,-.012],[x+.083,-.019]],rgb(wood,.48,.7),.011);
    }
    // Separate feather faces, with readable split vanes and angled barbs.
    for(const side of [-1,1]){
      const y=v=>v*side;
      p([[-.80,0],[-.83,y(.18)],[-.71,y(.23)],[-.44,y(.085)],[-.36,0]],
        rgb(feather,side<0?1.1:.68));
      p([[-.80,0],[-.71,y(.23)],[-.63,y(.10)],[-.36,0]],
        rgb(feather,side<0?.83:.55),null);
      for(let i=0;i<4;i++){
        const x=-.76+i*.075;
        const height=.17-i*.032;
        A.line(ctx,[[x,0],[x-.035,y(height)]],rgb(feather,.42,.9),.018);
        A.line(ctx,[[x+.015,y(.012)],[x-.012,y(height*.75)]],rgb(feather,1.35,.85),.012);
      }
      A.line(ctx,[[-.81,0],[-.37,0]],rgb(wood,.6),.021);
    }
    // Lashings at shaft ends; shape remains fixed throughout the loop.
    for(const x of [-.39,-.35,.29,.33,.37]){
      p([[x,-.064],[x+.024,-.064],[x+.024,.064],[x,.064]],rgb(wood,.48),null);
      A.line(ctx,[[x,-.05],[x+.017,-.05]],rgb(wood,1.6),.013);
    }
    // Steel socket and broadhead, with different illuminated planes.
    p([[.30,-.065],[.49,-.065],[.49,.065],[.30,.065]],rgb(metal,.60),steelOutline);
    p([[.38,-.18],[.88,0],[.38,.18],[.47,0]],rgb(metal,.8),steelOutline);
    p([[.38,-.18],[.88,0],[.47,0]],rgb(metal,1.18),null);
    p([[.47,0],[.88,0],[.38,.18]],rgb(metal,.58),null);
    A.line(ctx,[[.38,-.18],[.88,0]],rgb(metal,1.3),.018);
    A.line(ctx,[[.47,0],[.85,0]],rgb(metal,.94),.016);
    // Moving reflection only; no displacement of the arrow or its anchor.
    const x=.50+.21*(.5+.5*Math.sin(phase));
    const a=.28+.62*(.5+.5*Math.cos(phase));
    A.line(ctx,[[x,-(.88-x)*.34],[x+.07,-(.81-x)*.12]],rgb([255,255,255],1,a),.028);
  };
})();
