/* Runs Python (Pyodide) off the main thread, so an endless loop never freezes the notebook: the page just ends this worker. */
importScripts("../lib/pyodide/pyodide.js");
const boot=(async()=>{
  const py=await loadPyodide({indexURL:new URL("../lib/pyodide/",self.location.href).href});
  const get=async f=>{const r=await fetch(new URL(f,self.location.href));if(!r.ok)throw new Error(f+" "+r.status);return r.text()};
  const [runner,shell,db]=await Promise.all([get("runner.py"),get("shell.py"),get("db.py")]);
  py.FS.writeFile("/home/pyodide/shell.py",shell); /* the practice terminal, imported by runner.py */
  py.FS.writeFile("/home/pyodide/db.py",db); /* the database lab, also imported by runner.py */
  py.runPython(runner);
  return {py,job:py.globals.get("job")};
})();
let sqlite; /* loaded only when a database lesson needs it */
const needs=d=>d.db||/\bsqlite3\b|\bdb\b/.test(d.code||"");
boot.then(()=>postMessage({ready:1}),e=>postMessage({fail:String(e&&e.message||e)}));
onmessage=async e=>{
  const {py,job}=await boot;
  if(needs(e.data)){try{await (sqlite=sqlite||py.loadPackage("sqlite3",{messageCallback(){}}));if(!py.loadedPackages.sqlite3)throw new Error("sqlite3")}catch(x){postMessage({fail:String(x)});return}}
  postMessage({id:e.data.id,start:1});postMessage({id:e.data.id,res:JSON.parse(job(JSON.stringify(e.data)))});
};
