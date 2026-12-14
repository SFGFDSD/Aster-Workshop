for (let f of [1,2,10]) {let img=new Image();img.src=`图 片/${f}.jpg`; views.appendChild(img)}
let field=document.getElementById('memo');let msg=document.getElementById('result');
try {field.value=localStorage.getItem('caption')||'';msg.textContent='上次保存：'+(field.value||'暂无');} catch(e) {msg.textContent='存储不可用：'+e.name}
document.getElementById('save').onclick=()=>{try{localStorage.setItem('caption',field.value);msg.textContent='已写入网页存储：'+field.value}catch(e){msg.textContent='失败：'+e.name}};
let canvas=document.querySelector('canvas').getContext('2d');for(let i=0;i<7;i++){canvas.fillStyle=['#c6f585','#fa9e88','#c09cff'][i%3];canvas.fillRect(i*11,16-12*Math.cos(i),7,20)}
let wasm=false;try {wasm=new WebAssembly.Module(new Uint8Array([0,97,115,109,1,0,0,0])) instanceof WebAssembly.Module}catch(e){}
let info=document.getElementById('info');info.textContent=`Canvas · WASM ${wasm?'OK':'N/A'} · `+(window.webkit?.messageHandlers?.board?'BAD':'无星板接口');
try{let w=new Worker('worker.js');w.onmessage=e=>{info.textContent+=' · Worker '+e.data;w.terminate()};w.onerror=()=>info.textContent+=' · Worker 失败'}catch(e){info.textContent+=' · Worker '+e.name}