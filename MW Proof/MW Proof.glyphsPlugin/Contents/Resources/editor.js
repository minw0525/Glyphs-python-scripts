// Screen coordinates stay independent of page points and the PDF transform.
function fit(){
  const w=spreadWidth(page)*mm, h=page.ph*mm;
  const x=main.clientWidth/2, y=main.clientHeight/2;
  const fitScale=Math.min((2*x-48)/w,(2*y-48)/h);
  scale=Number($('zoom').value) || fitScale;
  $('zoom').options[0].textContent=tr('맞춤')+' '+Math.round(fitScale*100)+'%';
  $('desk').style.padding=y+'px '+x+'px';
  Object.assign(paper.style,{width:w+'px',height:h+'px',transform:'scale('+scale+')'});
  paper.style.setProperty('--px',1/scale+'px');
  Object.assign($('sheet').style,{width:w*scale+'px',height:h*scale+'px'});
  main.scrollTo(w*scale/2,h*scale/2);
  updateBounds();
  if(document.activeElement===$('composeInput')) syncCaret();
}
function zoomAt(value,event){
  if(!value){$('zoom').value='0';fit();return}
  const view=main.getBoundingClientRect(), before=paper.getBoundingClientRect();
  const x=event?.clientX??view.x+view.width/2, y=event?.clientY??view.y+view.height/2;
  const u=(x-before.left)/scale, v=(y-before.top)/scale;
  value=clamp(value,.05,16);
  const custom=$('customZoom');
  custom.value=value;
  custom.textContent=Math.round(value*100)+'%';
  $('zoom').selectedIndex=[...$('zoom').options].findIndex(o=>Number(o.value)===value);
  fit();
  const after=paper.getBoundingClientRect();
  main.scrollBy(after.left+u*scale-x,after.top+v*scale-y);
}
function setupZoom(){
  $('zoom').onchange=()=>{zoomAt(Number($('zoom').value));main.focus()};
  $('minus').onclick=()=>zoomAt(scale/1.25);
  $('plus').onclick=()=>zoomAt(scale*1.25);
  $('fit').onclick=()=>zoomAt(0);
  main.addEventListener('wheel',e=>{
    if(!e.ctrlKey && !e.metaKey && !e.altKey) return;
    e.preventDefault();
    zoomAt(scale*Math.exp(-e.deltaY*(e.deltaMode ? .04 : .005)),e);
  },{passive:false});
  let initial;
  main.addEventListener('gesturestart',e=>{e.preventDefault();initial=scale});
  main.addEventListener('gesturechange',e=>{e.preventDefault();zoomAt(initial*e.scale,e)});
  window.onresize=fit;
}

let picked=null;
function clearPick(){
  picked=null;
  paper.querySelectorAll('.mark,.caret').forEach(m=>m.remove());
}
// Editing uses the exact cluster boxes that were sent to the renderer.
function textLines(copy){
  const {rows,size}=copy.layout, source=copy.sourceOffsets;
  const lines=new Map();
  for(const [line,row] of rows){
    if(!source && !row.some(u=>u.stops)){lines.set(line,row);continue}
    const boxes=[];
    for(const u of row){
      let {a,start}=u;
      function add(b,end){
        boxes.push({mode:u.mode,text:copy.layout.text.slice(a,b),start,end,
          a:source?source[a]:a,b:source?(a===b?source[a]:source[b-1]+1):b});
        a=b;start=end;
      }
      if(u.stops) for(const stop of u.stops) add(u.a+stop.index,u.start+stop.em*size);
      add(u.b,u.end);
    }
    lines.set(line,boxes);
  }
  return lines;
}
// A native text control owns composition and the clipboard. It stays outside the
// shaped DOM so rebuilding a line never replaces the IME's marked text.
let inputLines, preferredLine;
function startInput(anchor,end=anchor,lines){
  const input=$('composeInput');
  input.value=frames[selected].text;
  inputLines=lines;
  input.focus({preventScroll:true});
  setTextRange(anchor,end);
}
function setTextRange(anchor,end){
  $('composeInput').setSelectionRange(Math.min(anchor,end),Math.max(anchor,end),end<anchor?'backward':'forward');
  syncCaret();
}
function caretAt(lines,index){
  let result;
  for(const [line,row] of lines){
    for(const c of row){
      if(c.a>index) return result??{line,pos:c.start};
      if(index===c.a){
        if(result && preferredLine===result.line && line!==result.line) return result;
        return {line,pos:c.start};
      }
      result={line,pos:c.end};
    }
  }
  return result;
}
function offsetAt(row,pos){
  for(const c of row){
    if(pos<(c.start+c.end)/2) return c.a;
    if(pos<c.end) return c.b;
  }
  return row.at(-1).b;
}
function syncCaret(){
  const input=$('composeInput');
  if(document.activeElement!==input || !frames[selected]){selectionButtons();return}
  const f=frames[selected],copy=paper.children[selected].firstChild;
  const v=f.direction==='vertical-rl';
  const a=input.selectionStart,b=input.selectionEnd;
  const lines=inputLines??=textLines(copy);
  clearPick();
  if(a!==b){
    picked=[a,b];
    for(const [line,row] of lines){
      const part=row.filter(c=>c.a<b && c.b>a);
      if(!part.length) continue;
      const mark=document.createElement('div'),start=part[0].start;
      mark.className='mark';
      const length=part.at(-1).end-start;
      Object.assign(mark.style,{[v?'right':'top']:line*f.leading+'px',[v?'top':'left']:start+'px',
        width:(v?f.leading:length)+'px',height:(v?length:f.leading)+'px'});
      copy.append(mark);
    }
  }else{
    const at=caretAt(lines,a);
    if(at){
      const caret=document.createElement('div');
      caret.className='caret';
      const length=Math.min(f.size,f.leading);
      const cross=at.line*f.leading+(f.leading-length)/2;
      const pos=clamp(at.pos,0,(v?f.h:f.w)*mm-1/scale);
      Object.assign(caret.style,{[v?'right':'top']:cross+'px',[v?'top':'left']:pos+'px',
        width:v?length+'px':'var(--px)',height:v?'var(--px)':length+'px'});
      copy.append(caret);
      const r=caret.getBoundingClientRect(),origin=$('sheet').getBoundingClientRect();
      input.style.left=(r.left-origin.left)+'px';
      input.style.top=(r.bottom-origin.top)+'px';
    }
  }
  selectionButtons();
}
function selectText(e,el,f,anchor=null){
  const copy=el.firstChild,v=f.direction==='vertical-rl',lines=textLines(copy);
  function hit(ev){
    const box=copy.getBoundingClientRect();
    const cross=(v?box.right-ev.clientX:ev.clientY-box.top)/scale/f.leading-.5;
    const pos=(v?ev.clientY-box.top:ev.clientX-box.left)/scale;
    if(!lines.size) return f.text.length;
    preferredLine=[...lines.keys()].reduce((a,b)=>Math.abs(a-cross)<Math.abs(b-cross)?a:b);
    return offsetAt(lines.get(preferredLine),pos);
  }
  const end=hit(e);
  anchor??=end;
  startInput(anchor,end,lines);
  return ev=>setTextRange(anchor,hit(ev));
}
function textKey(e){
  if(e.key==='Escape'){e.preventDefault();setTool('select');return}
  if(e.metaKey && ['0','1','+','=','-'].includes(e.key)){e.preventDefault();command(e.key);return}
  if(!e.key.startsWith('Arrow') || e.altKey || e.metaKey || e.ctrlKey) return;
  preferredLine=null;
  const input=e.target,back=input.selectionDirection==='backward';
  const start=back?input.selectionEnd:input.selectionStart, end=back?input.selectionStart:input.selectionEnd;
  const v=frames[selected].direction==='vertical-rl';
  const step=e.key==='ArrowLeft'||e.key==='ArrowUp'?-1:1;
  const inline=v?e.key==='ArrowUp'||e.key==='ArrowDown':e.key==='ArrowLeft'||e.key==='ArrowRight';
  if(!inputLines?.size) return;
  let next;
  if(inline){
    if(!e.shiftKey && start!==end) next=step<0?input.selectionStart:input.selectionEnd;
    else{
      // Include both ends of a paragraph and skip whole shaped clusters.
      const stops=[...inputLines.values()].flatMap(row=>row.flatMap(c=>[c.a,c.b]));
      next=step<0?stops.reverse().find(i=>i<end):stops.find(i=>i>end);
    }
  }else{
    const at=caretAt(inputLines,end);
    if(!at) return;
    preferredLine=at.line+(v?-step:step);
    const row=inputLines.get(preferredLine);
    next=row?offsetAt(row,at.pos):preferredLine<0?0:input.value.length;
  }
  if(next===undefined) return;
  e.preventDefault();setTextRange(e.shiftKey?start:next,next);
}

const past=[], future=[];
function snapshotFrames(){
  return JSON.stringify({page,frames,selected,multi});
}
function historyControls(){
  $('undo').disabled=!past.length;
  $('redo').disabled=!future.length;
}
let editingControl;
function remember(control){
  if(control && editingControl===control) return;
  editingControl=control;
  past.push(snapshotFrames());
  if(past.length>40) past.shift();
  future.length=0;
  historyControls();
}
function travel(from,to){
  editingControl=null;
  if(!from.length) return;
  main.focus();
  to.push(snapshotFrames());
  const prev=JSON.parse(from.pop());
  if(JSON.stringify(page)!==JSON.stringify(prev.page)){page=prev.page;pageControls()}
  frames=prev.frames;selected=prev.selected;multi=prev.multi;
  historyControls();draw();
}
function setTool(name){
  main.dataset.tool=name;
  for(const b of document.querySelectorAll('.tools button'))
    b.setAttribute('aria-pressed',String(b.id===name+'Tool'));
  clearPick();selectionButtons();main.focus();updateBounds();status();
}
function handles(el){
  for(const [dir,x,y,cursor] of [['nw',0,0,'nwse'],['n',50,0,'ns'],['ne',100,0,'nesw'],
      ['e',100,50,'ew'],['se',100,100,'nwse'],['s',50,100,'ns'],['sw',0,100,'nesw'],['w',0,50,'ew']]){
    const h=document.createElement('div');
    h.className='handle'; h.dataset.dir=dir;
    Object.assign(h.style,{left:x+'%',top:y+'%',cursor:cursor+'-resize'});
    el.append(h);
  }
}
let multi=[];
function choose(ids){
  selected=ids[0]??-1;
  multi=ids.length>1?ids:[];
}
function selectionIds(){
  return multi.length?multi:selected<0?[]:[selected];
}
function selectedFrames(){
  return selectionIds().map(i=>frames[i]);
}
function extent(items){
  const x=Math.min(...items.map(f=>f.x)),y=Math.min(...items.map(f=>f.y));
  return {x,y,w:Math.max(...items.map(f=>f.x+f.w))-x,h:Math.max(...items.map(f=>f.y+f.h))-y};
}
function updateBounds(){
  const box=$('bounds');
  box.hidden=true;
  if(!multi.length) return;
  const items=selectedFrames(), side=items[0].side||0;
  const spread=items.some(f=>(f.side||0)!==side);
  const b=extent(items.map(f=>({...f,x:f.x+(f.side||0)*page.pw})));
  $('dimensions').innerHTML=['x','y','w','h'].map((key,i)=>
    '<div><span>'+['X','Y',tr('폭'),tr('높이')][i]+'</span>'+fixed(b[key])+'</div>').join('');
  const counts=[0,0];
  for(const f of items) counts[f.side||0]++;
  $('gapX').disabled=$('gapY').disabled=Math.max(...counts)<($('reference').value==='selection'?3:2);
  if(spread || main.dataset.tool!=='select') return;
  const k=mm*scale;
  Object.assign(box.style,{left:b.x*k+'px',top:b.y*k+'px',width:b.w*k+'px',height:b.h*k+'px'});
  box.hidden=false;
}

// Each page has its own origin and type area, including mirrored margins.
function arrange(axis,ratio){
  const size=axis==='x'?'w':'h', limit=axis==='x'?page.pw:page.ph;
  const ref=$('reference').value, edits=[];
  for(let side=0;side<=(page.facing?1:0);side++){
    const items=selectedFrames().filter(f=>(f.side||0)===side);
    if(!items.length) continue;
    let b=extent(items);
    if(ref==='page') b={x:0,y:0,w:page.pw,h:page.ph};
    if(ref==='area'){
      const {x,y}=columnRect(page,side,0), {w,h}=bodyArea(page);
      b={x,y,w,h};
    }
    if(ratio===undefined){
      if(items.length<(ref==='selection'?3:2)) continue;
      items.sort((a,b)=>a[axis]-b[axis]);
      const gap=(b[size]-items.reduce((sum,f)=>sum+f[size],0))/(items.length-1);
      let pos=b[axis];
      for(const f of items){edits.push([f,pos]);pos+=f[size]+gap}
    }else for(const f of items) edits.push([f,b[axis]+ratio*(b[size]-f[size])]);
  }
  if(edits.some(([f,n])=>Math.abs(f[axis]-clamp(n,0,limit-f[size]))>.0001)){
    remember();
    for(const [f,n] of edits){
      const pos=clamp(n,0,limit-f[size]);
      if(Math.abs(f[axis]-pos)>.0001){f[axis]=pos;delete f.slot}
    }
    draw();
  }
  main.focus();
}
function delta(items,dx,dy){
  const b=extent(items);
  return [clamp(dx,-b.x,page.pw-b.x-b.w),clamp(dy,-b.y,page.ph-b.y-b.h)];
}
function insertCopy(source,offset=4){
  const copies=JSON.parse(JSON.stringify(source));
  for(const f of copies){
    delete f.slot;
    if(!page.facing) f.side=0;
    f.w=Math.min(f.w,page.pw);f.h=Math.min(f.h,page.ph);
    f.x=Math.min(f.x,page.pw-f.w);f.y=Math.min(f.y,page.ph-f.h);
  }
  const [dx,dy]=delta(copies,offset,offset);
  choose(copies.map(f=>{f.x+=dx;f.y+=dy;return frames.push(f)-1}));
  draw();setTool('select');
}
function transformFrame(e){
  const dir=e.target.dataset.dir;
  const originals=selectedFrames().map(({x,y,w,h})=>({x,y,w,h}));
  const {x,y,w,h}=extent(originals);
  const minW=5*w/Math.min(...originals.map(f=>f.w)), minH=5*h/Math.min(...originals.map(f=>f.h));
  let started=false;
  return ev=>{
    const dx=(ev.clientX-e.clientX)/scale/mm,dy=(ev.clientY-e.clientY)/scale/mm;
    if(!started){
      if(Math.hypot(dx,dy)*scale*mm<2) return;
      started=true;remember();
      if(!dir && e.altKey) insertCopy(selectedFrames(),0);
    }
    let left=x,top=y,right=x+w,bottom=y+h;
    if(dir){
      if(dir.includes('e')) right=clamp(tenth(right+dx),x+minW,page.pw);
      if(dir.includes('s')) bottom=clamp(tenth(bottom+dy),y+minH,page.ph);
      if(dir.includes('w')) left=clamp(tenth(x+dx),0,right-minW);
      if(dir.includes('n')) top=clamp(tenth(y+dy),0,bottom-minH);
    }
    const [mx,my]=delta(originals,tenth(dx),tenth(dy));
    const sx=(right-left)/w,sy=(bottom-top)/h;
    selectionIds().forEach((id,j)=>{
      const f=frames[id], o=originals[j], snapped=f.slot!==undefined;
      delete f.slot;
      if(dir){
        f.x=left+(o.x-x)*sx;f.y=top+(o.y-y)*sy;
        f.w=Math.max(5,o.w*sx);f.h=Math.max(5,o.h*sy);
      }else{f.x=o.x+mx;f.y=o.y+my}
      if(dir || snapped) paint(id);
      else positionFrame(paper.children[id],f);
    });
    if(multi.length) updateBounds();
    else for(const k of ['x','y','w','h']) $(k).value=fixed(frames[selected][k]);
  };
}
function rectangle(e,create){
  const previous=selectionIds(), before=e.shiftKey && !create?previous:[];
  const box=paper.getBoundingClientRect(), k=scale*mm;
  const side=page.facing && e.clientX>=box.left+page.pw*k?1:0;
  const origin=box.left+side*page.pw*k;
  const rects=[...paper.children].map(el=>el.getBoundingClientRect());
  const m=$('marquee');
  choose(before);inspect();
  let rect;
  function move(ev){
    let x=ev.clientX,y=ev.clientY;
    if(create){
      x=clamp(x,origin,origin+page.pw*k);
      y=clamp(y,box.top,box.bottom);
    }
    const left=Math.min(x,e.clientX),top=Math.min(y,e.clientY);
    const w=Math.abs(x-e.clientX),h=Math.abs(y-e.clientY);
    Object.assign(m.style,{left:left+'px',top:top+'px',width:w+'px',height:h+'px'});
    m.hidden=false;
    if(create){rect={x:(left-origin)/k,y:(top-box.top)/k,w:w/k,h:h/k,side};return}
    const ids=rects.flatMap((r,i)=>r.right>=left && r.left<=left+w && r.bottom>=top && r.top<=top+h?[i]:[]);
    const next=[...new Set([...before,...ids])];
    if(next.join()!==selectionIds().join()){choose(next);inspect()}
  }
  move.finish=()=>{
    if(!rect || rect.w<5 || rect.h<5) return;
    choose(previous);remember();
    choose([frames.push({...base,...rect,direction:page.flow,text:''})-1]);
    draw();startInput(0);
  };
  return move;
}
function pointerDown(e){
  if(e.button!==0 && e.button!==1) return;
  e.preventDefault();
  const el=e.target.closest('.frame'), idx=[...paper.children].indexOf(el);
  if(el && e.detail===2 && main.dataset.tool==='select' && !e.target.dataset.dir && !e.altKey && !e.shiftKey)
    setTool('type');
  const type=main.dataset.tool==='type' && !e.metaKey;
  const pan=e.button===1 || main.classList.contains('space') || main.dataset.tool==='hand';
  let move;
  if(pan){
    const x=main.scrollLeft,y=main.scrollTop;
    main.classList.add('panning');
    move=ev=>main.scrollTo(x+e.clientX-ev.clientX,y+e.clientY-ev.clientY);
  }else{
    const input=$('composeInput');
    const anchor=e.shiftKey && document.activeElement===input && idx===selected?
      (input.selectionDirection==='backward'?input.selectionEnd:input.selectionStart):null;
    main.focus();
    if(idx!==selected || type) document.querySelector('aside').scrollTop=0;
    if(e.target.closest('#bounds')) move=transformFrame(e);
    else if(!el){
      if(type && !e.target.closest('#paper')){choose([]);inspect();return}
      move=rectangle(e,type);
    }else if(type){
      choose([idx]);inspect();move=selectText(e,el,frames[selected],anchor);
    }else if(e.shiftKey && !e.target.dataset.dir){
      const ids=selectionIds();
      choose(ids.includes(idx)?ids.filter(i=>i!==idx):[...ids,idx]);inspect();return;
    }else{
      if(!multi.includes(idx)) choose([idx]);
      inspect();move=transformFrame(e);
    }
  }
  main.setPointerCapture(e.pointerId);
  main.onpointermove=move;
  main.onpointercancel=()=>{move.finish=null};
  main.onlostpointercapture=ev=>{
    main.onpointermove=null;main.classList.remove('panning');$('marquee').hidden=true;
    move.finish?.();
    status();
  };
}
let copiedFrames=null;
function command(key,shift=false){
  if($('layout').open || main.onpointermove || document.body.classList.contains('output')) return;
  const f=frames[selected], pair=selectedRange();
  if(key==='a' && main.dataset.tool==='select'){choose(frames.map((_,i)=>i));inspect()}
  else if(key==='0' || key==='1') zoomAt(Number(key));
  else if(key==='+' || key==='=') $('plus').click();
  else if(key==='-') $('minus').click();
  else if(key==='z') $(shift?'redo':'undo').click();
  else if(key==='d') $('duplicate').click();
  else if(key==='c' && pair){
    copiedFrames=null;
    send('copy',f.text.slice(...pair));
  }else if(main.dataset.tool!=='type'){
    if(f && (key==='c' || key==='x')){
      copiedFrames=JSON.parse(JSON.stringify(selectedFrames()));
      if(key==='x') $('remove').click();
    }else if(key==='v' && copiedFrames){
      remember();insertCopy(copiedFrames);
    }
  }
}
function editorKey(e){
  if(e.isComposing || $('layout').open || main.onpointermove) return;
  if(e.target===$('composeInput')) return textKey(e);
  if(e.target.closest('input,textarea,select')){
    if(e.key==='Escape'){main.focus();e.preventDefault()}
    return;
  }
  const key=e.key.toLowerCase();
  if(e.metaKey || e.ctrlKey){
    if(!['a','0','1','+','=','-','c','x','v','d','z'].includes(key)) return;
    command(key,e.shiftKey);
  }else if(e.code==='Space' && !e.target.closest('button')) main.classList.add('space');
  else if(e.code==='KeyV' || key==='escape') setTool('select');
  else if(e.code==='KeyT') setTool('type');
  else if(e.code==='KeyH') setTool('hand');
  else if(frames[selected] && main.dataset.tool==='select'){
    if(key==='delete' || key==='backspace') $('remove').click();
    else if(key.startsWith('arrow')){
      const step=e.shiftKey?1:.1;
      if(!e.repeat) remember();
      const [dx,dy]=delta(selectedFrames(),step*((key==='arrowright')-(key==='arrowleft')),
        step*((key==='arrowdown')-(key==='arrowup')));
      for(const i of selectionIds()){
        const f=frames[i];
        delete f.slot;f.x+=dx;f.y+=dy;paint(i);
      }
      inspect();status();
    }else return;
  }else return;
  e.preventDefault();
}
function setupEditor(){
  const icons={
    leftEdge:'M2 2v16M5 5h12v3H5zM5 12h8v3H5z',
    centerX:'M10 1v4m0 3v4m0 3v4M3 5h14v3H3zM6 12h8v3H6z',
    rightEdge:'M18 2v16M3 5h12v3H3zM7 12h8v3H7z',
    topEdge:'M2 2h16M5 5v12h3V5zM12 5v8h3V5z',
    centerY:'M1 10h4m3 0h4m3 0h4M5 3v14h3V3zM12 6v8h3V6z',
    bottomEdge:'M2 18h16M5 3v12h3V3zM12 7v8h3V7z',
    gapX:'M2 3v14M18 3v14M8 5h4v10H8zM2 10h6m4 0h6',
    gapY:'M3 2h14M3 18h14M5 8h10v4H5zM10 2v6m0 4v6',
    reload:'M16.5 8a6.8 6.8 0 1 0-.8 6M16.5 3.5V8H12',
    setup:'M3 2.5h14v15H3zM6 6h8v8H6z',
    open:'M2 15V4h6l2 2h7v3M2 16l2.5-7H19l-2.5 7z',
    save:'M10 2v10m-4-4 4 4 4-4M3 12v5h14v-5',
    print:'M5 7V2h10v5M5 14H2V7h16v7h-3M5 11h10v7H5z',
    selectTool:'M4 2l12.5 9-6 .8L7 17.5z',
    typeTool:'M3.5 6V3.5h13V6M10 3.5v13M7 16.5h6',
    handTool:'M6 10V5a1.4 1.4 0 0 1 2.8 0v4-6a1.4 1.4 0 0 1 2.8 0v6-5a1.4 1.4 0 0 1 2.8 0v6-3a1.4 1.4 0 0 1 2.8 0v4c0 4-2 7-6 7-3 0-4-.7-5.5-2.6l-3.1-4.2c-1.1-1.7.6-3.1 2-1.7L6 11',
    undo:'M7 3 2.5 7.5 7 12M3 7.5h9a5 5 0 0 1 0 10H9',
    redo:'M13 3l4.5 4.5L13 12m4-4.5H8a5 5 0 0 0 0 10h3',
    minus:'M4 10h12',plus:'M4 10h12M10 4v12',
    fit:'M3 7V3h4m6 0h4v4m0 6v4h-4m-6 0H3v-4',
    add:'M3 10h14M10 3v14',duplicate:'M7 7h10v10H7zM4 13H3V3h10v1',
    remove:'M3 5h14M8 5V2.5h4V5M5 5l1 12h8l1-12M8.5 8.5v5m3-5v5',
    edit:'M11 3h6v6m0-6-8 8M8 4H3v13h13v-5'
  };
  for(const [id,path] of Object.entries(icons)){
    const b=$(id);
    if(!b.textContent) b.setAttribute('aria-label',b.title);
    b.insertAdjacentHTML('afterbegin','<svg viewBox="0 0 20 20" aria-hidden="true"><path d="'+path+'"/></svg>');
  }
  for(const tool of ['select','type','hand']) $(tool+'Tool').onclick=()=>setTool(tool);
  $('undo').onclick=()=>travel(past,future);
  $('redo').onclick=()=>travel(future,past);
  handles($('bounds'));
  for(const [axis,ids] of [['x',['leftEdge','centerX','rightEdge','gapX']],['y',['topEdge','centerY','bottomEdge','gapY']]])
    ids.forEach((id,i)=>$(id).onclick=()=>arrange(axis,i===3?undefined:i/2));
  $('reference').onchange=()=>{updateBounds();main.focus()};
  $('duplicate').onclick=()=>{remember();insertCopy(selectedFrames())};
  $('remove').onclick=()=>{
    remember();
    const ids=new Set(selectionIds());
    frames=frames.filter((_,i)=>!ids.has(i));choose([]);draw();setTool('select');
  };
  main.onpointerdown=pointerDown;
  document.addEventListener('focusin',e=>send('editing',e.target===$('composeInput')?'canvas':!!e.target.closest('input,textarea,select,dialog')));
  document.addEventListener('focusout',()=>{editingControl=null;send('editing',false)});
  document.onkeydown=editorKey;
  document.onkeyup=e=>{if(e.code==='Space') main.classList.remove('space')};
  window.onblur=()=>main.classList.remove('space');
  $('composeInput').onblur=()=>{clearPick();inputLines=null;preferredLine=null;selectionButtons()};
  $('composeInput').onselect=syncCaret;
  $('text').onfocus=()=>{clearPick();selectionButtons()};
  setupZoom();
}
