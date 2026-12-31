var py=null,loading=null,DEF="name = input('Your name: ')\nprint('Hello', name)";
function getPy(){
 if(py)return Promise.resolve(py);
 if(loading)return loading;
 loading=new Promise(function(res,rej){
  var s=document.createElement("script");
  s.src="https://cdn.jsdelivr.net/pyodide/v0.26.2/full/pyodide.js";
  s.onload=function(){loadPyodide().then(function(p){py=p;res(p)},rej)};
  s.onerror=function(){rej(new Error("Could not load Python. Check your internet and try again."))};
  document.head.appendChild(s);
 });
 return loading;
}
function runCode(){
 var out=document.getElementById("out");
 out.textContent="Loading Python (first run takes a few seconds)...";
 getPy().then(function(p){
  var lines=document.getElementById("ans").value.split("\n"),k=0,buf=[];
  p.setStdin({stdin:function(){return k<lines.length?lines[k++]:""}});
  p.setStdout({batched:function(s){buf.push(s)}});
  p.setStderr({batched:function(s){buf.push(s)}});
  try{p.runPython(document.getElementById("code").value)}catch(e){buf.push(String(e.message||e))}
  out.textContent=buf.join("\n")||"(no output)";
 }).catch(function(e){loading=null;out.textContent=e.message});
}
function resetCode(){document.getElementById("code").value=DEF;document.getElementById("ans").value="Ravi";document.getElementById("out").textContent=""}
function loadFrom(b){
 document.getElementById("code").value=b.previousElementSibling.textContent;
 document.getElementById("ans").value=b.getAttribute("data-in");
 document.getElementById("out").textContent="";
 document.getElementById("editor").scrollIntoView({behavior:"smooth"});
}
document.getElementById("code").addEventListener("keydown",function(e){
 if(e.key==="Tab"){e.preventDefault();var s=this.selectionStart;this.value=this.value.slice(0,s)+"    "+this.value.slice(this.selectionEnd);this.selectionStart=this.selectionEnd=s+4}
});
resetCode();
