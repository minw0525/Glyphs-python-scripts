(()=>{
  const check=(ok,why)=>{if(!ok) throw Error(why)};
  const old=JSON.stringify({version:2,page,frames});
  const key=(key,code,metaKey=false)=>document.activeElement.dispatchEvent(
    new KeyboardEvent('keydown',{key,code,metaKey,bubbles:true,cancelable:true}));
  const text='가나다라마\n바 사아자';
  function show(direction,kinsoku='out',source=text){
    frames=[{...base,direction,kinsoku,text:source,size:20,leading:32,
      w:180/mm,h:180/mm,ot:{vkrn:0},axes:{wght:410},wordSpacing:[80,100,120]}];
    selected=0;draw();
    return paper.firstChild;
  }
  key('t','KeyT');
  check(main.dataset.tool==='type','type shortcut');
  for(const direction of ['horizontal-tb','vertical-rl']){
    const v=direction==='vertical-rl';
    for(const kinsoku of ['native','out']){
      const el=show(direction,kinsoku), box=el.firstChild.getBoundingClientRect();
      const at=(line,pos)=>({clientX:v?box.right-line*scale:box.left+pos*scale,
        clientY:v?box.top+pos*scale:box.top+line*scale});
      const drag=selectText(at(48,58),el,frames[0]);
      drag(at(16,22));
      check(text.slice(...selectedRange())==='나다라마\n바 사',direction+kinsoku+JSON.stringify(picked));
      check(el.querySelectorAll('.mark').length===2 && !$('edit').disabled,'multiline highlight');
    }
    const el=show(direction,'out','가나다라마바사');
    frames[0][v?'h':'w']=65/mm;
    paint(0);
    const lines=textLines(el.firstChild,frames[0]);
    check(lines.size===3 && lines.get(1)[0].a===3,'soft break offset');
  }
  const el=show('vertical-rl','out','가12나');
  const row=textLines(el.firstChild,frames[0]).get(0);
  check(row[1].a===1 && row[1].b===3 && row[2].a===3,'combined numerals');
  key('v','KeyV');
  const handles=el.querySelectorAll('.handle');
  check(handles.length===8 && handles[0].getBoundingClientRect().width>14,'handle targets');
  for(const h of handles){
    const f=frames[0],dir=h.dataset.dir;
    Object.assign(f,{x:20,y:20,w:40,h:40});
    transformFrame({target:h,clientX:0,clientY:0},el,f)({clientX:mm*scale*3,clientY:mm*scale*4});
    check(f.x===(dir.includes('w')?23:20) && f.y===(dir.includes('n')?24:20) &&
          f.x+f.w===(dir.includes('e')?63:60) && f.y+f.h===(dir.includes('s')?64:60),dir);
  }
  key('c','KeyC',true);key('v','KeyV',true);
  check(frames.length===2 && frames[1].text==='가12나' && frames[0].axes!==frames[1].axes,'deep copy');
  key('x','KeyX',true);check(frames.length===1,'cut');
  key('z','KeyZ',true);check(frames.length===2,'undo');
  $('redo').click();check(frames.length===1,'redo');
  selected=0;inspect();$('text').focus();
  key('Backspace','Backspace');check(frames.length===1,'protect input');
  main.focus();key('Backspace','Backspace');
  check(!frames.length && $('properties').hidden,'delete final frame');
  $('undo').click();check(frames.length===1,'restore final frame');
  const pos=()=>{const r=paper.getBoundingClientRect();return [r.x+100*scale,r.y+150*scale]};
  const [x,y]=pos();
  main.dispatchEvent(new WheelEvent('wheel',{clientX:x,clientY:y,ctrlKey:true,deltaY:-120,cancelable:true}));
  check(Math.abs(pos()[0]-x)<2 && Math.abs(pos()[1]-y)<2 && scale>1,'zoom anchor');
  $('fit').click();
  restore(old);
  return true;
})()
