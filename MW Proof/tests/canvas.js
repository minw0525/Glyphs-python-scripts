(()=>{
  const check=(ok,label)=>{if(!ok) throw Error(label)};
  const near=(a,b)=>Math.abs(a-b)<.001;
  const old=JSON.stringify({version:2,page,frames});
  const key=(key,shiftKey=false)=>document.activeElement.dispatchEvent(
    new KeyboardEvent('keydown',{key,shiftKey,bubbles:true,cancelable:true}));
  const f=(x,y,w,h)=>({...base,x,y,w,h,text:'가나다',ot:{kern:0},axes:{wght:450}});
  const sample=[f(20,20,30,10),f(100,60,20,20),f(140,130,40,30)];
  restore(JSON.stringify({version:2,page:defaultPage,frames:sample}));
  setTool('select');
  const point=(x,y)=>{
    const b=paper.getBoundingClientRect();
    return {clientX:b.x+x*mm*scale,clientY:b.y+y*mm*scale};
  };
  const drag=rectangle(point(125,90),false);
  drag(point(48,25));$('marquee').hidden=true;
  check(multi.join()==='0,1' && !$('arrange').hidden && !$('bounds').hidden,'reverse marquee touching frames');
  const add=rectangle({...point(190,170),shiftKey:true},false);
  add(point(155,140));$('marquee').hidden=true;
  check(multi.length===3,'add marquee');
  for(const [id,axis,size,ratio] of [['leftEdge','x','w',0],['centerX','x','w',.5],['rightEdge','x','w',1],
      ['topEdge','y','h',0],['centerY','y','h',.5],['bottomEdge','y','h',1]]){
    const box=extent(frames);
    $(id).click();
    check(frames.every(f=>near(f[axis]+f[size]*ratio,box[axis]+box[size]*ratio)),id);
    command('z');
    check(multi.length===3 && frames[1].x===100 && frames[1].y===60,'undo grouping');
  }
  $('gapX').click();check(near(frames[1].x,85),'horizontal spacing');
  $('gapY').click();check(near(frames[1].y,70),'vertical spacing');
  const move=transformFrame({...point(22,22),target:paper.firstChild});
  move(point(-100,-100));
  check(frames[0].x===0 && frames[0].y===0 && frames[1].x===65,'preserve relative offsets at boundary');
  const resize=transformFrame({...point(160,140),target:$('bounds').querySelector('[data-dir=se]')});
  resize(point(80,70));
  check(near(frames[0].w,15) && near(frames[2].h,15),'collective resize');
  command('c');command('v');
  check(frames.length===6 && multi.join()==='3,4,5' && frames[3].axes!==frames[0].axes,'copy selection');
  key('Backspace');check(frames.length===3 && !multi.length,'delete selection');
  command('z');check(frames.length===6 && multi.length===3,'undo delete');
  command('a');check(multi.length===6,'select all');
  page={...defaultPage,facing:true,inside:28,outside:14};frames[2].side=1;pageControls();draw();
  $('reference').value='area';$('leftEdge').click();
  check(frames[0].x===14 && frames[2].x===28 && frames[2].side===1,'mirrored margins');
  $('reference').value='page';$('bottomEdge').click();
  check(frames.every(f=>near(f.y+f.h,page.ph)),'page alignment');
  $('reference').value='selection';
  setTool('type');
  const make=rectangle(point(230,20),true);
  make(point(300,80));make.finish();$('marquee').hidden=true;
  const input=$('composeInput');
  check(frames[selected].side===1 && near(frames[selected].w,70) && document.activeElement===input,'draw right page frame');
  const type=text=>{input.value=text;input.dispatchEvent(new Event('input',{bubbles:true}))};
  type('가\n\n나');
  key('ArrowLeft');key('ArrowLeft');
  check(input.selectionStart===2 && paper.querySelector('.caret'),'blank line');
  key('Escape');
  check(main.dataset.tool==='select' && $('text').value==='가\n\n나','commit and exit');
  const frame=frames[selected];
  Object.assign(frame,{direction:'vertical-rl',text:'가12나',groups:[[1,3]]});
  draw();setTool('type');startInput(1);
  key('ArrowDown',true);
  check(selectedRange().join()==='1,3','vertical combined selection');
  type('한가12나');
  check(frame.groups[0].join()==='2,4' && $('text').value===frame.text,'preserve groups after insertion');
  type('한가나');check(!frame.groups.length,'discard overwritten group');
  key('Escape');command('z');
  check(frames[selected].text==='가12나','undo direct input');
  restore(old);
  return true;
})()
