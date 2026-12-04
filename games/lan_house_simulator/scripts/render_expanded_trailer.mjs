/** Montagem do trailer 9:16 a partir de WebM REAL capturado no Chromium. */
import { spawnSync } from 'node:child_process';
import { resolve } from 'node:path';
import { stat, writeFile } from 'node:fs/promises';
const dir=resolve(process.argv[2]??'out/lhs-trailer-expanded');
function run(exe,args) {
 const result=spawnSync(exe,args,{encoding:'utf8',maxBuffer:8*1024*1024});
 if(result.status!==0)throw Error(exe+' falhou: '+(result.stderr??'').slice(-2500));
 return result.stdout;
}
const font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';
function title(t,y,size=36) {
 return `drawtext=fontfile=${font}:text='${t}':fontsize=${size}:fontcolor=0xFFF0CE:borderw=3:bordercolor=0x101522:x=(w-text_w)/2:y=${y}`;
}
const frame=[
 'drawbox=x=12:y=12:w=696:h=1256:color=0xD4A459@0.95:t=5',
 'drawbox=x=20:y=20:w=680:h=1240:color=0x6A4A32@0.8:t=2',
 'drawbox=x=34:y=38:w=652:h=5:color=0xD4A459:t=fill',
 'drawbox=x=34:y=1237:w=652:h=5:color=0xD4A459:t=fill',
].join(',');
const enc=['-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-r','30'];
const outputs=[];
const intro=resolve(dir,'intro.mp4');
run('ffmpeg',['-hide_banner','-loglevel','error','-y',
 '-f','lavfi','-i','color=c=0x172333:s=720x1280:r=30:d=1',
 '-vf',[frame,title('LAN HOUSE',230,64),title('SIMULATOR',305,59),
  title('DE 1998 A SUA LAN HOUSE DOS SONHOS',855,21),
  'fade=t=in:st=0:d=0.15','fade=t=out:st=0.85:d=0.15'].join(','),
 '-t','1',...enc,intro]);
outputs.push(intro);
function footage(id,file,seconds,header,footer){
 const dst=resolve(dir,id+'.mp4');
 const filter=[
  '[0:v]fps=30,split=2[background][source]',
  '[background]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,boxblur=24:4[blur]',
  '[source]scale=670:-2:flags=lanczos,setsar=1[front]',
  '[blur][front]overlay=(W-w)/2:(H-h)/2:shortest=1',
  frame,
  'drawbox=x=45:y=120:w=630:h=110:color=0x121E2B@0.85:t=fill',
  title(header,145,29),
  'drawbox=x=45:y=1010:w=630:h=135:color=0x121E2B@0.88:t=fill',
  title(footer,1053,22),
  'fade=t=in:st=0:d=0.22',
  `fade=t=out:st=${(seconds-0.27).toFixed(2)}:d=0.27`
 ].map((part,i)=>i<3?part+';':part).join('').replace(';[blur][front]', '[blur][front]').replace('shortest=1'+frame,'shortest=1,'+frame).replaceAll('t=5drawbox','t=5,drawbox').replaceAll('t=2drawbox','t=2,drawbox').replace('t=filldrawbox','t=fill,drawbox').replace('t=filldrawtext','t=fill,drawtext').replace('t=fillfade','t=fill,fade');
 run('ffmpeg',['-hide_banner','-loglevel','error','-y',
  '-i',resolve(dir,file),'-t',String(seconds),'-filter_complex',filter,
  ...enc,dst]);
 outputs.push(dst);
}
footage('expanded','expanded-gameplay-real.webm',9,
 'SUA LAN HOUSE EVOLUIU','PC WINDOWS + LINUX / 7 ESTACOES');
footage('store','cookies-store-real.webm',3,
 'LOJA COOKIES','COSMETICOS OPCIONAIS / APOIE O JOGO');
const outro=resolve(dir,'outro.mp4');
run('ffmpeg',['-hide_banner','-loglevel','error','-y',
 '-f','lavfi','-i','color=c=0x172333:s=720x1280:r=30:d=2',
 '-vf',[frame,title('LAN HOUSE',350,62),title('SIMULATOR',429,57),
  title('JOGUE GRATIS NO NAVEGADOR',622,22),
  title('lhs.analysepro.com',715,32),
  'fade=t=in:st=0:d=0.18','fade=t=out:st=1.66:d=0.32'].join(','),
 '-t','2',...enc,outro]);
outputs.push(outro);
const concat=resolve(dir,'concat.txt');
await writeFile(concat,outputs.map(f=>"file '"+f.replaceAll("'","'\\''")+"'").join('\n')+'\n');
const video=resolve(dir,'LHS_Trailer_Expandido_15s.mp4');
run('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','concat','-safe','0',
 '-i',concat,'-c','copy','-movflags','+faststart',video]);
const info=JSON.parse(run('ffprobe',['-v','error','-show_entries',
 'format=duration:stream=width,height,codec_name','-of','json',video]));
const duration=Number(info.format.duration);
if(duration<14.5||duration>15.5||!info.streams.some(s=>s.width===720&&s.height===1280&&s.codec_name==='h264'))
 throw Error('Verificação MP4 falhou: '+JSON.stringify(info));
const report={duration,video,bytes:(await stat(video)).size,format:'9:16',music:false,
 source:['expanded-gameplay-real.webm','cookies-store-real.webm']};
await writeFile(resolve(dir,'render-report.json'),JSON.stringify(report,null,2));
console.log('RENDER_OK '+JSON.stringify(report));
