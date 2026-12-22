(()=>{
  const check=(ok,msg)=>{if(!ok) throw Error(msg)};
  const original=JSON.stringify({version:2,page,frames});
  const source='🦊가Z나한12다\nA 가';
  for(const direction of ['horizontal-tb','vertical-rl']){
    for(const kinsoku of ['native','out']){
      frames=[{...base,text:source,direction,kinsoku,w:100,h:100,groups:[[5,8]]}];
      choose([0]);draw();
      const f=frames[0], copy=paper.firstChild.firstChild;
      check(copy.layout.text==='가나12다\nA 가','fallback characters in '+direction+' '+kinsoku);
      check(!$('notice').textContent,'unexpected warning '+$('notice').textContent);
      check(f.text===source && $('text').value===source && f.groups[0].join()==='5,8','source changed');
      const row=textLines(copy,f).get(0);
      check(row[0].a===2 && row[0].b===3 && row[1].a===4 && row[1].b===5,'UTF-16 offsets');
      check(Math.abs(row[1].start-row[0].end)<.1,'missing glyph occupied space');
      if(direction==='vertical-rl'){
        check(row[2].mode==='tcy' && row[2].text==='12','combined digits');
        check(row[2].a===6 && row[2].b===8,'combined digit offsets');
      }
      setTool('type');startInput(4,5);
      check(f.text.slice(...selectedRange())==='나' && copy.querySelector('.mark'),'selection after missing glyph');
      setTool('select');
      f.text='한🦊Z';f.groups=[];paint(0);
      check(!copy.layout.text && !paper.querySelector('path'),'empty proof');
      check(textLines(copy,f).get(0)?.length===1,'empty insertion point');
    }
  }
  restore(original);
  return true;
})()
