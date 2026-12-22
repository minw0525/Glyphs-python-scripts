function decodeBytes(data){
  const raw=atob(data), bytes=new Uint8Array(raw.length);
  for(let i=0;i<raw.length;i++) bytes[i]=raw.charCodeAt(i);
  return bytes;
}

function scriptOf(c){
  if(/\p{Script=Hangul}/u.test(c)) return 'Hang';
  if(/\p{Script=Latin}/u.test(c)) return 'Latn';
  if(/\p{Script=Han}/u.test(c)) return 'Hani';
  if(/[\p{Script=Katakana}\p{Script=Hiragana}]/u.test(c)) return 'Kana';
  if(/\p{Script=Greek}/u.test(c)) return 'Grek';
  if(/\p{Script=Cyrillic}/u.test(c)) return 'Cyrl';
  return '';
}

class PatchMismatch extends Error {}

// Shape in font units. The cached results never contain frame coordinates.
class ProofFont {
  constructor(hb,bytes,tags,legacyKern){
    this.hb=hb;
    const face=new hb.Face(new hb.Blob(bytes));
    this.em=face.upem;
    this.font=new hb.Font(face);
    this.buffer=new hb.Buffer();
    this.tags=tags;
    this.legacyKern=legacyKern;
    this.paths=new Map();
    this.patches=new Map();
    this.runs=new Map();
    this.cachedLength=0;
    this.segmenter=new Intl.Segmenter('ko',{granularity:'grapheme'});
  }
  sameMetrics(id,font,gid){
    return this.font.glyphHAdvance(id)===font.glyphHAdvance(gid) &&
           this.font.glyphVAdvance(id)===font.glyphVAdvance(gid) &&
           String(this.font.glyphVOrigin(id))===String(font.glyphVOrigin(gid));
  }
  patch({data,codes,variable}){
    const hb=this.hb,face=new hb.Face(new hb.Blob(decodeBytes(data)));
    if(face.upem!==this.em || !codes.length) return false;
    const font=new hb.Font(face), updates=new Map();
    for(const code of codes){
      const id=this.font.nominalGlyph(code),gid=font.nominalGlyph(code);
      if(!id || !gid || updates.has(id)) return false;
      if(variable) updates.set(id,{gid});
      else{
        if(!this.sameMetrics(id,font,gid)) return false;
        updates.set(id,{path:font.glyphToPath(gid),ink:font.glyphExtents(gid)});
      }
    }
    if(variable){
      this.patchFont=font;
      this.patches=updates;
      this.location=undefined;
    }else for(const [id,value] of updates) this.patches.set(id,value);
    return true;
  }
  patchAt(id){
    const patch=this.patches.get(id);
    // Only resolve visible outlines, once per glyph at the current frame's location.
    if(patch && this.patchFont && patch.location!==this.location){
      const {gid}=patch;
      if(!this.sameMetrics(id,this.patchFont,gid)) throw new PatchMismatch();
      patch.path=this.patchFont.glyphToPath(gid);
      patch.ink=this.patchFont.glyphExtents(gid);
      patch.location=this.location;
    }
    return patch;
  }
  configure(f,axes){
    const values=axes.map(a=>axisValue(f,a)), key=values.join(',');
    if(key!==this.location){
      const variations=axes.map((a,i)=>new this.hb.Variation(a.tag,values[i]));
      this.font.setVariations(variations);
      if(this.patchFont) this.patchFont.setVariations(variations);
      this.location=key;
      const {ascender,descender}=this.font.hExtents();
      this.baseline=(ascender+descender)/2;
      this.paths.clear();
      this.runs.clear();
      this.cachedLength=0;
    }
    const ot=Object.entries(f.ot).filter(([tag])=>tag==='kern' || this.tags.includes(tag));
    const style=JSON.stringify([f.language,ot]);
    if(this.style===style) return;
    this.style=style;
    this.language=f.language;
    this.useLegacy=this.legacyKern && f.ot.kern!==0;
    this.horizontal=ot.map(([tag,value])=>new this.hb.Feature(tag,value));
    const v=Object.fromEntries(ot);
    if(v.vrt2===1 || (v.vrt2===undefined && v.vert===undefined &&
       !this.tags.includes('vert') && this.tags.includes('vrt2'))){
      v.vert=0;
      v.vrt2=1;
    }
    this.vertical=Object.entries(v).map(([tag,value])=>new this.hb.Feature(tag,value));
  }
  shape(text,script,mode){
    const key=this.style+mode+script+text;
    const cached=this.runs.get(key);
    if(cached) return cached;
    const b=this.buffer, hb=this.hb, ttb=mode==='upright';
    b.reset();
    b.addText(text);
    b.setDirection(ttb?hb.Direction.TTB:hb.Direction.LTR);
    b.setLanguage(this.language);
    b.setScript(script);
    hb.shape(this.font,b,ttb?this.vertical:this.horizontal);
    const glyphs=b.getGlyphInfosAndPositions(), clusters=[];
    if(!ttb && this.useLegacy){
      // Split the adjustment across both advances, as in HarfBuzz's kern fallback.
      for(let i=1;i<glyphs.length;i++){
        const a=glyphs[i-1],z=glyphs[i];
        const value=this.legacyKern[a.codepoint*65536+z.codepoint];
        if(!value) continue;
        const left=value>>1,right=value-left;
        a.xAdvance+=left;
        z.xAdvance+=right;z.xOffset+=right;
        z.flags|=1;
      }
    }
    for(let i=0;i<glyphs.length;){
      const first=glyphs[i], start=first.cluster, parts=[];
      let x=0,y=0;
      do{
        const g=glyphs[i++];
        if(!g.codepoint) continue;
        parts.push({id:g.codepoint,x:x+g.xOffset,y:y-g.yOffset});
        x+=g.xAdvance;
        y-=g.yAdvance;
      }while(i<glyphs.length && (mode==='tcy' || glyphs[i].cluster===start));
      const source=text.slice(start,glyphs[i]?.cluster??text.length);
      const rotate=ttb && rotateIfUnchanged.test(source) &&
        first.codepoint===this.font.nominalGlyph(text.codePointAt(start));
      const advance=mode==='tcy'?1:(ttb?y:x)/this.em;
      const cluster={text:source,mode,parts,advance,rotate,unsafe:!!(first.flags&1),runWidth:x};
      // A ligature is indivisible for wrapping, but its letters remain editable.
      if(!ttb && mode!=='tcy' && source.length>1 && x>0){
        const splits=[...this.segmenter.segment(source)].slice(1);
        if(splits.length){
          const carets=this.font.getLigatureCarets(hb.Direction.LTR,first.codepoint);
          const valid=carets.length===splits.length && carets.every((c,j)=>
            c+first.xOffset>0 && c+first.xOffset<x && (!j || c>carets[j-1]));
          cluster.stops=splits.map(({index},j)=>({index,
            em:valid?(carets[j]+first.xOffset)/this.em:advance*(j+1)/(splits.length+1)}));
        }
      }
      clusters.push(cluster);
    }
    // Bound the cache even while a user is continuously replacing long paragraphs.
    if(text.length<=8192){
      if(this.cachedLength+text.length>32768 || this.runs.size>=1024){
        this.runs.clear();this.cachedLength=0;
      }
      this.cachedLength+=text.length;
      this.runs.set(key,clusters);
    }
    return clusters;
  }
  units(f,breaks){
    const v=f.direction==='vertical-rl', combined=v?ranges(f):[];
    const units=[];
    let mode='',script='',start=0,group=0;
    const flush=end=>{
      if(end<=start) return;
      const run=f.text.slice(start,end);
      if(mode==='hard' || mode==='tab'){
        const advance=mode==='tab'?8*(this.shape(' ','Latn','horizontal')[0]?.advance || .5):0;
        units.push({text:run,offset:start,advance,hard:mode==='hard',parts:[]});
      }else{
        const fallback=mode==='upright'?'Hang':'Latn';
        let offset=start;
        for(const cluster of this.shape(run,script||fallback,mode)){
          units.push({...cluster,offset});
          offset+=cluster.text.length;
        }
      }
      start=end;script='';
    };
    // The buffer's cluster indices and the editor both use UTF-16 offsets.
    for(const {segment:c,index:i} of this.segmenter.segment(f.text)){
      if(i<start) continue;
      if(combined[group]?.[0]===i){
        flush(i);
        mode='tcy';script=scriptOf(c);
        flush(combined[group++][1]);
        continue;
      }
      if(/[\r\n\t]/.test(c)){
        flush(i);mode=c==='\t'?'tab':'hard';flush(i+c.length);continue;
      }
      const next=!v?'horizontal':upright.test(String.fromCodePoint(c.codePointAt(0)))?'upright':'sideways';
      const writing=scriptOf(c);
      if(mode!==next || (writing && script && writing!==script) || breaks.has(i)) flush(i);
      mode=next;script=writing||script;
    }
    flush(f.text.length);
    return units;
  }
  punctuationBounds(u){
    const g=u.parts[0];
    if(!g) return;
    const patch=this.patchAt(g.id);
    const ink=patch?patch.ink:this.font.glyphExtents(g.id),em=this.em;
    if(!ink) return;
    if(u.mode==='upright' && !u.rotate){
      const top=g.y-ink.yBearing;
      return [top/em,(top-ink.height)/em];
    }
    const left=g.x+ink.xBearing+(u.mode==='upright'?em/2:0);
    return [left/em,(left+ink.width)/em];
  }
  path(id){
    const patch=this.patchAt(id);
    if(patch) return patch.path;
    if(!this.paths.has(id)){
      if(this.paths.size>=4096) this.paths.clear();
      this.paths.set(id,this.font.glyphToPath(id));
    }
    return this.paths.get(id);
  }
  render(copy,f,layout,index){
    const em=this.em,k=f.size/em,v=f.direction==='vertical-rl';
    const ids=[],transforms=[],paths=new Map(),prefix='f'+index+'g';
    for(const [line,row] of layout.rows){
      if(line*f.leading>=layout.depth) break;
      const cross=(line+.5)*f.leading/k;
      for(const u of row){
        if(!u.parts.length || u.start>layout.limit+f.size) continue;
        const inline=u.start/k;
        const cx=v?layout.depth/k-cross:inline,cy=v?inline:cross;
        for(const g of u.parts){
          if(!paths.has(g.id)) paths.set(g.id,this.path(g.id));
          if(!paths.get(g.id)) continue;
          ids.push(g.id);
          let x=cx+g.x,y=cy+g.y,transform='';
          if(u.mode==='horizontal') y+=this.baseline;
          else if(u.mode==='sideways'){
            x=cx-this.baseline-g.y;y=cy+g.x;transform=' rotate(90)';
          }else if(u.mode==='tcy'){
            const squeeze=Math.min(1,em/(u.runWidth||em));
            x=cx+(g.x-u.runWidth/2)*squeeze;y+=em/2+this.baseline;
            transform=' scale('+squeeze+' 1)';
          }else if(u.rotate){
            x=cx+em/2-g.y;y=cy+em/2+g.x;transform=' rotate(90)';
          }
          transforms.push('translate('+x+' '+y+')'+transform+' scale(1 -1)');
        }
      }
    }
    // Resizing and tracking usually move the same glyphs. Keep their SVG instances.
    const prev=copy.ink,scale='scale('+k+')';
    copy.ink={font:this,location:this.location,ids,transforms};
    if(prev && prev.font===this && prev.location===this.location &&
       ids.length===prev.ids.length && ids.every((id,i)=>id===prev.ids[i])){
      const group=copy.firstElementChild.lastElementChild;
      if(group.getAttribute('transform')!==scale) group.setAttribute('transform',scale);
      let node=group.firstElementChild;
      for(let i=0;i<ids.length;i++,node=node.nextElementSibling){
        if(transforms[i]!==prev.transforms[i]) node.setAttribute('transform',transforms[i]);
      }
      return;
    }
    const defs=[];
    for(const [id,d] of paths) if(d) defs.push('<path id="'+prefix+id+'" d="'+d+'"/>');
    const marks=ids.map((id,i)=>'<use href="#'+prefix+id+'" transform="'+transforms[i]+'"/>');
    copy.innerHTML='<svg class="ink" aria-hidden="true"><defs>'+defs.join('')+'</defs><g transform="'+scale+'">'+marks.join('')+'</g></svg>';
  }
}

