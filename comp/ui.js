/* Computer section: roadmap, lessons, quizzes, coding exercises, review, tests and a Python playground. See comp/README.md. */
(()=>{
const {$,esc,toast,D,LK,write,removeItem,speak,isOpen,getSet,saveSet,today,saveFile}=window.ENB;
/* C is the open page: "h" = the 8 steps, "e" = mistakes of all courses, or a course: p = step 1, db = databases (in step 3, link #database) */
const COURSES={
  p:{t:"گام ۱: برنامه‌نویسی + آمار",end:"گام ۱",files:["s1/u1","s1/u2","s1/u3","s1/u4","s1/u5","s1/u6","s1/u7","s1/u8","s1/u9","s1/u10","s1/u11"]},
  db:{t:"گام ۳: پایگاه داده",end:"پایگاه داده",files:["db/u1","db/u2","db/u3","db/u4","db/u5","db/u6","db/u7","db/u8","db/u9"]}};
let C="h",TABLES="";
const TABS=[["l","درس‌ها","📖"],["r","مرور","🔁"],["t","آزمون","🧪"],["p","کارگاه","💻"],["g","واژه‌ها","🔤"]];
const KIND={py:["پایتون","🐍"],st:["آمار","📊"],alg:["الگوریتم","🧩"],tool:["ابزار","🧰"],proj:["پروژه","🛠️"],test:["آزمون واحد","🧪"],exam:["آزمون جامع","🏁"],db:["پایگاه داده","🗄️"],ref:["راهنما","🧭"]};
const LAB={sql:"SQL",ra:"جبر رابطه‌ای",drc:"حساب دامنه‌ای",qbe:"QBE",fd:"نرمال‌سازی"};
const ROAD=[
["گام ۱: برنامه‌نویسی + آمار (باهم)",["پایتون از صفر: متغیر، شرط، حلقه، تابع، لیست، تاپل، ست، دیکشنری، فایل، مدیریت خطا، شیءگرایی، ماژول و محیط مجازی","دیباگ و تست‌نویسی","ساختمان داده، الگوریتم و Big O","Git، GitHub، لینوکس و خط فرمان","آمار و احتمال: میانگین، واریانس، انحراف معیار، توزیع‌ها، بیز","پروژه: برنامه‌ی مدیریت و تحلیل اطلاعات"]],
["گام ۲: ریاضی + مبانی کامپیوتر (باهم)",["جبر خطی: بردار، ماتریس، مقدار ویژه و بردار ویژه","مشتق، مشتق جزئی، Gradient Descent و بهینه‌سازی","سیستم‌عامل، شبکه، TCP/IP و HTTP"]],
["گام ۳: کار با داده",["@db پایگاه داده: SQL و طراحی دیتابیس","NumPy، Pandas، Matplotlib، Seaborn","تمیز کردن داده، EDA، ساخت ویژگی","ETL، Data Pipeline و آشنایی با Data Warehouse","پروژه: تحلیل یک داده‌ی واقعی"]],
["گام ۴: ماشین لرنینگ",["رگرسیون خطی و لجستیک، درخت تصمیم، Random Forest، XGBoost","KNN، Naive Bayes، SVM، K-Means، DBSCAN، PCA","سنجش مدل، Overfitting، Cross-validation، انتخاب ویژگی، تنظیم پارامتر","Data Leakage، داده‌ی نامتوازن، توضیح‌پذیری مدل","پروژه: سیستم پیش‌بینی با مقایسه‌ی چند مدل"]],
["گام ۵: دیپ لرنینگ",["شبکه‌ی عصبی، توابع فعال‌سازی، Loss، Backpropagation، بهینه‌سازها","PyTorch، CNN، آشنایی با RNN و LSTM","Attention و Transformer","پروژه: ساخت و آموزش یک مدل با PyTorch"]],
["گام ۶: مدل‌های زبانی + Backend (باهم)",["Tokenization، Embedding، پرامپت‌نویسی، LLM API","دیتابیس برداری، RAG، Agent و Tool Calling، ارزیابی","آشنایی با Fine-tuning و Quantization","FastAPI، REST، احراز هویت، اتصال به دیتابیس، معماری و کد تمیز، لاگ","امنیت برنامه‌های هوش مصنوعی","پروژه: دستیار هوشمند روی اسناد با RAG"]],
["گام ۷: کلاد، DevOps و MLOps",["یک پلتفرم اصلی، AWS یا Azure: سرور، ذخیره‌سازی، دیتابیس، شبکه، IAM و امنیت","Docker و CI/CD","MLflow، استقرار، نسخه‌بندی و مانیتورینگ مدل"]],
["گام ۸: پروژه‌ی نهایی",["یک برنامه‌ی هوش مصنوعی کامل با Backend و Docker، روی کلاد، با مستندات و مانیتورینگ"]],
["کنار همه‌ی گام‌ها",["آیلتس آکادمیک با هدف ۸، و خوندن متن‌های تخصصی انگلیسی","آلمانی: A1، A2، B1 و بعد B2","GitHub مرتب، رزومه، SOP، پیش‌نیاز دانشگاه‌های آلمان و بورسیه‌ها"]],
["تکمیلی، بعد از گام‌ها یا توی مستر",["Kubernetes، Terraform، سیستم‌ها و محاسبات توزیع‌شده، GPU، بهینه‌سازی Inference، Fine-tuning پیشرفته","ماشین لرنینگ، دیپ لرنینگ، NLP و MLOps پیشرفته","یادگیری تقویتی، سری زمانی، سیستم پیشنهاددهنده","روش تحقیق، مقاله‌خوانی و پروژه‌ی تحقیقاتی"]]];
const NAV={t:"l",l:null},fa=n=>Number(n).toLocaleString("fa-IR",{useGrouping:false}),DAY=864e5;
const isFa=s=>/[\u0600-\u06FF]/.test(String(s||"").replace(/`[^`]*`/g,""));
const dirOf=s=>isFa(s)?"rtl":"ltr";
const el=()=>$("k-main");
const ls=(k,d)=>{try{const v=localStorage.getItem(LK+k);return v==null?d:JSON.parse(v)}catch(e){return d}};
const lsSet=(k,v)=>{try{v==null?localStorage.removeItem(LK+k):localStorage.setItem(LK+k,JSON.stringify(v))}catch(e){toast("جا برای ذخیره نیست.")}};

/* ---------- lessons ---------- */
let UNITS=null,LES=new Map(),loading=null,loadErr="";
function parseLesson(txt){
  const nl=txt.indexOf("\n"),[id,k,t,en,min]=txt.slice(0,nl).split("|").map(s=>s.trim());
  const L={id,k,t,en,min:+min||30,body:"",sum:"",terms:[],q:[],code:[]};
  const secs=txt.slice(nl+1).split(/^@(?=(?:en|terms|quiz)\s*$|code |term |db )/m);L.body=secs[0];
  secs.slice(1).forEach(s=>{
    const n=s.indexOf("\n"),h=s.slice(0,n).trim(),b=s.slice(n+1);
    if(h==="en")L.sum=b.trim();
    else if(h==="terms")L.terms=b.trim().split("\n").map(x=>x.split("|").map(y=>y.trim()));
    else if(h==="quiz")b.split(/^\? /m).slice(1).forEach(x=>{const q={q:"",o:[],a:"",why:""};x.trim().split("\n").forEach((l,i)=>{if(!i)q.q=l;else if(/^[-*] /.test(l)){if(l[0]==="*")q.a=q.o.length;q.o.push(l.slice(2))}else if(l.startsWith("= "))q.a=l.slice(2);else if(l.startsWith("! "))q.why=l.slice(2)});L.q.push(q)});
    else{const sh=h.startsWith("term"),db=h.startsWith("db ")?h.split(" ")[1]:"",[cid,ct]=h.slice(db?4+db.length:5).split("|").map(y=>y.trim()),c={id:cid,t:ct,in:[],sh,db,opts:""};
      b.split(/^--- /m).forEach((p,i)=>{if(!i){c.d=p.trim();return}const m=p.indexOf("\n"),w=p.slice(0,m).trim();if(w.startsWith("start")&&w.includes("in="))c.in=w.split("in=")[1].split("|");else if(w.startsWith("start "))c.opts=w.slice(6);c[w.split(" ")[0]]=p.slice(m+1).replace(/\n+$/,"")});L.code.push(c)}
  });
  return L;
}
function load(){
  if(loading)return loading;loadErr="";
  const files=Object.keys(COURSES).flatMap(c=>COURSES[c].files.map(f=>[f,c]));
  return loading=Promise.all([["db/tables","" ]].concat(files).map(([f])=>fetch("comp/"+f+".txt").then(r=>{if(!r.ok)throw new Error(r.status);return r.text()}).then(t=>{if(t.startsWith("<"))throw new Error("offline");return t}))).then(all=>{
    TABLES=all.shift();
    UNITS=all.map((t,i)=>{const [n,ti,en]=t.slice(2,t.indexOf("\n")).split("|").map(s=>s.trim());const ls=t.split(/^@@ (?=\w+ \|)/m).slice(1).map(parseLesson);const c=files[i][1];ls.forEach(l=>{l.u=i;l.c=c;LES.set(l.id,l)});return{n,t:ti,en,ls,c}});
  }).catch(e=>{loading=null;loadErr="درس‌ها باز نشدند. اینترنت را بررسی کن و دوباره امتحان کن.";throw e});
}

/* ---------- saved progress: one record per lesson in D.c (synced like the rest) ---------- */
const rec=id=>D.c.find(x=>x.id==="ck-"+id)||null;
function upd(id,fn){let r=rec(id);if(!r){r={id:"ck-"+id,ref:"k-"+id};D.c.unshift(r)}fn(r);write("c",r);return r}
const done=id=>!!(rec(id)||{}).done;
const passed=(id,c)=>!!(((rec(id)||{}).ok||{})[c]);
const GAPS=[1,2,5,12,30,90],dayKey=n=>{const d=new Date(Date.now()+n*DAY),p=x=>String(x).padStart(2,"0");return d.getFullYear()+"-"+p(d.getMonth()+1)+"-"+p(d.getDate())};
function mark(id,i,ok){upd(id,r=>{r.qz=r.qz||{};const o=r.qz[i],b=ok?(o?Math.min(o.b+1,GAPS.length-1):1):0;r.qz[i]={b,d:dayKey(GAPS[b]),ok:ok?1:0}})}
/* mistakes: questions whose last answer was wrong and exercises whose last check failed; they leave the list once solved */
function wrongList(){const out=[];LES.forEach(L=>{const r=rec(L.id);if(!r)return;const q=L.q.map((x,i)=>i).filter(i=>{const z=(r.qz||{})[i];return z&&!z.ok}),c=L.code.filter(x=>(r.bad||{})[x.id]);if(q.length||c.length)out.push({L,q,c})});return out}
const wrongN=()=>wrongList().reduce((s,x)=>s+x.q.length+x.c.length,0);
function setBad(L,cid,on){if(L.k==="test"||L.k==="exam"||!!(((rec(L.id)||{}).bad||{})[cid])===on)return;upd(L.id,r=>{r.bad=r.bad||{};if(on)r.bad[cid]=today();else delete r.bad[cid]})}
function dueList(){const out=[],t=today();D.c.forEach(r=>{if(!String(r.id).startsWith("ck-")||!r.qz)return;const L=LES.get(r.id.slice(3));if(!L||L.c!==C)return;for(const i in r.qz)if(L.q[i]&&r.qz[i].d<=t)out.push({id:L.id,i:+i,d:r.qz[i].d,b:r.qz[i].b})});return out.sort((a,b)=>a.d<b.d?-1:a.d>b.d?1:a.b-b.b)}
function autoDone(L){const r=rec(L.id)||{};if(r.done||L.k==="test"||L.k==="exam")return;if(L.q.every((q,i)=>(r.qz||{})[i])&&L.code.every(c=>(r.ok||{})[c.id])){upd(L.id,x=>x.done=today());toast("آفرین! این درس کامل شد ✓")}}

/* ---------- text rendering ---------- */
const KW=new Set("False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield".split(" "));
const BI=new Set("print input len range int float str bool list dict set tuple sum min max sorted enumerate zip abs round type open any all map isinstance issubclass super property next repr reversed filter".split(" "));
function hl(code){return code.replace(/(#[^\n]*)|((?:\b[fFrRbB]{1,2})?(?:"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'))|(@?[A-Za-z_]\w*)|(\d[\d_]*\.?\d*)|([\s\S])/g,(m,c,s,w,n)=>c?'<i class="hc">'+esc(c)+'</i>':s?'<i class="hs">'+esc(s)+'</i>':w?(KW.has(w)?'<i class="hk">'+w+'</i>':BI.has(w)?'<i class="hb">'+w+'</i>':w[0]==="@"?'<i class="hk">'+w+'</i>':esc(w)):n?'<i class="hn">'+n+'</i>':esc(m))}
const SK=new Set("select from where and or not in is null like between exists all any distinct order by asc desc group having union intersect except insert into values update set delete create table view index drop alter add column rename to primary key foreign references unique check default on cascade restrict begin transaction commit rollback savepoint release join inner left right full outer cross natural using as case when then else end with recursive over partition rows range preceding following current row unbounded limit offset grant revoke public option explain query plan database authorization modify type start if constraint deferrable".split(" "));
const SB=new Set("integer int smallint text char varchar real decimal numeric date time boolean count sum avg min max upper lower length substr round coalesce row_number rank dense_rank ntile lag lead first_value last_value abs cast".split(" "));
function hlq(code){return code.replace(/(--(?!>)[^\n]*)|('(?:[^'\n])*'|"[^"\n]*")|([A-Za-z_][\w.]*)|(\d+\.?\d*)|([\s\S])/g,(m,c,s,w,n)=>c?'<i class="hc">'+esc(c)+'</i>':s?'<i class="hs">'+esc(s)+'</i>':w?(SK.has(w.toLowerCase())?'<i class="hk">'+w+'</i>':SB.has(w.toLowerCase())?'<i class="hb">'+w+'</i>':esc(w)):n?'<i class="hn">'+n+'</i>':/[σπρ∪∩−×⋈⋉÷←∧∨¬∃∀∈→]/.test(m)?'<i class="hk">'+m+'</i>':esc(m))}
const paint=(code,db)=>!db?hl(code):db==="sql"||db==="ra"||db==="drc"?hlq(code):esc(code);
/* text from the database lab: "| a | b |" lines become real tables */
function tables(out){
  let h="",rows=[],cap="";const flush=()=>{if(!rows.length)return;h+='<div class="kdt"><table>'+(cap?'<caption>'+esc(cap)+'</caption>':'')+rows.map((r,i)=>'<tr>'+r.map(c=>i?'<td'+(c==="NULL"?' class="nul"':'')+'>'+esc(c)+'</td>':'<th>'+esc(c)+'</th>').join("")+'</tr>').join("")+'</table></div>';rows=[];cap=""};
  out.split("\n").forEach(l=>{let m;if(/^\|.*\|$/.test(l))rows.push(l.slice(2,-2).split(" | "));else if(m=/^\[(.+)\]$/.exec(l)){flush();cap=m[1]}else if(m=/^\((\d+) rows?\)$/.exec(l)){flush();h+='<small>'+fa(m[1])+' سطر</small>'}else{flush();if(l.trim())h+='<pre dir="ltr">'+esc(l)+'</pre>'}});flush();return h;
}
const outHTML=(o,db)=>'<div class="kout"><small>'+(db?'نتیجه':'خروجی')+'</small>'+(db?tables(o):'<pre dir="ltr">'+esc(o)+'</pre>')+'</div>';
/* ```dia caption | width height: "n id shape x y label" and "e a b style label"; shapes: rect weak oval multi derived dia assoc box none, styles: - = . > ( */
function diagram(info,code){
  const [cap,size]=info.split("|"),[W,H]=size.trim().split(/\s+/).map(Number),N={};let sh="",ed="";
  code.split("\n").forEach(l=>{const a=l.trim().split(/\s+/);if(a[0]==="n"){const t=a.slice(5).join(" ").replace(/_/g," ");N[a[1]]={s:a[2],x:+a[3],y:+a[4],t,w:Math.max(a[2]==="dia"||a[2]==="assoc"?46:34,[...t].length*4.1+(a[2]==="dia"||a[2]==="assoc"?20:12)),h:a[2]==="dia"||a[2]==="assoc"?25:16}}});
  const edge=(p,q)=>{const dx=q.x-p.x,dy=q.y-p.y;if(p.s==="none"&&!p.t||!dx&&!dy)return[p.x,p.y];const k=p.s==="dia"?1/(Math.abs(dx)/p.w+Math.abs(dy)/p.h):p.s==="oval"||p.s==="multi"||p.s==="derived"?1/Math.hypot(dx/p.w,dy/p.h):Math.min(dx?p.w/Math.abs(dx):9e9,dy?p.h/Math.abs(dy):9e9);return[p.x+dx*k,p.y+dy*k]};
  code.split("\n").forEach(l=>{const a=l.trim().split(/\s+/);if(a[0]!=="e")return;const p=N[a[1]],q=N[a[2]],s=a[3]||"-",t=a.slice(4).join(" ").replace(/_/g," ");let [x1,y1]=edge(p,q),[x2,y2]=edge(q,p);const n=Math.hypot(x2-x1,y2-y1)||1,ux=(x2-x1)/n,uy=(y2-y1)/n;
    if(s==="="){[-2,2].forEach(d=>ed+='<line class="ed" x1="'+(x1-uy*d)+'" y1="'+(y1+ux*d)+'" x2="'+(x2-uy*d)+'" y2="'+(y2+ux*d)+'"/>')}
    else ed+='<line class="ed'+(s==="."?' da':'')+'" x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'"/>';
    if(s===">")ed+='<path class="ed" d="M'+(x2-ux*8-uy*4.5)+' '+(y2-uy*8+ux*4.5)+'L'+x2+' '+y2+'L'+(x2-ux*8+uy*4.5)+' '+(y2-uy*8-ux*4.5)+'"/>';
    if(s==="(")ed+='<circle class="sh" style="fill:var(--card)" cx="'+(x2-ux*6)+'" cy="'+(y2-uy*6)+'" r="5"/>';
    if(t)ed+='<text class="lb" text-anchor="middle" x="'+((x1+x2)/2-uy*(Math.abs(ux)>.5?11:6+[...t].length*3.2))+'" y="'+((y1+y2)/2+(Math.abs(ux)>.5?-6:4))+'">'+esc(t)+'</text>'});
  for(const k in N){const {s,x,y,t,w,h}=N[k],r=(d,c)=>'<rect class="sh '+(c||"")+'" rx="3" x="'+(x-w+d)+'" y="'+(y-h+d)+'" width="'+(2*w-2*d)+'" height="'+(2*h-2*d)+'"/>',o=(d,c)=>'<ellipse class="sh '+(c||"")+'" cx="'+x+'" cy="'+y+'" rx="'+(w-d)+'" ry="'+(h-d)+'"/>',di='<path class="sh" d="M'+(x-w)+' '+y+'L'+x+' '+(y-h)+'L'+(x+w)+' '+y+'L'+x+' '+(y+h)+'Z"/>';
    sh+=(s==="rect"?r(0,"fl"):s==="box"?r(0):s==="weak"?r(-3)+r(0,"fl"):s==="oval"?o(0):s==="multi"?o(-3)+o(0):s==="derived"?o(0,"da"):s==="dia"?di:s==="assoc"?r(0,"fl")+di:"")+'<text text-anchor="middle" x="'+x+'" y="'+(y+4.5)+'">'+esc(t.replace(/^\*/,""))+'</text>'+(t[0]==="*"?'<line class="ed" x1="'+(x-[...t].length*3.4)+'" x2="'+(x+[...t].length*3.4)+'" y1="'+(y+8)+'" y2="'+(y+8)+'"/>':"")}
  return '<figure class="kfig kdg"><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+esc(cap.trim())+'">'+ed+sh+'</svg><figcaption>'+esc(cap.trim())+'</figcaption></figure>';
}
function inl(s){return String(s).split(/(`[^`]+`)/).map(p=>p.length>2&&p[0]==="`"?'<code dir="ltr">'+esc(p.slice(1,-1))+'</code>':esc(p).replace(/\*\*(.+?)\*\*/g,"<b>$1</b>")).join("").replace(/\*\*(.+?)\*\*/g,"<b>$1</b>")}
let EX=[];
function fence(info,code){
  const k=info.split(" ")[0],rest=info.slice(k.length).trim();
  if(k==="py"){const n=EX.length,ins=(info.match(/in=(.*)/)||[])[1];EX.push({code,in:ins?ins.split("|"):[]});
    return '<div class="kx" id="kx-'+n+'"><pre class="kcode" dir="ltr">'+hl(code)+'</pre>@OUT@<div class="kbar"><button data-ka="xrun" data-v="'+n+'">▶ اجرا</button><button data-ka="xedit" data-v="'+n+'">✏️ تغییر</button></div><div class="kres"></div></div>'}
  if(k==="sh"){const ls=code.split("\n"),setup=ls.filter(l=>l.startsWith("% ")).map(l=>l.slice(2)),n=EX.push({setup,code:"",in:[]})-1;
    return '<div class="kx"><pre class="kcode ksh" dir="ltr">'+(setup.length?'<i class="hc"># already done:\n'+setup.map(x=>"#   "+esc(x)).join("\n")+'</i>\n':'')+ls.filter(l=>!l.startsWith("% ")).map(l=>l.startsWith("$ ")?'<i class="hk">$</i> <b>'+esc(l.slice(2))+'</b>':esc(l)).join("\n")+'</pre><div class="kbar"><button data-ka="shtry" data-v="'+n+'">⌨️ خودت امتحان کن</button></div></div>'}
  if(LAB[k]){const n=EX.push({code,in:[],db:k,opts:rest.replace("err","").trim()})-1;
    return '<div class="kx" id="kx-'+n+'"><pre class="kcode" dir="ltr">'+paint(code,k)+'</pre>@OUT@<div class="kbar"><button data-ka="xrun" data-v="'+n+'">▶ اجرا</button><button data-ka="xedit" data-v="'+n+'">✏️ تغییر</button></div><div class="kres"></div></div>'}
  if(k==="dia")return diagram(rest,code);
  if(k==="code")return '<pre class="kcode kplain" dir="ltr">'+hlq(code)+'</pre>';
  if(k==="math")return '<div class="kmath" dir="ltr">'+esc(code).replace(/\n/g,"<br>")+'</div>';
  if(k==="bars"){const r=code.split("\n").map(l=>l.split("=")),m=Math.max(...r.map(x=>+x[1]));return '<figure class="kfig"><figcaption>'+esc(rest)+'</figcaption><div dir="ltr">'+r.map(([a,v])=>'<div class="khb" title="'+esc(a)+': '+v+'"><span>'+esc(a)+'</span><b><i style="width:'+(+v/m*100).toFixed(1)+'%"></i></b><em>'+v+'</em></div>').join("")+'</div></figure>'}
  if(k==="scatter"){const p=code.split("\n").map(l=>l.split(",").map(Number)),mx=Math.max(...p.map(a=>a[0]))+1,my=Math.ceil(Math.max(...p.map(a=>a[1]))/5)*5,X=x=>30+x/mx*280,Y=y=>170-y/my*150;let g="";for(let y=0;y<=my;y+=5)g+='<line x1="30" x2="310" y1="'+Y(y)+'" y2="'+Y(y)+'" class="kgrid"/><text x="24" y="'+(Y(y)+3)+'" text-anchor="end">'+y+'</text>';for(let x=0;x<=mx;x++)g+='<text x="'+X(x)+'" y="184" text-anchor="middle">'+x+'</text>';
    return '<figure class="kfig"><figcaption>'+esc(rest)+'</figcaption><svg viewBox="0 0 320 190" role="img" aria-label="'+esc(rest)+'">'+g+p.map(([x,y])=>'<circle cx="'+X(x)+'" cy="'+Y(y)+'" r="5"><title>'+x+', '+y+'</title></circle>').join("")+'</svg></figure>'}
  return '<pre class="kcode kplain" dir="ltr">'+esc(code)+'</pre>';
}
function bell(info){
  const [nums,cap]=info.replace(/^normal /,"").split("|"),[m,s,a,b]=nums.trim().split(/\s+/).map(Number),X=v=>20+(v-(m-3.6*s))/(7.2*s)*280,Y=z=>130-Math.exp(-z*z/2)*110,pts=(p,q)=>{const o=[];for(let i=0;i<=60;i++){const v=p+(q-p)*i/60;o.push(X(v).toFixed(1)+","+Y((v-m)/s).toFixed(1))}return o};
  let t="";for(let i=-3;i<=3;i++)t+='<text x="'+X(m+i*s)+'" y="146" text-anchor="middle">'+(m+i*s)+'</text>';
  return '<figure class="kfig"><svg viewBox="0 0 320 152" role="img" aria-label="'+esc(cap||"")+'"><polygon class="kshade" points="'+X(a)+',130 '+pts(a,b).join(" ")+' '+X(b)+',130"/><polyline class="kline" points="'+pts(m-3.6*s,m+3.6*s).join(" ")+'"/><line x1="20" x2="300" y1="130" y2="130" class="kgrid"/>'+t+'</svg><figcaption>'+esc((cap||"").trim())+'</figcaption></figure>';
}
function text(src){
  const hold=[],put=h=>"\n\u0001"+(hold.push(h)-1)+"\u0001\n";
  let s=src.replace(/^```((?:py|sql|ra|drc|qbe|fd)(?: [^\n]*)?)\n([\s\S]*?)\n```(?:\n```out\n([\s\S]*?)\n```)?/gm,(m,i,c,o)=>put(fence(i,c).replace("@OUT@",()=>o!=null?outHTML(o,!i.startsWith("py")):"")))
    .replace(/^```(normal [^\n]*)\n([\s\S]*?)```/gm,(m,i)=>put(bell(i)))
    .replace(/^```([^\n]*)\n([\s\S]*?)\n```/gm,(m,i,c)=>put(fence(i,c)));
  s=s.replace(/^:::(tip|warn) ?([^\n]*)\n([\s\S]*?)\n:::/gm,(m,k,t,b)=>put('<div class="knote '+k+'"><b>'+(k==="tip"?"💡 ":"⚠️ ")+inl(t)+'</b>'+blocks(b,hold)+'</div>'));
  return blocks(s,hold);
}
function blocks(s,hold){
  let h="",buf=[],mode="";
  const flush=()=>{if(!buf.length)return;
    if(mode==="ul")h+='<ul>'+buf.map(x=>'<li>'+inl(x)+'</li>').join("")+'</ul>';
    else if(mode==="tb")h+='<div class="ktb"><table class="ctab">'+buf.map((r,i)=>'<tr>'+r.map(c=>{const g=i?"td":"th";return '<'+g+' dir="'+(isFa(c)?"rtl":"ltr")+'">'+inl(c)+'</'+g+'>'}).join("")+'</tr>').join("")+'</table></div>';
    else h+='<p>'+buf.map(inl).join("<br>")+'</p>';buf=[]};
  s.split("\n").forEach(l=>{let m;
    if(m=/^\u0001(\d+)\u0001$/.exec(l)){flush();mode="";h+=hold[+m[1]]}
    else if(!l.trim()){flush();mode=""}
    else if(l.startsWith("# ")){flush();mode="";h+='<h4>'+inl(l.slice(2))+'</h4>'}
    else if(l.startsWith("- ")){if(mode!=="ul")flush();mode="ul";buf.push(l.slice(2))}
    else if(/^\|.*\|$/.test(l)){if(mode!=="tb")flush();mode="tb";buf.push(l.slice(1,-1).split("|").map(c=>c.trim()))}
    else{if(mode!=="p")flush();mode="p";buf.push(l)}
  });flush();return h;
}

/* ---------- Python ---------- */
const PY={w:null,ready:false,job:null,n:0};
const LIMIT=45000;
function pyStart(){
  if(PY.w)return;PY.ready=false;PY.w=new Worker("comp/py-worker.js");
  PY.w.onmessage=e=>{const m=e.data,j=PY.job;
    if(m.ready){PY.ready=true;lsSet("k-py",1);return}
    if(m.fail){pyKill();if(j){PY.job=null;j.end({fail:"پایتون باز نشد. بار اول اینترنت لازم است؛ بعد از آن آفلاین هم کار می‌کند."})}return}
    if(!j||m.id!==j.id)return;
    if(m.start){j.say("در حال اجرا…");j.tm=setTimeout(()=>pyStop("بیشتر از "+fa(LIMIT/1000)+" ثانیه طول کشید و متوقف شد. شاید حلقه‌ی بی‌نهایت داری: چیزی در شرط حلقه باید در هر دور عوض شود."),LIMIT)}
    if(m.res){clearTimeout(j.tm);PY.job=null;j.end(m.res)}
  };
  PY.w.onerror=e=>{e.preventDefault&&e.preventDefault();const j=PY.job;pyKill();PY.job=null;if(j){clearTimeout(j.tm);j.end({fail:"پایتون باز نشد. اینترنت را بررسی کن و دوباره بزن. اگر باز نشد، مرورگرت را به‌روز کن."})}};
}
function pyKill(){if(PY.w)PY.w.terminate();PY.w=null;PY.ready=false}
function pyStop(msg){const j=PY.job;pyKill();PY.job=null;if(j){clearTimeout(j.tm);j.end({fail:msg||"متوقف شد."})}}
function pyRun(p,say){
  if(PY.job){toast("یک برنامه در حال اجراست.");return Promise.resolve(null)}
  return new Promise(res=>{PY.job={id:++PY.n,say,end:res};pyStart();say(PY.ready?"در حال اجرا…":ls("k-py",0)?"پایتون دارد آماده می‌شود…":"بار اول پایتون دانلود می‌شود (حدود ۱۲ مگابایت، فقط یک بار)…");PY.w.postMessage(Object.assign({id:PY.job.id},p))});
}
const ERR={SyntaxError:"ساختار جمله غلط است. معمولاً یک پرانتز، کوتیشن یا دونقطه جا مانده. خط قبل را هم نگاه کن.",IndentationError:"فاصله‌ی اول خط‌ها به هم خورده. داخل هر بلوک دقیقاً ۴ فاصله بگذار.",NameError:"این اسم تعریف نشده. املا، حروف بزرگ و کوچک، یا کوتیشن جامانده را بررسی کن.",UnboundLocalError:"داخل تابع، متغیر را قبل از مقدار دادن استفاده کرده‌ای.",TypeError:"نوع مقدارها به هم نمی‌خورند (مثل متن + عدد)، یا تعداد ورودی تابع درست نیست.",ValueError:"نوع درست است ولی خود مقدار قابل قبول نیست، مثل تبدیل متن غیرعددی به عدد.",IndexError:"شماره‌ای بیرون از لیست خواسته‌ای. یادت باشد شماره‌ها از صفرند و آخرینش یکی کمتر از طول است.",KeyError:"این کلید در دیکشنری نیست. از get یا in استفاده کن.",AttributeError:"این مقدار چنین متد یا ویژگی‌ای ندارد. خیلی وقت‌ها یعنی متغیر None شده.",ZeroDivisionError:"تقسیم بر صفر. قبل از تقسیم بررسی کن.",RecursionError:"تابع بی‌پایان خودش را صدا زده. حالت پایه را بررسی کن.",ModuleNotFoundError:"این ماژول اینجا نیست. در دفتر فقط کتابخانه‌ی استاندارد پایتون هست.",FileNotFoundError:"این فایل وجود ندارد. اسمش را بررسی کن یا اول آن را بساز.",AssertionError:"شرط assert درست نبود.",TooMuch:"خروجی خیلی زیاد شد و متوقف شد. شاید حلقه‌ی بی‌نهایت داری.",MemoryError:"حافظه کم آمد؛ داده‌ی کوچک‌تری امتحان کن."};
function showRes(box,r){
  if(!r)return;let h="";
  if(r.out)h+=outHTML(r.out,r.db);
  if(r.fail)h+='<div class="fb bad">'+esc(r.fail)+'</div>';
  if(r.err&&r.db){const [a,...b]=r.err.msg.split("\n");h+='<div class="fb bad">'+(b.length?'<code dir="ltr">'+esc(a)+'</code><div>'+esc(b.join(" "))+'</div>':esc(a))+'</div>'}
  else if(r.err){const e=r.err,k=e.base.find(x=>ERR[x]);h+='<div class="fb bad">'+(e.msg==="ENB_NO_INPUT"?'برنامه بیشتر از خط‌هایی که در کادر «ورودی‌ها» نوشته‌ای input خواست. هر جواب را در یک خط بنویس.':(e.line?'<b>خط '+fa(e.line)+'</b> · ':'')+'<code dir="ltr">'+esc(e.type+(e.msg&&e.type!=="TooMuch"?": "+e.msg:""))+'</code>'+(k?'<div>'+ERR[k]+'</div>':''))+'</div>'}
  if(r.check===true)h+='<div class="fb ok">✓ درست است! آفرین.</div>';
  else if(typeof r.check==="string")h+='<div class="fb bad" style="white-space:pre-wrap">✗ '+esc(r.check)+'</div>';
  if(!h)h='<div class="hint">اجرا شد، ولی چیزی چاپ نکرد. برای دیدن مقدارها print بنویس.</div>';
  box.innerHTML=h;
}
const busy=(box,msg)=>{box.innerHTML='<div class="kwait"><span class="kspin"></span>'+esc(msg)+' <button class="btn alt sm" data-ka="stop">⏹ توقف</button></div>'};
const KEYS=["⇥",":","(",")","[","]","{","}",'"',"'","=","_","#","<",">","+","-","*","/","%",".",","];
const DKEYS={sql:["'","(",")",",","*","=","<",">","%","_",".",";","--"],ra:["σ","π","ρ","[","]","(",")","⋈","⋉","×","÷","∪","∩","−","←","∧","∨","¬","≥","≤","≠","'"],drc:["{","}","<",">","|","∃","∀","∈","∧","∨","¬","→","(",")","≥","≤","≠","'",","],qbe:["|","P.","I.","D.","U.","'",">=","<=",">","<","¬"],fd:["->",",","(",")","split ","closure "]};
const peek=()=>'<details class="adv"><summary>🗄️ جدول‌های نمونه</summary><div class="ktbls">'+tables(TABLES)+'</div></details>';
function editor(id,code,ins,btns,db,opts){
  const need=!db&&(ins.length||/\binput\s*\(/.test(code));
  return '<div class="ked" data-ed="'+id+'"'+(db?' data-db="'+db+'" data-opts="'+esc(opts||"")+'"':'')+'><div class="kkeys" dir="ltr">'+(DKEYS[db]||KEYS).map(k=>'<button type="button" tabindex="-1" data-kk="'+esc(k)+'">'+esc(k)+'</button>').join("")+'</div><textarea class="kta" dir="ltr" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" wrap="off" aria-label="'+(db?LAB[db]:'کد پایتون')+'">'+esc(code)+'</textarea>'+
    '<div class="kin'+(need?'':' hide')+'"><label>ورودی‌ها (هر خط یک جواب برای input)</label><textarea class="kins" dir="auto" rows="2">'+esc(ins.join("\n"))+'</textarea></div><div class="kbar">'+btns+'</div><div class="kres"></div>'+(db&&db!=="fd"&&!/blank/.test(opts||"")?peek():'')+'</div>';
}
const jobOf=(e,c)=>e.dataset.db?{db:e.dataset.db,opts:e.dataset.opts,code:codeOf(e),...(c?{sol:c.sol,test:c.test||""}:{})}:{code:codeOf(e),inputs:c?c.in:insOf(e),...(c?{test:c.test}:{})};
const edOf=b=>b.closest(".ked"),codeOf=e=>e.querySelector(".kta").value.replace(/\u00a0/g," ").replace(/[“”]/g,'"').replace(/[‘’]/g,"'");
const insOf=e=>{const v=e.querySelector(".kins").value;return v===""?[]:v.replace(/\n$/,"").split("\n")};
function ins(ta,s){ta.focus();let ok=false;try{ok=document.execCommand("insertText",false,s)}catch(e){}if(!ok){ta.setRangeText(s,ta.selectionStart,ta.selectionEnd,"end");ta.dispatchEvent(new Event("input",{bubbles:true}))}}
function newline(ta){const up=ta.value.slice(0,ta.selectionStart),line=up.slice(up.lastIndexOf("\n")+1);ins(ta,"\n"+line.match(/^ */)[0]+(/:\s*(#.*)?$/.test(line)?"    ":""))}
function size(){document.querySelectorAll("#k-main .kta").forEach(t=>{t.style.height="auto";t.style.height=Math.max(96,t.scrollHeight+4)+"px"})}

/* ---------- practice terminal: comp/shell.py replays the whole list of commands every time ---------- */
const TM={}; /* key -> {lines, log, prompt} */
const TKEYS=["|",">","~","/","-",'"',".","*","$","_"];
function screen(key){const s=TM[key];if(!s)return "";const cut=s.log.map(x=>x[2]).lastIndexOf("\f");return s.log.slice(cut+1).map(([p,c,o])=>'<b class="hk">'+esc(p)+'</b> '+esc(c)+"\n"+esc(o)+(o&&!o.endsWith("\n")?"\n":"")).join("")}
function terminal(key){const s=TM[key];
  return '<div class="ktm" data-tm="'+esc(key)+'"><div class="kscr" dir="ltr"><pre>'+screen(key)+'</pre><div class="ktl"><b class="hk">'+esc(s?s.prompt:"~ $")+'</b><input class="ktin" dir="ltr" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="go" aria-label="دستور"></div></div><div class="kkeys" dir="ltr"><button type="button" tabindex="-1" data-tk="up" aria-label="دستور قبلی">↑</button>'+TKEYS.map(k=>'<button type="button" tabindex="-1" data-tk="'+esc(k)+'">'+esc(k)+'</button>').join("")+'</div><div class="kbar"><button class="main" data-ka="tmgo">↵ اجرا</button><button data-ka="tmundo">↶ حذف دستور آخر</button><button data-ka="tmclear">↺ از نو</button></div><div class="kres"></div></div>';
}
const tmTask=key=>{const [a,b]=key.split("/");if(a==="ex")return{setup:EX[+b].setup,test:""};if(a==="free")return{setup:[],test:""};const c=LES.get(a).code.find(x=>x.id===b);return{setup:(c.setup||"").split("\n").filter(Boolean),test:c.test}};
async function tmRun(t,lines){
  const key=t.dataset.tm,box=t.querySelector(".kres"),inp=t.querySelector(".ktin"),k=tmTask(key);
  const r=await pyRun({term:lines,setup:k.setup,test:k.test},m=>{if(!PY.ready)busy(box,m)});if(!r)return;
  if(r.fail||!r.log){box.innerHTML='<div class="fb bad">'+esc(r.fail||"ترمینال باز نشد. دوباره امتحان کن.")+'</div>';return}
  TM[key]={lines,log:r.log,prompt:r.prompt};inp.value="";t.hi=null;box.innerHTML="";
  t.querySelector("pre").innerHTML=screen(key);t.querySelector(".ktl b").textContent=r.prompt;const s=t.querySelector(".kscr");s.scrollTop=s.scrollHeight;
  if(r.done){box.innerHTML='<div class="fb ok">✓ انجام شد! آفرین.</div>';const [id,cid]=key.split("/");passCode(LES.get(id),cid,lines.join("\n"),t)}
}
function passCode(L,cid,code,e){
  if(L.k==="test"||L.k==="exam"){const s=ls(TK(L.id),null);if(s&&!s.end){s.c[cid]=1;s.src=s.src||{};s.src[cid]=code;lsSet(TK(L.id),s)}}else if(!passed(L.id,cid)){upd(L.id,x=>{x.ok=x.ok||{};x.ok[cid]=1});autoDone(L)}
  const h=e.closest(".kc").querySelector("h3");if(!h.textContent.startsWith("✅"))h.textContent="✅ "+h.textContent;
}
function tmKey(t,k){const i=t.querySelector(".ktin");if(k!=="up"){ins(i,k);return}const L=(TM[t.dataset.tm]||{lines:[]}).lines;if(!L.length)return;t.hi=Math.max(0,(t.hi==null?L.length:t.hi)-1);i.value=L[t.hi];i.focus()}

/* ---------- quiz ---------- */
const hash=s=>{let h=7;for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return h};
function order(q,salt){const a=q.o.map((x,i)=>i);let h=hash(q.q+(salt||""));for(let i=a.length-1;i>0;i--){h=(h*1103515245+12345)>>>0;const j=(h>>>8)%(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
const lat=s=>String(s).replace(/[۰-۹]/g,d=>d.charCodeAt(0)-1776).replace(/[٠-٩]/g,d=>d.charCodeAt(0)-1632).replace(/٫/g,".").replace(/[−–]/g,"-").replace(/[٪]/g,"%").trim();
function num(s){s=s.replace(/\s/g,"");let m;if(m=/^(-?\d*\.?\d+)\/(\d*\.?\d+)$/.exec(s))return +m[1]/+m[2];return /^[-+]?(\d+\.?\d*|\.\d+)$/.test(s)?+s:NaN}
function right(q,a){
  if(q.o.length)return +a===q.a&&a!=="";
  const g=lat(a);if(!g)return false;const pc=/%$/.test(g),v=num(g.replace(/%$/,"").replace(/,(?=\d{3})/g,"").replace(",","."));
  return String(q.a).split("|").some(x=>{x=x.trim();if(x.replace(/["'`]/g,"")===g.replace(/["'`]/g,"").trim())return true;const w=num(x.replace(/%$/,""));if(isNaN(w)||isNaN(v))return false;const near=z=>Math.abs(z-w)<=(Number.isInteger(w)&&!x.includes("/")?1e-6:Math.abs(w)*.0101);return near(v)||pc&&near(v/100)});
}
const ansOf=q=>q.o.length?q.o[q.a]:"`"+String(q.a).split("|")[0]+"`";
function qHTML(key,q,n,st,salt){ /* st: {a, shown} */
  const s=st||{},sh=s.shown;let h='<div class="qq" data-q="'+key+'"><div dir="'+dirOf(q.q)+'"><b>'+fa(n)+'.</b> '+inl(q.q)+'</div>';
  if(q.o.length)h+='<div class="opts">'+order(q,salt).map(i=>'<button class="kopt'+(sh?(i===q.a?' good':+s.a===i&&s.a!==""?' bad':''):(s.a!==undefined&&s.a!==""&&+s.a===i?' sel':''))+'" data-ka="pick" data-v="'+i+'" dir="'+dirOf(q.o[i])+'"'+(sh?' disabled':'')+'>'+inl(q.o[i])+'</button>').join("")+'</div>';
  else h+='<div class="ktype"><input class="kans" dir="ltr" value="'+esc(s.a||"")+'" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="جواب"'+(sh?' disabled':'')+'>'+(sh||s.exam?'':'<button class="btn sm" data-ka="typed">بررسی</button>')+'</div>';
  if(sh){const ok=right(q,s.a??"");h+='<div class="fb '+(ok?'ok':'bad')+'">'+(ok?'✓ درست':'✗ جواب: '+inl(ansOf(q)))+'<div>'+inl(q.why)+'</div></div>'}
  return h+'</div>';
}

/* ---------- pages ---------- */
const QS={}; /* open quiz answers: lessonId -> {i:{a,shown}} */
let RV=null,GQ="";
const go=(t,l)=>{NAV.t=t;NAV.l=l||null;render();top0()};
const top0=()=>window.scrollTo(0,NAV.l?el().getBoundingClientRect().top+scrollY-8:0); /* a lesson opens at its own start, below the app's menu */
const all=()=>[...LES.values()].filter(l=>l.c===C);
function next(){return all().find(l=>!done(l.id))}
function rowHTML(l){const r=rec(l.id)||{},K=KIND[l.k],n=l.q.length+l.code.length,x=l.q.filter((q,i)=>(r.qz||{})[i]).length+l.code.filter(c=>(r.ok||{})[c.id]).length;
  const isT=l.k==="test"||l.k==="exam",b=(r.hist||[]).reduce((m,h)=>Math.max(m,h.sc/h.tot),0);
  return '<div class="mskill" role="button" tabindex="0" data-ka="open" data-v="'+l.id+'"><i>'+K[1]+'</i><b>'+esc(l.t)+'<br><small class="hint">'+K[0]+' · حدود '+fa(l.min)+' دقیقه</small></b><span class="fa">'+(isT?(b?fa(Math.round(b*100))+'٪':'—'):r.done?'✅':x?fa(x)+'/'+fa(n):'')+' ›</span></div>'}
function pLessons(){
  const A=all().filter(l=>l.k!=="exam"),d=A.filter(l=>done(l.id)).length,nx=next(),due=dueList().length,min=+(getSet().kmin||120),left=all().filter(l=>!done(l.id)).reduce((s,l)=>s+l.min,0),wk=Math.max(1,Math.ceil(left*1.3/(min*6)));
  let h='<div class="box"><h3 style="margin-top:0">'+COURSES[C].t+'</h3><div class="k" style="margin-top:0"><span>'+fa(d)+' از '+fa(A.length)+' درس و پروژه و آزمون</span><span>'+fa(Math.round(d/A.length*100))+'٪</span></div><div class="bar"><i style="width:'+(d/A.length*100)+'%"></i></div>'+
    (nx?'<button class="btn" style="width:100%" data-ka="open" data-v="'+nx.id+'">'+(d||rec(nx.id)?'ادامه':'شروع')+': '+esc(nx.t)+' ‹</button>':'<div class="fb ok">'+COURSES[C].end+' تمام شد! 🎉</div>')+
    (due?'<button class="btn alt" style="width:100%;margin-top:8px" data-ka="tab" data-v="r">🔁 '+fa(due)+' سؤال برای مرور امروز</button>':'')+
    '<div class="k"><span>روزی چند دقیقه وقت داری؟</span><input id="k-min" type="number" min="10" max="600" step="10" inputmode="numeric" style="width:90px" value="'+min+'"></div><p class="hint">'+(left?'با ۶ روز در هفته، حدود '+fa(wk)+' هفته تا آخر '+COURSES[C].end+' مانده (تقریبی).':'')+'</p>'+
    '<details class="adv"><summary>هر درس را چطور بخوانم؟</summary><ul><li>اول درس را بخوان. قبل از هر «اجرا» حدس بزن چه چاپ می‌شود.</li><li>بعد سؤال‌ها، بعد تمرین‌های کد. جواب را فقط بعد از ده دقیقه تلاش ببین.</li><li>هر روز اول «مرور» را بزن: سؤال‌ها با فاصله‌ی ۱، ۲، ۵، ۱۲، ۳۰ و ۹۰ روز برمی‌گردند تا یادت بمانند.</li><li>'+(C==="db"?'فصل‌های ۱ تا ۷ به ترتیب جزوه‌ات هستند و هر فصل با آزمون تمام می‌شود. بعدش آزمون جامع و قسمت تکمیلی است.':'پایتون و آمار یکی در میان‌اند و هر واحد با پروژه و آزمون تمام می‌شود.')+' زیر ۷۰٪ شدی؟ درس‌های ضعیف را دوباره بخوان.</li></ul></details></div>';
  return h+UNITS.filter(u=>u.c===C).map(u=>'<div class="box ku"><h3 style="margin-top:0">'+esc(u.n)+' <small class="hint">'+esc(u.t)+'</small></h3>'+u.ls.map(rowHTML).join("")+'</div>').join("");
}
const cname=c=>c.sh?"تمرین ترمینال":c.db?"تمرین "+LAB[c.db]:"تمرین کد";
const work=(L,c,src)=>c.sh?'<p class="hint">دستورها را یکی‌یکی بزن. کار که درست انجام شد، خودش سبز می‌شود.</p>'+terminal(L.id+"/"+c.id):editor(L.id+"/"+c.id,src!=null?src:c.start,c.in,'<button data-ka="run">▶ اجرا</button><button class="main" data-ka="check">✓ بررسی جواب</button><button data-ka="reset">↺ از نو</button>',c.db,c.opts);
const show=(c,s)=>c.sh?esc(s||""):paint(s||c.start,c.db);
function codeHTML(L,c,i,exam){
  const r=rec(L.id)||{},saved=(r.src||{})[c.id];
  return '<div class="box kc" id="kc-'+c.id+'" data-c="'+c.id+'"><h3 style="margin-top:0">'+(passed(L.id,c.id)&&!exam?'✅ ':'')+''+cname(c)+' '+fa(i+1)+': '+esc(c.t)+'</h3>'+text(c.d)+work(L,c,saved)+
    (exam?'':'<details class="adv"><summary>💡 راهنمایی</summary>'+text(c.hint)+'</details><details class="adv ksol"><summary>👁 جواب نمونه (اول خودت تلاش کن)</summary><pre class="kcode" dir="ltr">'+show(c,c.sol)+'</pre><p class="hint">این یکی از راه‌های درست است. جواب تو ممکن است فرق کند و باز هم درست باشد.</p></details>')+'</div>';
}
const crumb=L=>'<div class="crumb"><button data-ka="back">→ فهرست</button><span>'+esc(UNITS[L.u].n)+'</span></div>';
function pLesson(L){
  EX=[];if(L.k==="test"||L.k==="exam")return pTest(L);
  const st=QS[L.id]=QS[L.id]||{},A=all(),i=A.indexOf(L),K=KIND[L.k];
  let h=crumb(L)+'<div class="box klesson"><div class="cnt">'+K[1]+' '+K[0]+'</div><h2>'+esc(L.t)+'</h2><p class="hint" dir="ltr" style="text-align:left">'+esc(L.en)+'</p>'+text(L.body)+'</div>';
  if(L.sum)h+='<div class="box"><div class="lsn en" dir="ltr" style="margin-top:0"><div class="lbl">Summary in English</div><p>'+inl(L.sum)+'</p><button class="spk" data-ka="say" data-v="'+esc(L.sum.replace(/[*`]/g,""))+'">🔊</button></div></div>';
  if(L.terms.length)h+='<details class="box"><summary><b>🔤 واژه‌های این درس ('+fa(L.terms.length)+')</b></summary>'+L.terms.map(termHTML).join("")+'</details>';
  if(L.q.length)h+='<div class="box" id="k-quiz"><h3 style="margin-top:0">سؤال‌ها</h3><p class="hint">بعد از هر جواب، دلیلش را بخوان؛ حتی اگر درست زدی. جواب عددی را می‌توانی فارسی، انگلیسی، کسری یا درصدی بنویسی.</p><div id="k-qs">'+L.q.map((q,j)=>qHTML(L.id+"/"+j,q,j+1,st[j])).join("")+'</div><button class="btn alt" data-ka="qreset">از نو</button></div>';
  h+=L.code.map((c,j)=>codeHTML(L,c,j)).join("");
  const note=(rec(L.id)||{}).note||"";
  h+='<div class="box"><label for="k-note" style="margin-top:0">📝 یادداشت خودت</label><textarea id="k-note" class="mnote" dir="auto" data-l="'+L.id+'" placeholder="چیزی که یاد گرفتی را با زبان خودت بنویس…">'+esc(note)+'</textarea><label class="chk" style="margin-top:10px"><input type="checkbox" id="k-done" data-l="'+L.id+'"'+(done(L.id)?' checked':'')+'> این درس را کامل یاد گرفتم</label><div class="mnav">'+(i>0?'<button class="btn alt" data-ka="open" data-v="'+A[i-1].id+'">› قبلی</button>':'<span></span>')+(A[i+1]?'<button class="btn" data-ka="open" data-v="'+A[i+1].id+'">بعدی ‹</button>':'')+'</div></div>';
  return h;
}
const TK=id=>"k-t-"+id;
function pTest(L){
  const s=ls(TK(L.id),null),r=rec(L.id)||{},H=r.hist||[];
  let h=crumb(L)+'<div class="box"><div class="cnt">'+KIND[L.k][1]+' '+KIND[L.k][0]+'</div><h2>'+esc(L.t)+'</h2><p>'+fa(L.q.length)+' سؤال (هر کدام ۱ امتیاز) و '+fa(L.code.length)+' تمرین کد (هر کدام ۳ امتیاز). حدود '+fa(L.min)+' دقیقه.</p>';
  if(H.length)h+='<p class="hint">نمره‌های قبلی: '+H.slice(-6).map(x=>fa(Math.round(x.sc/x.tot*100))+'٪').join("، ")+'</p>';
  if(!s)return h+'<p class="hint">بدون نگاه به درس‌ها جواب بده. جواب‌ها و راه‌حل‌ها آخر آزمون دیده می‌شوند. ۷۰٪ به بالا یعنی آماده‌ای بروی جلو.</p><button class="btn" data-ka="tstart">شروع آزمون</button></div>';
  if(s.end)h+='<div class="big '+(s.sc/s.tot>=.7?'ok':'no')+'">'+fa(s.sc)+' از '+fa(s.tot)+' ('+fa(Math.round(s.sc/s.tot*100))+'٪)</div><p>'+(s.sc/s.tot>=.7?'قبولی! برو سراغ مرحله‌ی بعد.':'هنوز به ۷۰٪ نرسیدی. توضیح سؤال‌های غلط را بخوان، درسش را مرور کن و دوباره امتحان بده.')+'</p><button class="btn" data-ka="tagain">دوباره امتحان بده</button>';
  h+='</div><div class="box"><h3 style="margin-top:0">سؤال‌ها</h3>'+L.q.map((q,i)=>qHTML(L.id+"/"+i,q,i+1,{a:s.a[i],shown:!!s.end,exam:1},s.salt)).join("")+'</div>';
  if(s.end)h+=L.code.map((c,i)=>'<div class="box"><h3 style="margin-top:0">'+(s.c[c.id]?'✅':'❌')+' '+cname(c)+' '+fa(i+1)+': '+esc(c.t)+'</h3>'+text(c.d)+'<details class="adv"><summary>جواب خودت</summary><pre class="kcode" dir="ltr">'+show(c,(s.src||{})[c.id])+'</pre></details><details class="adv" open><summary>جواب نمونه</summary><pre class="kcode" dir="ltr">'+show(c,c.sol)+'</pre></details></div>').join("");
  else h+=L.code.map((c,i)=>{const src=(s.src||{})[c.id];return '<div class="box kc" id="kc-'+c.id+'" data-c="'+c.id+'"><h3 style="margin-top:0">'+(s.c[c.id]?'✅ ':'')+cname(c)+' '+fa(i+1)+': '+esc(c.t)+'</h3>'+text(c.d)+work(L,c,src)+'</div>'}).join("")+'<div class="box"><button class="btn" style="width:100%;margin-top:0" data-ka="tend">پایان آزمون و دیدن نمره</button><p class="hint">فقط تمرین‌های کدی که «بررسی جواب»شان سبز شده امتیاز می‌گیرند.</p></div>';
  return h;
}
function tEnd(L){
  const s=ls(TK(L.id),null);if(!s||s.end)return;
  const empty=L.q.filter((q,i)=>!s.a[i]&&s.a[i]!==0).length;
  if(empty&&!s.warn){s.warn=1;lsSet(TK(L.id),s);toast(fa(empty)+" سؤال بی‌جواب مانده. اگر مطمئنی دوباره «پایان» را بزن.");return}
  s.sc=0;L.q.forEach((q,i)=>{const ok=right(q,s.a[i]??"");if(ok)s.sc++;mark(L.id,i,ok)});s.sc+=L.code.filter(c=>s.c[c.id]).length*3;s.tot=L.q.length+L.code.length*3;s.end=1;lsSet(TK(L.id),s);
  upd(L.id,r=>{r.hist=(r.hist||[]).concat({d:today(),sc:s.sc,tot:s.tot});if(s.sc/s.tot>=.7)r.done=r.done||today()});render();top0();
}
function pReview(){
  if(RV&&RV.list[RV.i]){const x=RV.list[RV.i],L=LES.get(x.id),q=L.q[x.i];
    return '<div class="box"><div class="k" style="margin:0"><span>'+fa(RV.i+1)+' از '+fa(RV.list.length)+'</span><button class="linkb" data-ka="open" data-v="'+L.id+'">درس: '+esc(L.t)+'</button></div>'+qHTML("R/"+RV.i,q,RV.i+1,{a:RV.a,shown:RV.shown},RV.salt+RV.i)+(RV.shown?'<button class="btn" data-ka="rnext">بعدی ‹</button>':'')+'</div>'}
  const due=dueList().length;let h="";
  if(RV){h='<div class="box"><div class="big">'+fa(RV.ok)+' از '+fa(RV.list.length)+'</div><p>مرور تمام شد. سؤال‌های غلط فردا دوباره می‌آیند.</p></div>';RV=null}
  const seen=D.c.filter(r=>String(r.id).startsWith("ck-")&&r.qz&&(LES.get(r.id.slice(3))||{}).c===C).reduce((s,r)=>s+Object.keys(r.qz).length,0);
  const weak=[];all().forEach(l=>{const z=(rec(l.id)||{}).qz;if(z){const v=Object.values(z),b=v.filter(x=>!x.ok).length;if(b)weak.push([l,b,v.length])}});weak.sort((a,b)=>b[1]/b[2]-a[1]/a[2]);
  return h+'<div class="box"><h3 style="margin-top:0">مرور با فاصله</h3><p>هر سؤالی که جواب داده‌ای، سر وقت برمی‌گردد. درست بزنی دیرتر می‌آید، غلط بزنی فردا.</p>'+(due?'<button class="btn" data-ka="rstart">شروع مرور ('+fa(Math.min(due,15))+' سؤال)</button>':'<div class="fb ok">'+(seen?'امروز سؤالی برای مرور نمانده.':'هنوز سؤالی جواب نداده‌ای. اولین درس را بخوان.')+'</div>')+'<p class="hint">سؤال‌های دیده‌شده: '+fa(seen)+' · برای امروز: '+fa(due)+'</p></div>'+
    (weak.length?'<div class="box"><h3 style="margin-top:0">درس‌هایی که بیشتر کار دارند</h3>'+weak.slice(0,6).map(([l,b,n])=>'<div class="mskill" data-ka="open" data-v="'+l.id+'"><i>'+KIND[l.k][1]+'</i><b>'+esc(l.t)+'</b><span class="fa">'+fa(b)+' غلط از '+fa(n)+' ›</span></div>').join("")+'</div>':'');
}
const pTests=()=>'<div class="box"><p style="margin:0">هر '+(C==="db"?'فصل':'واحد')+' یک آزمون دارد و آخر کار دو آزمون جامع. عددِ جلوی هر کدام بهترین نمره‌ی توست.</p></div><div class="box ku">'+all().filter(l=>l.k==="test"||l.k==="exam").map(rowHTML).join("")+'</div>';
const PLAY0='# اینجا هر کدی خواستی بنویس\nname = "Ada"\nfor i in range(3):\n    print(i, "Hello", name)\n';
const LAB0={sql:"SELECT Sname, City\nFROM STUD\nWHERE Avg >= 17;",ra:"π[Sname, City](σ[Avg ≥ 17](STUD))",drc:"{<sn, ci> | ∃ s, a, cl (<s, sn, ci, a, cl> ∈ STUD ∧ a ≥ 17)}",qbe:"STUD | Sno | Sname | City | Avg   | Clgno\n     |     | P.    | P.   | >= 17 |",fd:"R(A, B, C, D)\nF: AB -> C, B -> D\nkeys\nnf\nclosure B\nsplit R1(B, D) R2(A, B, C)"};
const pLab=()=>{const k=LAB[ls("k-lab","sql")]?ls("k-lab","sql"):"sql";return '<div class="box"><h3 style="margin-top:0">کارگاه پایگاه داده</h3><p class="hint">هر چه خواستی امتحان کن. هر «اجرا» از داده‌ی نمونه‌ی تازه شروع می‌کند، پس چیزی خراب نمی‌شود.</p><div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px">'+Object.keys(LAB).map(x=>'<button class="kopt'+(x===k?' sel':'')+'" style="width:auto" data-ka="lab" data-v="'+x+'">'+LAB[x]+'</button>').join("")+'</div>'+editor("lab-"+k,ls("k-lab-"+k,LAB0[k]),[],'<button class="main" data-ka="run">▶ اجرا</button><button data-ka="copy">کپی</button>',k)+(k==="fd"?'<p class="hint">دستورها: <code dir="ltr">closure X</code>، <code>keys</code>، <code>cover</code>، <code>nf</code>، <code dir="ltr">equal: …</code> و <code dir="ltr">split R1(…) R2(…)</code></p>':'')+'</div>'};
const pPlay=()=>C==="db"?pLab():'<div class="box"><h3 style="margin-top:0">محیط آزاد پایتون</h3><p class="hint">پایتون واقعی (نسخه‌ی ۳٫۱۳) که داخل خود گوشی اجرا می‌شود. کتابخانه‌ی استاندارد را دارد. کدت همین‌جا ذخیره می‌ماند.</p>'+editor("play",ls("k-play",PLAY0),ls("k-playin",[]),'<button class="main" data-ka="run">▶ اجرا</button><button data-ka="copy">کپی</button><button data-ka="dl">دانلود ‎.py</button>')+'</div><div class="box"><h3 style="margin-top:0">ترمینال تمرینی آزاد</h3><p class="hint">لینوکس و Git تمرینی؛ به فایل‌های گوشی‌ات کاری ندارد. برای فهرست دستورها help بزن.</p>'+terminal("free/0")+'</div>';
const termHTML=([w,f,ipa,d])=>'<div class="kterm"><div dir="ltr"><b>'+esc(w)+'</b> <small>'+esc(ipa||"")+'</small> <button class="spk" data-ka="say" data-v="'+esc(w.replace(/\(.*?\)|\/.*/g,""))+'" aria-label="تلفظ">🔊</button></div><div>'+esc(f)+'</div><div class="hint" dir="ltr" style="text-align:left">'+esc(d||"")+'</div></div>';
function glist(){const q=GQ.trim().toLowerCase(),T=[];all().forEach(l=>l.terms.forEach(t=>{if(!q||t.join(" ").toLowerCase().includes(q))T.push(t)}));T.sort((a,b)=>a[0].toLowerCase()<b[0].toLowerCase()?-1:1);return '<p class="hint">'+fa(T.length)+' واژه</p>'+T.map(termHTML).join("")}
const pGloss=()=>'<div class="box"><h3 style="margin-top:0">واژه‌نامه‌ی تخصصی</h3><p class="hint">واژه‌های انگلیسی همه‌ی درس‌های این بخش. در دانشگاه و محل کار همین‌ها را می‌شنوی.</p><input id="k-gq" placeholder="جست‌وجو (فارسی یا انگلیسی)" value="'+esc(GQ)+'" autocomplete="off"><div id="k-gl">'+glist()+'</div></div>';
const roadText=()=>"مسیر من: مهندسی هوش مصنوعی + کلاد\n\n"+ROAD.map(([t,x])=>t+"\n"+x.map(y=>"- "+y.replace(/^@\w+ /,"")).join("\n")).join("\n\n");
function courseRow(c,name,icon){
  const A=[...LES.values()].filter(l=>l.c===c&&l.k!=="exam"),d=A.filter(l=>done(l.id)).length;
  return '<div class="mskill" role="button" tabindex="0" data-ka="course" data-v="'+c+'"><i>'+icon+'</i><b>'+esc(name)+'<br><small class="hint">'+fa(d)+' از '+fa(A.length)+' درس و پروژه و آزمون</small></b><span class="fa">'+fa(Math.round(d/A.length*100))+'٪ ›</span></div>'}
const emptyRow=x=>'<div class="mskill kempty"><i>'+(x.startsWith("پروژه")?'🛠️':'📁')+'</i><b>'+esc(x)+'</b><span class="hint">خالی</span></div>';
/* the 8 steps in order: built parts open, the others are only titles for now */
const pHome=()=>'<div class="box"><h3 style="margin:0">مسیر من: مهندسی هوش مصنوعی + کلاد</h3></div>'+ROAD.map(([t,x],i)=>'<div class="box ku"><h3 style="margin-top:0">'+esc(t)+'</h3>'+
  (i===0?courseRow("p","درس‌های گام ۱","🐍"):"")+
  (i===0||i>7?'<ul style="margin:8px 0 0">'+x.map(y=>'<li>'+esc(y)+'</li>').join("")+'</ul>':x.map(y=>y[0]==="@"?courseRow(y.slice(1).split(" ")[0],y.replace(/^@\w+ /,""),"🗄️"):emptyRow(y)).join(""))+'</div>').join("")+'<button class="btn alt" style="width:100%" data-ka="road">کپی کل مسیر</button>';

/* the list is fixed when the page opens, so an answered question stays with its explanation until the page is opened again */
let WL=null,WA={},WM=20;
const topNav=()=>'<nav class="tabs"><button class="'+(C==="h"?'on':'')+'" data-ka="course" data-v="h">🗺️ درس‌ها</button><button class="'+(C==="e"?'on':'')+'" data-ka="course" data-v="e">⚠️ اشتباه‌ها ('+fa(wrongN())+')</button></nav>';
function pWrong(){
  if(!WL)WL=wrongList();let left=WM;const tot=WL.reduce((s,x)=>s+x.q.length+x.c.length,0);
  if(!tot)return '<div class="box empty">فعلاً اشتباهی نداری. هر سؤال یا تمرینی که در بخش کامپیوتر غلط بزنی خودش اینجا می‌آید.</div>';
  return '<div class="box"><p style="margin:0">این‌ها را آخرین بار غلط زدی. دوباره جواب بده؛ هر کدام درست شد از این فهرست بیرون می‌رود.</p></div>'+WL.map(({L,q,c})=>{
    if(left<=0)return "";const Q=q.slice(0,left);left-=Q.length;const X=c.slice(0,Math.max(0,left));left-=X.length;
    return '<div class="box"><div class="k" style="margin:0"><b>'+KIND[L.k][1]+' '+esc(L.t)+'</b><button class="linkb" data-ka="golesson" data-v="'+L.id+'">باز کردن درس</button></div>'+Q.map((i,n)=>qHTML("E/"+L.id+"/"+i,L.q[i],n+1,WA[L.id+"/"+i])).join("")+
      X.map(x=>'<div class="mskill" role="button" tabindex="0" data-ka="golesson" data-v="'+L.id+'" data-c="'+x.id+'"><i>✏️</i><b>'+esc(cname(x)+': '+x.t)+'</b><span class="fa">حل دوباره ›</span></div>').join("")+'</div>'}).join("")+
    (tot>WM?'<button class="btn alt" style="width:100%" data-ka="wmore">نمایش بیشتر</button>':'');
}
function render(){
  const m=el();if(!m||!isOpen())return;
  if(!UNITS){m.innerHTML='<div class="box empty">'+(loadErr?esc(loadErr)+'<br><button class="btn" data-ka="retry">دوباره</button>':'در حال باز کردن درس‌ها…')+'</div>';if(!loadErr)load().then(render,render);return}
  if(PY.job)pyStop();
  const hh=C==="db"?"#database":C==="e"?"#computer-mistakes":"#computer";if(location.hash!==hh)history.replaceState(null,"",hh);
  if(C==="h"){m.innerHTML=topNav()+pHome();return}
  if(C==="e"){const w=pWrong();m.innerHTML=topNav()+w;return}
  const L=NAV.l&&LES.get(NAV.l);
  m.innerHTML=(L?'':'<div class="crumb"><button data-ka="course" data-v="h">→ همه‌ی گام‌ها</button></div>')+'<nav class="tabs camtabs" style="grid-template-columns:repeat(5,minmax(0,1fr))">'+TABS.map(([k,n,i])=>'<button class="'+(NAV.t===k?'on':'')+'" data-ka="tab" data-v="'+k+'"><i>'+i+'</i>'+n+'</button>').join("")+'</nav>'+(L?pLesson(L):({l:pLessons,r:pReview,t:pTests,p:pPlay,g:pGloss})[NAV.t]());
  size();
}
function answer(qel,a){
  const [id,i]=qel.dataset.q.split("/");
  if(id==="R"){if(RV.shown)return;const x=RV.list[RV.i];RV.a=a;RV.shown=1;const ok=right(LES.get(x.id).q[x.i],a);if(ok)RV.ok++;mark(x.id,x.i,ok);render();return}
  if(id==="E"){const [,l,j]=qel.dataset.q.split("/"),k=l+"/"+j,q=LES.get(l).q[j];if(WA[k])return;WA[k]={a,shown:1};mark(l,+j,right(q,a));qel.outerHTML=qHTML("E/"+k,q,qel.querySelector("b").textContent.replace(/[^۰-۹]/g,"").replace(/[۰-۹]/g,d=>d.charCodeAt(0)-1776),WA[k]);el().querySelector("nav.tabs").outerHTML=topNav();return}
  const L=LES.get(id),q=L.q[i];
  if(L.k==="test"||L.k==="exam"){const s=ls(TK(id),null);if(!s||s.end)return;s.a[i]=a;lsSet(TK(id),s);if(q.o.length)qel.outerHTML=qHTML(id+"/"+i,q,+i+1,{a,exam:1},s.salt);return}
  const st=QS[id];if(st[i]&&st[i].shown)return;st[i]={a,shown:1};mark(id,+i,right(q,a));qel.outerHTML=qHTML(id+"/"+i,q,+i+1,st[i]);autoDone(L);
}
function saveSrc(e,v){
  const key=e.dataset.ed;if(key==="play"){lsSet("k-play",v);lsSet("k-playin",insOf(e));return}if(key==="ex")return;if(key.startsWith("lab-")){lsSet("k-"+key,v);return}
  const [id,c]=key.split("/"),L=LES.get(id);
  if(L.k==="test"||L.k==="exam"){const s=ls(TK(id),null);if(s&&!s.end){s.src=s.src||{};s.src[c]=v;s.c[c]=0;lsSet(TK(id),s)}return}
  upd(id,r=>{r.src=r.src||{};if(v===L.code.find(x=>x.id===c).start)delete r.src[c];else r.src[c]=v});
}
const T={};const later=(k,f)=>{clearTimeout(T[k]&&T[k].t);T[k]={f,t:setTimeout(()=>{delete T[k];f()},700)}};
const flushAll=()=>{for(const k in T){clearTimeout(T[k].t);T[k].f();delete T[k]}};
const ACT={
  course(c){flushAll();window.ENB_COMP.open(c);render();window.scrollTo(0,el().getBoundingClientRect().top+scrollY-8)},
  golesson(v,b){const L=LES.get(v),c=b.dataset.c;flushAll();window.ENB_COMP.open(L.c);NAV.t="l";NAV.l=v;render();const x=c&&$("kc-"+c);if(x)x.scrollIntoView({block:"start"});else top0()},
  wmore(){WM+=20;render()},
  retry(){loadErr="";render()},tab(v){if(v==="r"&&RV&&!RV.list[RV.i])RV=null;go(v)},open(v){go(NAV.t,v)},back(){go(NAV.t)},
  async xrun(v,b){const x=EX[+v],box=b.closest(".kx").querySelector(".kres");const o=b.closest(".kx").querySelector(":scope>.kout");const r=await pyRun(x.db?{db:x.db,opts:x.opts,code:x.code}:{code:x.code,inputs:x.in},m=>busy(box,m));if(r){if(o&&!r.fail)o.remove();showRes(box,r)}},
  xedit(v,b){const x=EX[+v];b.closest(".kx").innerHTML=editor("ex",x.code,x.in,'<button class="main" data-ka="run">▶ اجرا</button><button data-ka="xback" data-v="'+v+'">↺ کد اصلی</button>',x.db,x.opts);size()},
  xback(v,b){const e=edOf(b);e.querySelector(".kta").value=EX[+v].code;e.querySelector(".kins").value=EX[+v].in.join("\n");e.querySelector(".kres").innerHTML="";size()},
  async run(v,b){const e=edOf(b),box=e.querySelector(".kres");const r=await pyRun(jobOf(e),m=>busy(box,m));if(r)showRes(box,r)},
  async check(v,b){const e=edOf(b),box=e.querySelector(".kres"),[id,cid]=e.dataset.ed.split("/"),L=LES.get(id),c=L.code.find(x=>x.id===cid),code=codeOf(e);flushAll();
    const r=await pyRun(jobOf(e,c),m=>busy(box,m));if(!r)return;showRes(box,r);
    if(r.check===true){setBad(L,cid,false);passCode(L,cid,code,e)}else if((typeof r.check==="string"||r.err)&&!passed(id,cid))setBad(L,cid,true)},
  reset(v,b){const e=edOf(b),[id,cid]=e.dataset.ed.split("/"),c=LES.get(id).code.find(x=>x.id===cid);if(!b.dataset.sure){b.dataset.sure=1;b.textContent="مطمئنی؟";setTimeout(()=>{delete b.dataset.sure;b.textContent="↺ از نو"},3000);return}e.querySelector(".kta").value=c.start;e.querySelector(".kins").value=c.in.join("\n");saveSrc(e,c.start);e.querySelector(".kres").innerHTML="";size()},
  stop(){pyStop()},
  shtry(v,b){const key="ex/"+v;delete TM[key];const x=b.closest(".kx");b.remove();x.insertAdjacentHTML("beforeend",terminal(key));x.querySelector(".ktin").focus()},
  tmgo(v,b){const t=b.closest(".ktm"),c=t.querySelector(".ktin").value.replace(/[“”]/g,'"').replace(/[‘’]/g,"'").replace(/—/g,"--").trim();if(c)tmRun(t,((TM[t.dataset.tm]||{}).lines||[]).concat(c))},
  tmundo(v,b){const t=b.closest(".ktm"),L=(TM[t.dataset.tm]||{lines:[]}).lines;if(L.length>1)tmRun(t,L.slice(0,-1));else ACT.tmclear(v,b)},
  tmclear(v,b){const t=b.closest(".ktm");delete TM[t.dataset.tm];t.outerHTML=terminal(t.dataset.tm)},
  pick(v,b){answer(b.closest("[data-q]"),v)},typed(v,b){const q=b.closest("[data-q]"),a=q.querySelector(".kans").value.trim();if(!a){toast("اول جواب را بنویس.");return}answer(q,a)},
  qreset(){const L=LES.get(NAV.l);QS[L.id]={};$("k-qs").innerHTML=L.q.map((q,j)=>qHTML(L.id+"/"+j,q,j+1)).join("")},
  tstart(){for(const k in TM)if(k.startsWith(NAV.l+"/"))delete TM[k];lsSet(TK(NAV.l),{a:{},c:{},salt:String(Date.now()%1000)});render()},tagain(){lsSet(TK(NAV.l),null);render();top0()},tend(){flushAll();tEnd(LES.get(NAV.l))},
  rstart(){RV={list:dueList().slice(0,15),i:0,ok:0,salt:String(Date.now()%1000)};render()},rnext(){RV.i++;RV.a=undefined;RV.shown=0;render()},
  say(v){speak(v)},lab(v){flushAll();lsSet("k-lab",v);render()},
  copy(v,b){navigator.clipboard.writeText(codeOf(edOf(b))).then(()=>toast("کپی شد ✓"),()=>toast("کپی نشد."))},dl(v,b){saveFile("main.py",codeOf(edOf(b)),"text/x-python")},
  road(){navigator.clipboard.writeText(roadText()).then(()=>toast("کل مسیر کپی شد ✓"),()=>toast("کپی نشد."))}
};
document.addEventListener("click",e=>{const b=e.target.closest("[data-ka]");if(b&&ACT[b.dataset.ka])ACT[b.dataset.ka](b.dataset.v,b)});
document.addEventListener("pointerdown",e=>{if(e.target.closest("[data-kk]"))e.preventDefault()});
document.addEventListener("click",e=>{const b=e.target.closest("[data-kk]");if(!b)return;const ta=edOf(b).querySelector(".kta"),k=b.dataset.kk;ins(ta,k==="⇥"?"    ":k)});
document.addEventListener("pointerdown",e=>{if(e.target.closest("[data-tk]"))e.preventDefault()});
document.addEventListener("click",e=>{const b=e.target.closest("[data-tk]");if(b)tmKey(b.closest(".ktm"),b.dataset.tk)});
document.addEventListener("beforeinput",e=>{if(e.target.classList&&e.target.classList.contains("kta")&&(e.inputType==="insertLineBreak"||e.inputType==="insertParagraph")){e.preventDefault();newline(e.target)}});
document.addEventListener("keydown",e=>{const t=e.target;if(!t.classList)return;
  if(t.classList.contains("kta")){if(e.key==="Tab"&&!e.shiftKey){e.preventDefault();ins(t,"    ")}else if(e.key==="Enter"&&(e.ctrlKey||e.metaKey)){e.preventDefault();const b=edOf(t).querySelector('[data-ka="run"]');b&&b.click()}}
  else if(t.classList.contains("ktin")){if(e.key==="Enter"){e.preventDefault();ACT.tmgo("",t)}else if(e.key==="ArrowUp"){e.preventDefault();tmKey(t.closest(".ktm"),"up")}}
  else if(t.classList.contains("kans")&&e.key==="Enter"){const b=t.parentNode.querySelector("button");b&&b.click()}
  else if(t.dataset.ka&&t.getAttribute("role")==="button"&&(e.key==="Enter"||e.key===" ")){e.preventDefault();t.click()}});
document.addEventListener("input",e=>{const t=e.target;if(!t.classList)return;
  if(t.classList.contains("kta")||t.classList.contains("kins")){const d=edOf(t);if(t.classList.contains("kta")&&/\binput\s*\(/.test(t.value))d.querySelector(".kin").classList.remove("hide");later("src"+d.dataset.ed,()=>saveSrc(d,d.querySelector(".kta").value))}
  else if(t.classList.contains("kans")){const q=t.closest("[data-q]"),id=q.dataset.q.split("/")[0],L=LES.get(id);if(L&&(L.k==="test"||L.k==="exam"))answer(q,t.value)}
  else if(t.id==="k-note")later("note",()=>upd(t.dataset.l,r=>r.note=t.value));
  else if(t.id==="k-gq"){GQ=t.value;$("k-gl").innerHTML=glist()}});
document.addEventListener("change",e=>{const t=e.target;
  if(t.id==="k-done")upd(t.dataset.l,r=>r.done=t.checked?today():"");
  if(t.id==="k-min"){getSet().kmin=Math.min(600,Math.max(10,+t.value||60));saveSet();render()}});
document.addEventListener("visibilitychange",()=>{if(document.hidden)flushAll()});
window.ENB_COMP={render,open(c){if(c==="e"){WL=null;WA={};WM=20}if(c===C)return;NAV[C]={t:NAV.t,l:NAV.l};NAV.t="l";NAV.l=null;C=c;Object.assign(NAV,NAV[c]||{});GQ="";RV=null},leave(){flushAll();if(PY.job)pyStop()}};
if(location.hash==="#database")C="db";if(location.hash==="#computer-mistakes")C="e";
if(isOpen())render();
})();
