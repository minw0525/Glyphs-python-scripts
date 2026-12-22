(()=>{
  const expect=(ok,msg)=>{if(!ok) throw Error(msg)};
  const near=(a,b)=>expect(Math.abs(a-b)<.1,a+' vs '+b);
  const old=JSON.stringify({version:2,page,frames});
  if(document.documentElement.lang==='en'){
    expect($('setup').textContent==='Page Setup' && page.format==='A4','English UI');
    expect($('format').querySelector('[value="신국판"]').textContent==='Shingukpan','localized preset keys');
    for(const node of document.querySelectorAll('header *,aside *,dialog *'))
      if(node.id!=='family') expect(!/[가-힣]/.test(node.textContent+node.title+(node.getAttribute('aria-label')||'')),'untranslated '+node.id);
  }else expect($('setup').textContent==='판형·판면','Korean UI');
  const h='horizontal-tb', v='vertical-rl';
  function show(text,language,direction,spacing,limit=200,align='start'){
    frames=[{...base,text,language,direction,size:20,leading:30,w:limit/mm,h:limit/mm,align,wordSpacing:spacing}];
    selected=0;draw();
    const c=paper.firstChild.firstChild;
    expect(c.lang===language && c.layout.text===text,'frame language and text');
    const start=i=>c.layout.rows.get(0)[i].start;
    return {c,gap:()=>start(2)-start(1)};
  }
  for(const dir of [h,v]){
    near(show('A A','en-US',dir,[80,120,150]).gap(),24);
    near(show('A A A','en-US',dir,[80,100,120],49,'justify').gap(),24);
    near(show('A A A','en-US',dir,[80,100,120],37,'justify').gap(),17);
    expect(show('A A A','en-US',dir,[90,100,120],37,'justify').c.layout.rows.get(1)[0].a===2,'minimum');
  }
  const width=lang=>show('A',lang,h).c.layout.rows.get(0)[0].end;
  near(width('en-US'),10);near(width('tr'),20);
  const path=lang=>show('자',lang,v).c.querySelector('path').getAttribute('d');
  expect(path('ko')!==path('ja'),'vertical locl');
  const raw=JSON.stringify({version:2,page,frames:[{...base,language:'en-GB',wordSpacing:[80,95,120],autoOpsz:true}]});
  restore(raw);
  expect($('language').value==='en-GB' && $('wordDesired').value==='95' && frames[0].autoOpsz,'roundtrip');
  const good=frames;
  restore(raw.replace('[80,95,120]','[100,95,120]'));
  expect(good===frames,'invalid range accepted');
  const opsz={tag:'opsz',min:8,max:144,value:14};
  const f={...frames[0],axes:{opsz:43}};
  for(const [size,want] of [[1,8],[23.5,23.5],[400,144]]) near(axisValue({...f,size},opsz),want);
  near(axisValue({...f,autoOpsz:false},opsz),43);
  near(axisValue(f,{...opsz,tag:'wdth'}),14);
  restore(old);
  return true;
})()
