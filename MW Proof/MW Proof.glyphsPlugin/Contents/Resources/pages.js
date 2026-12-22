const formats={A4:[210,297],A5:[148,210],'B5 (JIS)':[182,257],'B6 (JIS)':[128,182],
  '신국판':[152,225],'국판':[148,210],'사륙판':[128,188]};
const defaultPage={
  format:'A4',orientation:'portrait',pw:210,ph:297,facing:false,guidesOn:false,
  method:'margin',flow:'horizontal-tb',top:20,bottom:20,inside:20,outside:20,
  columns:1,gutter:5,chars:32,lines:24,pt:10,pitch:16,track:0,
  stock:'trim',rotation:'portrait',sw:210,sh:297,marks:false
};
let page={...defaultPage};
const limits={
  pw:[5,2000],ph:[5,2000],sw:[5,2000],sh:[5,2000],
  top:[0,2000],bottom:[0,2000],inside:[0,2000],outside:[0,2000],
  columns:[1,32],gutter:[0,2000],chars:[1,5000],lines:[1,5000],
  pt:[1,500],pitch:[1,700],track:[-500,2000]
};
const fixed=n=>Number(n.toFixed(2));
const spreadWidth=p=>p.pw*(p.facing?2:1);

function bodyArea(p){
  const v=p.flow==='vertical-rl', space=(p.columns-1)*p.gutter;
  let w=p.pw-p.inside-p.outside, h=p.ph-p.top-p.bottom;
  if(p.method==='grid'){
    const run=(p.chars+(p.chars-1)*p.track/1000)*p.pt/mm;
    const depth=(p.pt+(p.lines-1)*p.pitch)/mm;
    w=v?depth:run*p.columns+space;
    h=v?run*p.columns+space:depth;
  }
  return {w,h,cw:v?w:(w-space)/p.columns,ch:v?(h-space)/p.columns:h};
}
function columnRect(p,side,index){
  const {w,h,cw,ch}=bodyArea(p);
  const x=p.method==='grid'?(p.pw-w)/2:p.facing && !side?p.outside:p.inside;
  const y=p.method==='grid'?(p.ph-h)/2:p.top;
  return {x:x+(p.flow==='horizontal-tb'?index*(cw+p.gutter):0),
          y:y+(p.flow==='vertical-rl'?index*(ch+p.gutter):0),w:cw,h:ch};
}
function checkPage(p){
  for(const [key,value] of Object.entries(defaultPage)){
    if(typeof p[key]!==typeof value) return tr('판형 설정을 확인하세요.');
    if(typeof value==='number'){
      const [min,max]=limits[key];
      if(!Number.isFinite(p[key]) || p[key]<min || p[key]>max ||
         ($(key).step==='1' && !Number.isInteger(p[key]))) return tr('입력 범위를 확인하세요.');
    }else if(typeof value==='string' && ![...$(key).options].some(o=>o.value===p[key]))
      return tr('설정 항목을 확인하세요.');
  }
  for(const [name,dir,w,h] of [[p.format,p.orientation,p.pw,p.ph],[p.stock,p.rotation,p.sw,p.sh]]){
    if(name==='custom') continue;
    const [a,b]=name==='trim'?[p.pw,p.ph]:formats[name];
    if(name!=='trim' && dir==='landscape' ? w!==b || h!==a : w!==a || h!==b)
      return tr('용지 규격과 치수를 확인하세요.');
  }
  const {w,h,cw,ch}=bodyArea(p);
  if(cw<5 || ch<5) return tr('각 단의 폭과 높이는 5 mm 이상이어야 합니다.');
  if(w>p.pw+.00001 || h>p.ph+.00001) return tr('판면이 판형보다 큽니다.');
  if(p.sw<p.pw || p.sh<p.ph) return tr('출력 용지가 판형보다 작습니다.');
  if(p.marks && (p.sw-p.pw<14 || p.sh-p.ph<14)) return tr('재단선은 사방 7 mm의 여백이 필요합니다.');
}
function guideArt(svg,p,preview){
  const width=spreadWidth(p), inset=preview?Math.max(width,p.ph)*.05:0;
  svg.setAttribute('viewBox',[-inset,-inset,width+2*inset,p.ph+2*inset].join(' '));
  let art=preview?'<rect width="'+width+'" height="'+p.ph+'" fill="white"/>':'';
  if(p.facing) art+='<path d="M'+p.pw+' 0V'+p.ph+'" stroke="#a4a6b0" vector-effect="non-scaling-stroke"/>';
  if(preview || p.guidesOn){
    for(let side=0;side<=(p.facing?1:0);side++){
      for(let i=0;i<p.columns;i++){
        const {x,y,w,h}=columnRect(p,side,i);
        if(w<=0 || h<=0) continue;
        art+='<rect x="'+(side*p.pw+x)+'" y="'+y+'" width="'+w+'" height="'+h+
          '" fill="'+(preview?'#e5edff':'none')+'" stroke="'+(preview?'#668adc':'#be6ca8aa')+'" vector-effect="non-scaling-stroke"/>';
      }
    }
  }
  svg.innerHTML=art;
}
function pageControls(){
  $('pageSide').hidden=!page.facing;
  $('slot').hidden=page.columns===1;
  $('slot').replaceChildren();
  for(let i=0;i<page.columns;i++) $('slot').add(new Option(tr('{0}단',i+1),i));
  $('pageInfo').textContent=tr(page.format==='custom'?'사용자 지정':page.format)+' · '+page.pw+' × '+page.ph+
    ' mm'+(page.facing?' '+tr('맞쪽'):'')+'   /   '+tr('출력')+' '+page.sw+' × '+page.sh+' mm';
  guideArt($('guides'),page,false);
  fit();
}
function snapFrame(f,index){
  Object.assign(f,columnRect(page,f.side||0,index),{slot:index,direction:page.flow});
  if(page.method==='grid') Object.assign(f,{size:page.pt,leading:page.pitch,tracking:page.track});
}
function applyPage(p,replace){
  const old=page;
  page=p;
  if(replace){
    frames=[];
    for(let side=0;side<=(p.facing?1:0);side++){
      for(let i=0;i<p.columns;i++){
        const f={...base,text:'',side};
        snapFrame(f,i);
        frames.push(f);
      }
    }
    choose([0]);
  }else{
    for(const f of frames){
      if(!p.facing) f.side=0;
      if(f.slot!==undefined){
        const slot=Math.min(f.slot,p.columns-1);
        Object.assign(f,columnRect(p,f.side||0,slot),{slot});
        if(p.flow!==old.flow) f.direction=p.flow;
        if(p.method==='grid' && ['method','pt','pitch','track'].some(k=>old[k]!==p[k]))
          Object.assign(f,{size:p.pt,leading:p.pitch,tracking:p.track});
      }else{
        // Preserve relative placement when trimming to a smaller page.
        const sx=Math.min(1,p.pw/old.pw), sy=Math.min(1,p.ph/old.ph);
        f.w=Math.max(5,f.w*sx); f.h=Math.max(5,f.h*sy);
        f.x=Math.min(f.x*sx,p.pw-f.w); f.y=Math.min(f.y*sy,p.ph-f.h);
      }
    }
  }
  pageControls();draw();
}
function readPage(){
  return Object.fromEntries(Object.entries(defaultPage).map(([id,v])=>[id,
    typeof v==='number'?$(id).valueAsNumber:typeof v==='boolean'?$(id).checked:$(id).value]));
}
function previewPage(){
  const setPaper=(id,orientation,x,y)=>{
    const name=$(id).value, custom=name==='custom';
    $(x).disabled=$(y).disabled=!custom;
    $(orientation).disabled=name==='trim';
    if(name==='trim'){
      $(x).value=$('pw').value;$(y).value=$('ph').value;
      $(orientation).value=$('orientation').value;
    }else if(!custom){
      const [a,b]=formats[name], landscape=$(orientation).value==='landscape';
      $(x).value=landscape?b:a;$(y).value=landscape?a:b;
    }
  };
  setPaper('format','orientation','pw','ph');
  setPaper('stock','rotation','sw','sh');
  const p=readPage(), grid=p.method==='grid', {w,h,cw,ch}=bodyArea(p);
  $('margins').hidden=grid;$('lineGrid').hidden=!grid;
  $('gutter').disabled=p.columns===1;
  $('sheets').textContent=tr(p.facing?'중앙 배치 · 2장':'중앙 배치 · 1장');
  const error=checkPage(p);
  $('apply').disabled=!!error;
  $('error').textContent=error || tr($('placement').value==='replace'?'기존 프레임을 모두 교체합니다.':
    page.facing && !p.facing?'양쪽 프레임이 한 쪽에 모입니다.':
    p.pw<page.pw || p.ph<page.ph?'자유 프레임도 판형에 맞춰 줄입니다.':'');
  if(![w,h,cw,ch,p.pw,p.ph].every(Number.isFinite) || !Number.isInteger(p.columns) || p.columns>32) return;
  guideArt($('diagram'),p,true);
  $('measure').textContent=tr('판면')+' '+fixed(w)+' × '+fixed(h)+' mm  ·  '+(english?p.columns+(p.columns===1?' column':' columns'):p.columns+'단')+
    (p.columns>1?'  /  '+tr('단당')+' '+fixed(cw)+' × '+fixed(ch)+' mm':grid?'  ·  '+tr('중앙 배치'):'');
}
function setupPages(){
  $('stock').add(new Option(tr('판형과 동일'),'trim'));
  for(const id of ['format','stock']){
    for(const key of Object.keys(formats)) $(id).add(new Option(tr(key),key));
    $(id).add(new Option(tr('사용자 지정'),'custom'));
  }
  for(const [id,[min,max]] of Object.entries(limits)){
    $(id).min=min;$(id).max=max;
    $(id).step=['columns','chars','lines','track'].includes(id)?'1':'any';
  }
  $('setup').onclick=()=>{
    for(const [key,v] of Object.entries(defaultPage)) $(key)[typeof v==='boolean'?'checked':'value']=page[key];
    $('placement').value='keep';
    previewPage();$('layout').showModal();
  };
  $('setupForm').oninput=e=>{
    for(const [id,dir,x,y] of [['format','orientation','pw','ph'],['stock','rotation','sw','sh']]){
      if($(id).value!=='custom') continue;
      if(e.target.id===dir) [$(x).value,$(y).value]=[$(y).value,$(x).value];
      if([x,y].includes(e.target.id)) $(dir).value=$(x).valueAsNumber>$(y).valueAsNumber?'landscape':'portrait';
    }
    previewPage();
  };
  $('cancel').onclick=()=>$('layout').close();
  $('setupForm').onsubmit=e=>{
    e.preventDefault();
    const p=readPage();
    if(checkPage(p)) return;
    $('layout').close();
    remember();applyPage(p,$('placement').value==='replace');
  };
  $('snap').onclick=()=>{remember();snapFrame(frames[selected],Number($('slot').value));draw()};
  $('pageSide').onchange=()=>{
    const f=frames[selected];
    remember();f.side=Number($('pageSide').value);
    if(f.slot!==undefined) Object.assign(f,columnRect(page,f.side,f.slot));
    draw();
  };
  pageControls();
}
