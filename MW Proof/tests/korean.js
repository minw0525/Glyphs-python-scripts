(()=>{
  const expect=(ok,label)=>{if(!ok) throw Error(label)};
  for(const direction of ['horizontal-tb','vertical-rl']){
    const v=direction==='vertical-rl';
    function composeTest(text,limit,options={}){
      frames=[{...base,direction,text,size:20,leading:30,w:(v?240:limit)/mm,h:(v?limit:240)/mm,
               ot:{vkrn:0},punctuation:'font',...options}];
      draw();
      const {text:original,rows}=paper.firstChild.firstChild.layout;
      expect(original===text,'original text');
      return [...rows.values()].map(row=>row.map(u=>u.text).join('').trimEnd()).join('|');
    }
    const at=(i,line=0)=>paper.firstChild.firstChild.layout.rows.get(line)[i].start;
    const check=(text,width,result,options)=>{
      const got=composeTest(text,width,options);
      expect(got===result,direction+' '+text+' expected '+result+' got '+got);
    };
    check('가나다「라마」',81,'가나다|「라마」');
    check('가나다라」마',81,'가나다|라」마');
    check('가나다라」마',98,'가나다라」|마',{kinsoku:'in'});
    check('가나다라」마',98,'가나다라」|마',{kinsoku:'balance'});
    expect(Math.abs(at(4)-at(0)-78)<.15,'push in');
    check('가나다라」마',81,'가나다라|」마',{kinsoku:'none'});
    check('가나다라마',61,'가나|다라마',{noStart:'라'});
    check('가나다라마',61,'가나|다라마',{noEnd:'다'});
    check('가나다 라마바',101,'가나다|라마바',{wrap:'keep-all'});
    check('가나다 라마바',101,'가나다 라|마바');
    check('가나다라마바',71,'가나다|라마바',{align:'justify'});
    expect(Math.abs(at(2)-at(0)-51)<.15,'justification');
    expect(Math.abs(at(2,1)-at(0,1)-40)<.15,'last line');
    check('가나\n\n다라',100,'가나||다라',{align:'justify'});
    for(const distribute of ['word','letter']){
      check('가나 다라마바사',91,'가나 다|라마바사',{align:'justify',distribute});
      const word=at(3)-at(2), letter=at(1)-at(0);
      expect(distribute==='word'?word>letter:word<letter,'spacing priority');
    }
    composeTest('가A나',120,{mixed:'0'});
    const noGap=at(2)-at(0);
    composeTest('가A나',120,{mixed:'0.125'});
    expect(Math.abs(at(2)-at(0)-noGap-5)<.15,'mixed spacing');
    composeTest('가」나',120,{punctuation:'half'});
    expect(at(2)-at(0)<39,'punctuation');
    composeTest('가」나',120,{punctuation:'edge'});
    expect(Math.abs(at(2)-at(0)-40)<.15,'interior punctuation');
    composeTest('가」「나',120,{punctuation:'edge'});
    expect(at(3)-at(0)<59,'adjacent punctuation');
    const number='1,234.56%';
    composeTest(number,250);
    const width=paper.firstChild.firstChild.layout.rows.get(0).at(-1).end;
    check('가나다'+number,width+30,'가나다|'+number);
    if(v){
      expect([...paper.firstChild.firstChild.layout.rows.values()].flat().filter(u=>u.mode==='tcy').length===2,'TCY');
      check('가나다라',64,'가나다|라',{groups:[[1,3]]});
      for(const limit of [55,61,72,82,97]){
        const lines=composeTest('다'.repeat(36),limit,{ot:{vkrn:1}}).split('|');
        expect(lines.every(s=>s.length<=1+Math.floor((limit-20)/13)),'kerned line at '+limit+' '+lines);
        for(const row of paper.firstChild.firstChild.layout.rows.values())
          expect(row.at(-1).advance===1,'kerning at line end');
      }
    }
    check('가나다라',81,'가나다라',{kinsoku:'native'});
  }
  restore(JSON.stringify({version:1,frames:[{...base,kinsoku:undefined}]}));
  expect(frames[0].kinsoku==='native','old presets');
  const original=frames;
  restore(JSON.stringify({version:1,frames:[{...base,mixed:'-10'}]}));
  expect(original===frames,'invalid spacing in preset');
  return true;
})()
