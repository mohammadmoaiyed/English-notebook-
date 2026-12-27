/* Runs Python (Pyodide) off the main thread, so an endless loop never freezes the notebook: the page just ends this worker. */
importScripts("../lib/pyodide/pyodide.js");
const boot=(async()=>{
  const py=await loadPyodide({indexURL:new URL("../lib/pyodide/",self.location.href).href});
  const get=async f=>{const r=await fetch(new URL(f,self.location.href));if(!r.ok)throw new Error(f+" "+r.status);return r.text()};
  const [runner,shell]=await Promise.all([get("runner.py"),get("shell.py")]);
  py.FS.writeFile("/home/pyodide/shell.py",shell); /* the practice terminal, imported by runner.py */
  py.runPython(runner);
  return py.globals.get("job");
})();
boot.then(()=>postMessage({ready:1}),e=>postMessage({fail:String(e&&e.message||e)}));
onmessage=async e=>{const job=await boot;postMessage({id:e.data.id,start:1});postMessage({id:e.data.id,res:JSON.parse(job(JSON.stringify(e.data)))})};
