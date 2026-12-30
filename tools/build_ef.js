/* Builds an English File book from ef/src/<n>/*.txt into ef/<n>.js.   Usage: node tools/build_ef.js 200
   All text in the sources is newly written; nothing is copied from the book (only page numbers and short answer keys).
   lessons*.txt   # 1 | File title | fa          a File
                  ## A | Lesson title | fa | page (PDF page of the Student Book)
                  aims: a ; b    en: …   fa: …   (following lines without a prefix continue the field)
                  @ ex | page | title            step on a Student Book page      @w ex | page | title   step on a Workbook page
                  @o title                       own step (no page)               gr: eg1a   take en/fa/examples from that grammar lesson
                  x: en = fa   say: a, b   ctx: …   l: Speaker: en = fa   qi: …   ans: …
                  q: question ;; answer|other answer ;; why       q: question ;; opt / *right opt / opt ;; why
   grammar.txt teach.txt drills.txt   ## id | group | title | where    en: fa: x: qi: q:
   vocab.txt      = File 1 · A            then  word|pos|fa|ex|exfa|ipa|def|deffa|col|colfa|syn|ant|forms|fam
                  + word; word                   words that already have a card elsewhere (links)
   mocks.txt      ## m1 | title     --G min / --L min / --R min / --W min / --S min
                  @ part title   ctx: l: title: p: pfa:     [k] instructions   opts: A = text ; B = text    text: … [[1]]
                  q: as above (numbers are added)     W: prompt: model: note: minw: mins:   S: * p1|p2|p3 | name  topic: ask: card: follow: model: note: */
const fs=require('fs'),path=require('path'),n=+process.argv[2],root=path.join(__dirname,'..'),dir=path.join(root,'ef/src',String(n));
const err=[],bad=(...a)=>err.push(a.join(' '));
const files=re=>fs.readdirSync(dir).filter(f=>re.test(f)).sort();
const lines=f=>fs.readFileSync(path.join(dir,f),'utf8').split('\n');
const cells=s=>s.split('|').map(x=>x.trim());
const pair=(s,w)=>{const i=s.lastIndexOf(' = ');if(i<0){bad('no Persian:',w,s);return [s,'']}return [s.slice(0,i).trim(),s.slice(i+3).trim()]};
function Q(s,w){const p=s.split(';;').map(x=>x.trim());if(p.length<2){bad('bad q',w,s);return {q:s,a:'?'}}
  const r={q:p[0]};
  if(/(^|\s\/\s)\*/.test(p[1])){r.o=p[1].split(/\s\/\s/).map(x=>x.trim());const i=r.o.findIndex(x=>x[0]==='*');if(r.o.filter(x=>x[0]==='*').length!==1)bad('need one right option',w,s);
    r.o=r.o.map(x=>x.replace(/^\*/,''));if(new Set(r.o).size!==r.o.length)bad('same options',w,s);
    /* move the right answer to a steady but varied place */
    let h=0;for(const c of p[0])h=(h*31+c.charCodeAt(0))>>>0;const right=r.o.splice(i,1)[0],k=h%(r.o.length+1);r.o.splice(k,0,right);r.a=String.fromCharCode(65+k)}
  else r.a=p[1];
  if(p[2])r.why=p[2];return r}
const FIELD=/^(aims|en|fa|x|say|ctx|l|qi|q|ans|gr|title|p|pfa|opts|text|prompt|model|note|minw|mins|topic|ask|card|follow):\s?(.*)$/;
/* generic reader: calls head(line) for structure lines, stores fields on the current object */
function read(f,head){let cur=null,last=null;
  lines(f).forEach((ln,i)=>{const w=f+':'+(i+1);
    const h=head(ln,w);if(h){cur=h;last=null;return}
    const m=FIELD.exec(ln);if(!m){if(!cur||last==null){if(ln.trim())bad('stray line',w,ln);return}cur[last]+='\n'+ln;return}
    if(!cur){bad('no owner',w);return}const [,k,v]=m;last=null;
    if(k==='x'){(cur.x=cur.x||[]).push(pair(v,w))}
    else if(k==='l'){const c=v.indexOf(':');if(c<0)return bad('no speaker',w);const [e,p]=pair(v.slice(c+1).trim(),w);(cur.script=cur.script||[]).push([v.slice(0,c).trim(),e,p])}
    else if(k==='q'){(cur.q=cur.q||[]).push(Q(v,w))}
    else if(k==='say')cur.say=(cur.say||[]).concat(v.split(/[;,]\s*/).map(s=>s.trim()).filter(Boolean));
    else if(k==='aims')cur.aims=v.split(';').map(s=>s.trim());
    else if(k==='opts')cur.opts=v.split(';').map(s=>pair(s.trim(),w));
    else if(k==='p')(cur.text=cur.text||[]).push(v);
    else if(k==='ask')(cur.q=cur.q||[]).push(v);
    else if(k==='minw'||k==='mins')cur[k]=+v;
    else if(k==='gr')cur.gr=v;
    else if(k==='pfa')cur.pfa=cur.pfa?cur.pfa+'\n\n'+v:v;
    else{cur[k]=v;last=k}})}
const trim=o=>{for(const k in o)if(typeof o[k]==='string')o[k]=o[k].trim().replace(/\\n/g,'\n');return o};
const meta=JSON.parse(fs.readFileSync(path.join(dir,'book.json'),'utf8'));
/* units */
const units=[];let sec=null;
files(/^lessons.*\.txt$/).forEach(f=>read(f,(ln,w)=>{let m;
  if(m=/^# (.*)/.exec(ln)){const [k,t,fa]=cells(m[1]);units.push({n:+k,t,fa,skills:[]});return {}}
  if(m=/^## (.*)/.exec(ln)){const [k,t,fa,p]=cells(m[1]);sec={k,t:t,tfa:fa,p:+p,steps:[]};if(!p)bad('no page',w);units[units.length-1].skills.push(sec);return sec}
  if(m=/^@o (.*)/.exec(ln)){const s={id:'o'+(sec.steps.filter(x=>x.own).length+1),own:1,t:m[1].trim()};sec.steps.push(s);return s}
  if(m=/^@(w?) (.*)/.exec(ln)){const [ex,p,t]=cells(m[2]);if(!t||!+p)bad('bad step',w,ln);const s={ex,t};s[m[1]?'w':'p']=+p;s.id=(m[1]?'w':'b')+p+'_'+ex.replace(/[^\w]+/g,'');if(sec.steps.some(x=>x.id===s.id))bad('same step id',w,s.id);
    if(+p<1||+p>(m[1]?meta.wb.pages:meta.pdfPages))bad('page out of range',w);sec.steps.push(s);return s}
}));
const lesson=f=>{const L=[];files(f).forEach(f=>read(f,ln=>{const m=/^## (.*)/.exec(ln);if(!m)return;const [id,g,t,where]=cells(m[1]);const o={id,g,t,where};if(L.some(x=>x.id===id))bad('same id',id);L.push(o);return o}));L.forEach(o=>{trim(o);if(o.x){o.ex=o.x;delete o.x}});return L};
const grammar=lesson(/^grammar.*\.txt$/),teach=lesson(/^teach.*\.txt$/),drills=lesson(/^drills.*\.txt$/);
units.forEach(u=>u.skills.forEach(s=>{trim(s);s.steps.forEach(x=>{trim(x);const w=u.n+s.k+' '+x.t;
  if(x.gr&&!grammar.some(g=>g.id===x.gr))bad('no grammar',x.gr,w);
  if(!x.gr&&!x.en&&!x.fa&&!x.q&&!x.script)bad('empty step',w);
  if(!x.gr&&x.en&&!x.fa)bad('no fa',w);if(!x.own&&!x.ans&&!x.fa&&!x.gr)bad('no fa/ans',w)})}));
/* vocab */
const w=[],links=[],fa=[];let un='';
files(/^vocab.*\.txt$/).forEach(f=>lines(f).forEach((ln,i)=>{if(!ln.trim())return;if(ln.startsWith('= ')){un=ln.slice(2).trim();return}
  if(ln.startsWith('+ ')){ln.slice(2).split(';').map(s=>s.trim()).filter(Boolean).forEach(x=>links.push(un+'|'+x));return}
  const c=cells(ln);while(c.length<14)c.push('');if(c.length>14)bad('too many cells',f,i+1,c[0]);
  const [wd,pos,f1,ex,exfa,ipa,def,deffa,col,colfa,syn,ant,forms,fam]=c;
  if(!wd||!pos||!f1||!ex||!exfa||!ipa||!def||!deffa||!col||!colfa)bad('missing field',f,i+1,wd);
  if(!/^\/.*\/$/.test(ipa))bad('ipa',wd,ipa);if(col.split(';').length!==colfa.split(/[;؛]/).length)bad('col count',wd);
  if(w.some(l=>l.split('|')[0].toLowerCase()===wd.toLowerCase()))bad('same word',wd);
  w.push([wd,pos,f1,ex,ipa,def,syn,ant,col,fam,forms,'',un].join('|'));fa.push({def:deffa,ex:exfa,col:colfa.replace(/;/g,'؛')})}));
/* mocks */
const mocks=[];let mk=null,sk='',pt=null,num=0;
files(/^mocks.*\.txt$/).forEach(f=>read(f,(ln,wh)=>{let m;
  if(m=/^## (.*)/.exec(ln)){const [id,t]=cells(m[1]);mk={id,t};mocks.push(mk);return mk}
  if(m=/^--([GLRWS]) (\d+)/.exec(ln)){sk=m[1];num=0;mk[sk]={min:+m[2]};if('GLR'.includes(sk))mk[sk].parts=[];return {}}
  if(m=/^@ (.*)/.exec(ln)){if(sk==='W'){const k=mk.W.t1?'t2':'t1';return mk.W[k]={}}pt={t:m[1].trim(),g:[]};mk[sk].parts.push(pt);return pt}
  if(m=/^\[(\w+)\] (.*)/.exec(ln)){const g={k:m[1],ins:m[2],items:[]};pt.g.push(g);return g}
  if(m=/^\* (p\d) \| (.*)/.exec(ln))return mk.S[m[1]]={name:m[2]};
}));
mocks.forEach(m=>['G','L','R'].forEach(s=>{if(!m[s]){bad('mock part missing',m.id,s);return}let k=0;m[s].parts.forEach(p=>{trim(p);if(p.pfa){p.fa=p.pfa;delete p.pfa}
  p.g.forEach(g=>{trim(g);const gaps=(g.text||'').match(/\[\[#\]\]/g)||[];if(g.text&&gaps.length!==(g.q||[]).length)bad('gap count',m.id,s,g.ins);let j=k;
    if(g.text)g.text=g.text.replace(/\[\[#\]\]/g,()=>'[['+(++j)+']]');
    g.items=(g.q||[]).map(q=>({n:++k,...q}));delete g.q;
    if(g.k==='mc'&&g.items.some(i=>!i.o))bad('mc without options',m.id,s);if(g.k!=='mc'&&g.items.some(i=>i.o))bad('options in non-mc',m.id,s,g.ins);
    if(g.k==='match'&&g.items.some(i=>!g.opts.some(o=>o[0]===i.a)))bad('match answer',m.id,s);
    if(g.k==='tf'&&g.items.some(i=>!/^(TRUE|FALSE|NOT GIVEN)$/.test(i.a)))bad('tf answer',m.id,s);
    if(s==='L'&&g.k==='gap')g.items.forEach(i=>{const tx=p.script.map(l=>l[1]).join(' ').toLowerCase();if(!String(i.a).toLowerCase().split('|').some(a=>tx.includes(a.trim())))bad('answer not said',m.id,i.n,i.a)});
    if(s==='R'&&g.k==='gap')g.items.forEach(i=>{const tx=(p.text||[]).join(' ').toLowerCase();if(!String(i.a).toLowerCase().split('|').some(a=>tx.includes(a.trim())))bad('answer not in text',m.id,i.n,i.a)})})})}));
mocks.forEach(m=>{if(!m.W||!m.S)bad('mock W/S',m.id);else{Object.values(m.W).forEach(x=>typeof x==='object'&&trim(x));Object.values(m.S).forEach(x=>typeof x==='object'&&trim(x))}});
const B={n,series:'e',...meta,units,vocab:{desc:meta.vdesc,w:w.join('\n'),links:links.join('\n')},grammar,teach,drills,mocks};delete B.vdesc;
const FA={};fa.forEach((x,i)=>FA[n*1e6+i]=x);
/* words that already have a card, links that point nowhere */
{global.window=global;const base=f=>eval(fs.readFileSync(path.join(root,f),'utf8'));base('packs.js');base('cambridge.js');for(const d of ['cam','mind','ef'])for(const f of fs.readdirSync(path.join(root,d)))if(/^\d+\.js$/.test(f)&&!(d==='ef'&&+f.slice(0,3)>=n))base(d+'/'+f);
  const have=new Set(),key=x=>x.toLowerCase().split(' – ')[0].replace(/\s*\([^)]*\)/g,'').trim(),all=x=>String(x||'').trim().split('\n').forEach(l=>have.add(key(l.split('|')[0])));
  ENB_DATA.packs.forEach(p=>all(p.w));ENB_CAM.books.forEach(b=>all((b.vocab||{}).w));
  w.forEach(l=>{const x=l.split('|')[0];if(have.has(key(x)))bad('already has a card:',x)});const mine=new Set(w.map(l=>key(l.split('|')[0])));
  links.forEach(l=>{const x=key(l.split('|')[1]);if(!have.has(x)&&!mine.has(x))bad('link to nothing:',l)})}
fs.writeFileSync(path.join(root,'ef',n+'.js'),'/* generated by tools/build_ef.js from ef/src/'+n+' – edit the sources, not this file */\n(()=>{const B='+JSON.stringify(B)+';\nconst G=new Map(B.grammar.map(g=>[g.id,g]));B.units.forEach(u=>u.skills.forEach(s=>s.steps.forEach(x=>{const g=x.gr&&G.get(x.gr);if(g){x.en=x.en||g.en;x.fa=x.fa||g.fa;x.x=x.x||g.ex}})));\nENB_CAM.books.push(B);window.ENB_PACK_FA=Object.assign(window.ENB_PACK_FA||{},'+JSON.stringify(FA)+')})();\n');
const st=units.flatMap(u=>u.skills.flatMap(s=>s.steps));
console.log('sections',units.reduce((a,u)=>a+u.skills.length,0),'steps',st.length,'step q',st.reduce((a,x)=>a+(x.q||[]).length,0),'listenings',st.filter(x=>x.script).length,'words',w.length,'links',links.length,'grammar',grammar.length,'teach',teach.length,'drills',drills.length,'mocks',mocks.map(m=>['G','L','R'].map(s=>m[s]?m[s].parts.flatMap(p=>p.g.flatMap(g=>g.items)).length:0).join('+')).join(' '));
if(err.length){console.log('PROBLEMS '+err.length+'\n'+err.slice(0,80).join('\n'));process.exitCode=1}
