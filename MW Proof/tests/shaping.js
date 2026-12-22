(()=>{
  const check=(ok,message)=>{if(!ok) throw Error(message)};
  const near=(v,w)=>check(Math.abs(v-w)<.01,v+' vs '+w);
  const saved=JSON.stringify({version:2,page,frames});
  const show=(text,direction,ot={},options={})=>{
    frames=[{...base,text,direction,size:20,leading:32,w:80,h:80,ot,...options}];
    choose([0]);draw();
    const copy=paper.firstChild.firstChild;
    check(!copy.textContent && !copy.querySelector('text'),'no browser text shaping');
    return {copy,row:copy.layout.rows.get(0)};
  };
  for(const direction of ['horizontal-tb','vertical-rl']){
    const v=direction==='vertical-rl';
    const {copy,row}=show('AV',direction);
    near(row[1].start,8);
    check(row[0].mode===(v?'sideways':'horizontal'),'orientation');
    check(copy.querySelector('use').getAttribute('transform').includes('rotate(90)')===v,'rotation');
    near(show('AV',direction,{kern:0}).row[1].start,10);
    const lig=show('fi',direction,{liga:1});
    check(lig.row.length===1 && lig.row[0].parts.length===1,'ligature');
    const caret=textLines(lig.copy).get(0);
    check(caret.length===2 && caret[1].a===1,'ligature input offsets');
    near(caret[1].start,7);
    check(show('fi',direction,{liga:0}).row.length===2,'liga off');
    const pair=show('AVAV',direction,{kern:1},v?{h:16/mm}:{w:16/mm});
    near(pair.row[0].end,10);
    check(pair.row.length===1,'kerning stops at break');
    const repeated=show('가가가',direction);
    check(repeated.copy.querySelectorAll('path').length===1 && repeated.copy.querySelectorAll('use').length===3,'outline reuse');
    const last=repeated.copy.querySelector('use:last-child'),before=last.getAttribute('transform');
    frames[0].tracking=50;paint(0);
    check(last===repeated.copy.querySelector('use:last-child') && last.getAttribute('transform')!==before,'move existing outlines');
    near(textLines(repeated.copy).get(0)[2].start,42);
    frames[0].text='가나가';paint(0);
    check(repeated.copy.querySelectorAll('path').length===2,'replace outlines after edit');
    const centered=show('A',direction,{}, {align:'center'});
    near(centered.row[0].start,(80*mm-10)/2);
    const transforms=centered.copy.innerHTML;
    zoomAt(2);paint(0);
    check(centered.copy.innerHTML===transforms,'zoom-independent positions');
    zoomAt(0);
  }
  const tcy=show('가AV나','vertical-rl',{kern:1},{groups:[[1,3]]}).row[1];
  check(tcy.mode==='tcy' && tcy.parts.length===2,'horizontal group');
  near(tcy.end-tcy.start,20);near(tcy.parts[1].x,400);
  const wrap=show('AV AV','horizontal-tb',{kern:0},{w:34/mm});
  check(wrap.row.map(u=>u.text).join('')==='AV','word boundaries');
  restore(saved);return true;
})()
