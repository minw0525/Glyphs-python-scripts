(()=>{
  const assert=(ok,label)=>{if(!ok) throw Error(label)};
  const near=(a,b)=>Math.abs(a-b)<.01;
  const edit=(key,value)=>{
    $(key)[typeof value==='boolean'?'checked':'value']=value;
    $(key).dispatchEvent(new Event('input',{bubbles:true}));
  };
  const original=JSON.stringify({version:1,frames});
  $('setup').click();
  edit('format','신국판');edit('method','grid');edit('stock','A4');
  edit('marks',true);edit('guidesOn',true);edit('facing',true);
  edit('placement','replace');
  assert(!$('apply').disabled && $('measure').textContent.includes('112.89 × 133.35'),'32 x 24');
  $('apply').click();
  assert(frames.length===2 && frames[1].side===1 && frames[0].slot===0,'facing pages');
  const grid={...page};
  for(const flow of ['horizontal-tb','vertical-rl']){
    for(const track of [0,50,-20]){
      applyPage({...grid,flow,track},true);
      const f=frames[0], v=flow==='vertical-rl';
      const run=(32+31*track/1000)*10/mm;
      assert(near(v?f.h:f.w,run) && near(v?f.w:f.h,133.35),'grid sizes');
      f.text='가'.repeat(32*24);
      f.ot={vert:0,vkrn:0};
      paint(0);
      const el=paper.firstChild, copy=el.firstChild;
      const rows=copy.layout.rows.size;
      assert(rows===24 && !el.classList.contains('over'),
        [flow,track,rows,copy.clientHeight,copy.scrollHeight,copy.clientWidth,copy.scrollWidth].join(' '));
      f.text+='가';paint(0);
      assert(el.classList.contains('over'),'overset');
    }
  }
  applyPage({...grid,method:'margin',inside:22,outside:15,columns:2,gutter:5},true);
  assert(frames.length===4 && frames[0].x===15 && frames[2].x===22,'mirrored margins');
  assert(frames[0].w===55 && frames[1].x===75,'columns');
  const raw=JSON.stringify({version:2,page,frames});
  restore(original);
  assert(!page.facing && page.pw===210 && page.ph===297,'legacy A4');
  restore(raw);
  assert(page.facing && page.sw===210 && page.marks && frames[3].slot===1,'roundtrip');
  $('setup').click();
  edit('stock','trim');
  assert($('apply').disabled,'cut mark clearance');
  edit('marks',false);edit('stock','A5');
  assert($('apply').disabled,'undersize output');
  edit('stock','custom');edit('sw',330);edit('sh',244);
  assert(!$('apply').disabled,'custom output');
  edit('format','A5');edit('orientation','landscape');
  assert(near(readPage().pw,210) && near(readPage().ph,148),'rotate');
  edit('inside',211);
  assert($('apply').disabled,'invalid margins');
  $('cancel').click();
  assert(page.pw===152,'cancel');
  restore(original);
  return true;
})()
