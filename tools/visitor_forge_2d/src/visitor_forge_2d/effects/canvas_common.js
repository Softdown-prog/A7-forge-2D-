// Shared drawing primitives for the optional offline Canvas2D renderer.
(() => {
  "use strict";
  const api = {};
  api.rgb = (c, scale=1, alpha=1) =>
    "rgba(" + c.map(v=>Math.round(Math.max(0,Math.min(255,v*scale)))).join(",") + "," + alpha + ")";
  api.mix = (a,b,t) => a.map((v,i)=>Math.round(v+(b[i]-v)*t));
  api.polygon = (ctx, points, fill, stroke=null, width=.015) => {
    ctx.beginPath();
    points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
    ctx.closePath();
    ctx.fillStyle=fill;ctx.fill();
    if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke();}
  };
  api.line = (ctx,points,stroke,width) => {
    ctx.beginPath();
    points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));
    ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.lineCap="round";ctx.lineJoin="round";ctx.stroke();
  };
  api.glow = (ctx,x,y,r,color,alpha) => {
    const g=ctx.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,api.rgb(color,1,alpha));
    g.addColorStop(1,api.rgb(color,1,0));
    ctx.fillStyle=g;ctx.fillRect(x-r,y-r,2*r,2*r);
  };
  // Average the sixteen supersampled pixels in linear light, weighted by alpha.
  // Transparent samples contribute no color, avoiding dark or colored fringes.
  const linear=Array.from({length:256},(_,v)=>{
    const c=v/255;
    return c<=.04045?c/12.92:((c+.055)/1.055)**2.4;
  });
  const srgb=v=>Math.round(255*(v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055));
  api.reduce4x = (source, size) => {
    const stride=size*4, target=new Uint8ClampedArray(size*size*4);
    if(source.length!==stride*stride*4)throw Error("invalid supersample size");
    const rowBytes=stride*4;
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      let a=0,r=0,g=0,b=0;
      const start=y*4*rowBytes+x*16;
      for(let dy=0;dy<4;dy++){
        const row=start+dy*rowBytes;
        for(let i=row;i<row+16;i+=4){
          const weight=source[i+3];
          // Transparent samples have zero contribution in the reference reducer.
          if(weight===0)continue;
          a+=weight;
          r+=linear[source[i]]*weight;
          g+=linear[source[i+1]]*weight;
          b+=linear[source[i+2]]*weight;
        }
      }
      const j=(y*size+x)*4, alpha=Math.round(a/16);
      if(alpha){
        target[j]=srgb(r/a);target[j+1]=srgb(g/a);target[j+2]=srgb(b/a);
        target[j+3]=alpha;
      }
    }
    return target;
  };
  // Normalized coordinates [-1,1], 4x linear supersampling, no randomness or clock.
  api.frame = (recipe,direction,index) => {
    const size=recipe.size, high=document.createElement("canvas");
    high.width=high.height=size*4;
    const ctx=high.getContext("2d");
    ctx.translate(high.width/2,high.height/2);
    ctx.scale(high.width/2,high.height/2);
    const count=recipe.frameCount;
    if(["arrow","shot","orb"].includes(recipe.kind)){
      const dirs=["east","southeast","south","southwest","west","northwest","north","northeast"];
      if(!dirs.includes(direction))throw Error("bad direction");
      ctx.rotate(dirs.indexOf(direction)*Math.PI/4);
      api[recipe.kind](ctx,recipe,2*Math.PI*index/count);
    }else if(recipe.kind==="frost"&&direction==="center"){
      if(index!==0&&index!==count-1)api.frost(ctx,recipe,index/(count-1));
    }else throw Error("unsupported Canvas2D pilot");
    const output=document.createElement("canvas");
    output.width=output.height=size;
    const out=output.getContext("2d");
    if(recipe.kind==="shot"||recipe.kind==="orb"){
      const source=ctx.getImageData(0,0,high.width,high.height).data;
      out.putImageData(new ImageData(api.reduce4x(source,size),size,size),0,0);
    }else{
      out.imageSmoothingEnabled=true;out.imageSmoothingQuality="high";
      out.drawImage(high,0,0,size,size);
    }
    return output.toDataURL("image/png");
  };
  window.A7CanvasDetail=api;
})();
