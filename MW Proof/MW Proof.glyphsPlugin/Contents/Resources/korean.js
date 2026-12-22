const opening='([{‘“〈《「『【〔〖〘〚（［｛｟«‹';
const closing=')]}’”〉》」』】〕〗〙〛）］｝｠»›';
const stops='、。，．：；！？';
const koreanDefaults={
  kinsoku:'out', punctuation:'edge', mixed:'0.125', distribute:'even',
  noStart:closing+stops+'.,:;!?%％‰℃°′″…‥·・~～〜ー', noEnd:opening+'₩$￦￥£€'
};

// HarfBuzz returns advances in ems. Only the frame layout uses points.
function koreanUnits(f,breaks){
  const units=shaper.units(f,breaks);
  const track=f.size*f.tracking/1000;
  for(const u of units){
    u.space=/^[ \t]+$/.test(u.text);
    u.cjk=/[\p{Script=Hangul}\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}]/u.test(u.text);
    u.roman=/^[\p{Script=Latin}0-9]/u.test(u.text) || u.mode==='tcy';
    u.width=u.advance*f.size+track;
    if(f.wordSpacing && u.text===' '){
      const [min,desired,max]=f.wordSpacing,percent=u.advance*f.size/100;
      u.width+=(desired-100)*percent;
      u.reduce=(desired-min)*percent;
      u.grow=(max-desired)*percent;
    }
  }
  return units;
}

function koreanSpacing(units,f){
  const size=f.size, mixed=f.kinsoku==='native'?0:Number(f.mixed)*size;
  const forbid=f.kinsoku!=='none', half=f.punctuation==='half';
  for(const [i,u] of units.entries()){
    const p=units[i-1], c=u.text;
    u.open=opening.includes(c);
    u.close=closing.includes(c) || stops.includes(c);
    u.noStart=forbid && f.noStart.includes([...c][0]);
    u.noEnd=forbid && f.noEnd.includes([...c].at(-1));
    u.left=u.right=u.gap=0;
    if(f.kinsoku!=='native' && f.punctuation!=='font' && (u.open || u.close) && u.width>size*(.5+f.tracking/1000)){
      // Trim only sidebearing space, never stretch a proportional mark.
      const ink=shaper.punctuationBounds(u);
      if(ink){
        const spare=u.open?size*ink[0]:u.width-size*(ink[1]+f.tracking/1000);
        const cut=Math.max(0,Math.min(u.width-size*(.5+f.tracking/1000),spare-size*.025));
        if(u.open) u.left=cut;
        else u.right=cut;
      }
    }
    if(!p || u.hard || p.hard) continue;
    if((u.roman && p.cjk) || (p.roman && u.cjk)) u.gap=mixed;
    if(half) u.gap-=p.right+u.left;
    else if((p.close || p.open) && (u.open || u.close)) u.gap-=Math.max(p.right,u.left);
    const pair=/[—…‥]/.test(c) && p.text===c;
    // TCY can split one decimal number across several different shaping runs.
    const number=/[0-9]$/.test(p.text) && (/^[0-9]/.test(c) ||
      (/^[.,:/-]$/.test(c) && /^[0-9]/.test(units[i+1]?.text))) ||
      (/^[.,:/-]$/.test(p.text) && /[0-9]$/.test(units[i-2]?.text) && /^[0-9]/.test(c));
    const latin=p.roman && u.roman && p.mode!=='tcy' && u.mode!=='tcy';
    const joiner=(p.roman && /[.,:’'\/-]/.test(c) && units[i+1]?.roman) ||
      (u.roman && /[.,:’'\/-]/.test(p.text) && units[i-2]?.roman);
    u.banned=latin || joiner || number || /[\u00a0\u2060\u202f]/.test(c+p.text) || (forbid && pair);
    u.word=p.space && !u.space;
    u.letter=!p.space && !u.space && !p.open && !p.noEnd && !u.close && !u.noStart && !u.banned &&
      (p.cjk || u.cjk || p.close || u.open);
    u.shrink=u.word?(f.wordSpacing?p.reduce||0:p.width*.4):u.letter?size*.045+Math.max(0,u.gap):0;
    if(u.word && f.wordSpacing) u.expand=p.grow||0;
  }
}

// Consider legal line endings within the available measure. For justified
// paragraphs, compare the total spacing cost of the remaining lines too.
function koreanLines(units,limit,f,terminal){
  const lines=[], justify=f.align==='justify', em=f.size;
  const push=['in','balance'].includes(f.kinsoku);
  for(let start=0;start<=units.length;){
    let end=start;
    while(end<units.length && !units[end].hard) end++;
    if(start===end) lines.push({a:start,b:start,blank:units[start]?.offset??f.text.length});
    const best=new Map([[end,{cost:0}]]);
    function lineAt(a){
      let width=-units[a].left, shrink=0, wordShrink=0, slots=0;
      let choice, emergency;
      for(let i=a;i<end;i++){
        const u=units[i];
        if(i>a){
          width+=u.gap;
          shrink+=u.shrink;
          if(u.word) wordShrink+=u.shrink;
          if(u.word || u.letter) slots++;
        }
        width+=u.width;
        const diff=limit-width+u.right+terminal;
        const squeeze=push && (u.noStart || units[i-1]?.noEnd);
        const capacity=squeeze?shrink:justify && f.wordSpacing?wordShrink:0;
        if(i>a && diff < -(push || (justify && f.wordSpacing)?shrink:0)-em) break;
        if(u.space && i>a && i+1<end) continue;
        let next=i+1;
        while(next<end && units[next].space) next++;
        const last=next===end, over=diff<-.02;
        const banned=!last && (units[next].banned || units[next].noStart || u.noEnd);
        const line={a,b:i+1,next,last,diff,capacity,squeeze};
        if(!over || i===a){
          if(!emergency || !banned || emergency.banned)
            emergency={...line,banned};
        }
        if(banned) continue;
        if(!last && f.wrap==='keep-all' && !units[next].word) continue;
        if(over && (-diff>capacity || (last && !squeeze))) continue;
        const amount=diff/em;
        let cost=last && !over?0:amount*amount/(justify?Math.max(1,slots):1);
        if(justify){
          cost+=best.get(next).cost;
          if(!last && !slots) cost+=12;
          if(last && i===a && a!==start) cost+=1;
        }
        if(over && squeeze && f.kinsoku==='in') cost-=2;
        if(!choice || cost<=choice.cost) choice={...line,cost};
      }
      return choice || {...emergency,cost:100+(best.get(emergency.next)?.cost||0)};
    }
    if(justify) for(let a=end-1;a>=start;a--) best.set(a,lineAt(a));
    for(let a=start;a<end;){
      const line=justify?best.get(a):lineAt(a);
      lines.push(line);
      a=line.next;
    }
    start=end+1;
  }
  return lines;
}

function layoutFrame(f,extra){
  // Old presets retain strict wrapping without the extra mixed-script spacing.
  if(f.kinsoku==='native' && !f.wordSpacing)
    f={...f,kinsoku:'out',punctuation:'font',mixed:'0',distribute:'even'};
  const v=f.direction==='vertical-rl',limit=(v?f.h:f.w)*mm,depth=(v?f.w:f.h)*mm+extra;
  const terminal=f.slot!==undefined && page.method==='grid'?f.size*f.tracking/1000:0;
  shaper.configure(f,axes);
  let units,lines,breaks=new Set();
  // An unsafe boundary can change pair positioning or a contextual lookup.
  for(let pass=0;pass<4;pass++){
    units=koreanUnits(f,breaks);
    koreanSpacing(units,f);
    lines=koreanLines(units,limit,f,terminal);
    const next=new Set();
    for(const {a,b} of lines){
      const u=units[a];
      if(a && b>a && (u.unsafe || breaks.has(u.offset))) next.add(u.offset);
    }
    if(next.size===breaks.size && [...next].every(i=>breaks.has(i))) break;
    breaks=next;
  }
  const rows=new Map();
  let over=lines.length*f.leading>depth+.02;
  const align=f.align==='center' ? .5 : f.align==='end'?1:0;
  for(const [line,{a,b,blank,last,diff,capacity,squeeze}] of lines.entries()){
    if(blank!==undefined){
      rows.set(line,[{a:blank,b:blank,start:limit*align,end:limit*align,parts:[],text:''}]);
      continue;
    }
    const row=units.slice(a,b);
    const expand=diff>0 && !last && f.align==='justify';
    const gaps=expand?row.slice(1):[];
    const words=gaps.filter(u=>u.word), letters=gaps.filter(u=>u.letter);
    const wordWeight=words.length*(f.distribute==='word'?4:1);
    const total=wordWeight+letters.length*(f.distribute==='letter'?4:1);
    const maxGrow=f.wordSpacing?words.reduce((sum,u)=>sum+u.expand,0):Infinity;
    const wordExtra=total?Math.min(maxGrow,diff*wordWeight/total):0;
    let pos=align*Math.max(0,diff);
    for(const [i,u] of row.entries()){
      let before=i?u.gap:-u.left;
      if(i && total && u.word)
        before+=f.wordSpacing?wordExtra*u.expand/(maxGrow||1):wordExtra/words.length;
      if(i && total && u.letter) before+=(diff-wordExtra)/letters.length;
      if(i && diff<0 && capacity && (u.word || squeeze))
        before+=Math.max(-capacity,diff)*u.shrink/capacity;
      u.start=pos+before;
      u.end=u.start+u.width;
      u.a=u.offset;u.b=u.offset+u.text.length;
      pos=u.end;
    }
    if(pos-row.at(-1).right-terminal>limit+.02) over=true;
    rows.set(line,row);
  }
  return {text:f.text,size:f.size,rows,limit,depth,over};
}
