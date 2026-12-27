const preset=document.querySelector("#preset"),config=document.querySelector("#config"),result=document.querySelector("#result");
async function json(url,opt){const r=await fetch(url,opt),x=await r.json();if(!r.ok)throw Error(x.error||r.status);return x}
async function load(){const names=await json("/api/presets");for(const name of names){const o=document.createElement("option");o.textContent=name;preset.append(o)}preset.value="serverless-crud";await choose()}
async function choose(){config.value=JSON.stringify(await json("/api/presets/"+encodeURIComponent(preset.value)),null,2)}
async function send(path){try{result.textContent="Working...";result.textContent=JSON.stringify(await json(path,{method:"POST",headers:{"content-type":"application/json"},body:config.value}),null,2)}catch(e){result.textContent="Error: "+e.message}}
preset.onchange=choose;document.querySelector("#preview").onclick=()=>send("/api/preview");document.querySelector("#generate").onclick=()=>send("/api/generate");load().catch(e=>result.textContent=e.message);
