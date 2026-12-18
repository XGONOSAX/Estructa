let productos=[], cesta={}
const money=n=>'S/ '+n.toFixed(2)
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
function mostrar(){
 cards.innerHTML=productos.filter(p=>norm(p.nombre).includes(norm(buscar.value))).map(p=>`<article><small>E${String(p.id).padStart(2,'0')} · ${p.stock} DISPONIBLES</small><h3>${p.nombre}</h3><span>Por ${p.unidad}</span><div class="row"><b>${money(p.precio)}</b><button class="dark" onclick="agregar(${p.id})">+ Añadir</button></div></article>`).join('')||'No hay coincidencias.'
}
function agregar(id){cambiar(id,(cesta[id]||0)+1);quote.showModal()}
function cambiar(id,q){
 cesta[id]=Math.min(productos[id-1].stock,Math.max(0,Math.floor(q)||0))
 actualizar()
}
function actualizar(){
 let suma=0,n=0
 lista.innerHTML=productos.filter(p=>cesta[p.id]).map(p=>{
 const q=cesta[p.id];suma+=q*p.precio;n+=q
 return `<p>${p.nombre} · ${p.unidad} a ${money(p.precio)}<br><input aria-label="Cantidad" type="number" min="1" max="${p.stock}" value="${q}" onchange="cambiar(${p.id},this.value)"> ${money(q*p.precio)} <button onclick="cambiar(${p.id},0)">Quitar</button></p>`
 }).join('')||'<p>Añade materiales desde el catálogo.</p>'
 total.textContent='Total '+money(suma);count.textContent=n;printBtn.disabled=!n
}
actualizar()
fetch('/productos.json').then(r=>r.json()).then(data=>{productos=data;mostrar()}).catch(()=>cards.textContent='No se pudo cargar el catálogo. Abre la web desde el servidor.')
buscar.oninput=mostrar
function calcular(){
 const ok=calc.checkValidity()
 document.getElementById('face').textContent=area.value+' m²'
 document.getElementById('edge').textContent=cm.value+' cm'
 vol.textContent=ok?Number((area.value*cm.value/100).toPrecision(10))+' m³':'—'
 paso.textContent=ok?area.value+' m² × '+Number((cm.value/100).toPrecision(10))+' m':'Ingresa dos valores positivos.'
}
calc.onsubmit=e=>{e.preventDefault();calcular()}
calc.oninput=calcular
calcular()
fetch('temas.json').then(r=>r.json()).then(titulos=>{
 for(const [grupo,ids] of [['Materiales',[1,2,3,4,5,6,7,8,9,10,11,12]],['Compra y reparto',[13,14,15,16,17,21,22,23,25]],['Cambios y consultas',[18,19,20,24]]]){
  const panel=document.createElement('article');panel.className='tema'
  const h=document.createElement('h3');h.textContent=grupo;panel.append(h)
  for(const i of ids){
   const a=document.createElement('a');a.target='_blank';a.href='manual.pdf#page='+i
   const n=document.createElement('small');n.textContent=String(i).padStart(2,'0')
   a.append(n,titulos[i-1]);panel.append(a)
  }
  temas.append(panel)
 }
}).catch(()=>temas.textContent='Abre el PDF completo para ver los temas.')
function bubble(t,c=''){let p=document.createElement('p');p.className=c;p.textContent=t;log.append(p);log.scrollTop=log.scrollHeight}
for(const t of ['Stock de cemento tipo I','Cotiza 50 bolsas de cemento tipo I','Losa de 80 m² y 15 cm','¿Puedo devolver cemento?']){
 let b=document.createElement('button');b.textContent=t;b.onclick=()=>{if(!send.disabled){msg.value=t;ask.requestSubmit()}};samples.append(b)
}
function vistaStock(texto){
 const t=norm(texto).trim()
 if(!/\b(stock|disponibles?|existencias?|precio|cuesta|cuestan|tienen)\b/.test(t))return ''
 const items=productos.filter(p=>{
  const nombre=norm(p.nombre).replace('portland ','').replace('corrugado ','')
  const clave=nombre.replace('acero ','acero de ')
  return [nombre,clave].some(n=>(' '+t.replace(/[¿?¡!.,"]/g,' ')+' ').includes(' '+n+' '))
 })
 if(items.length!==1)return ''
 const p=items[0]
 return 'Catálogo local · '+p.nombre+'\n'+p.stock+' disponibles · '+money(p.precio)+' por '+p.unidad
}
ask.onsubmit=async e=>{
 e.preventDefault();const mensaje=msg.value.trim();if(!mensaje||send.disabled)return
 bubble(mensaje,'user');
 const ficha=vistaStock(mensaje);if(ficha)bubble(ficha)
 msg.value='';send.disabled=true;estado.textContent='Consultando…'
 const ctrl=new AbortController(), inicio=Date.now()
 cancelar.hidden=false;cancelar.onclick=()=>ctrl.abort()
 const timer=setInterval(()=>{
  const segundos=Math.floor((Date.now()-inicio)/1000)
  estado.textContent=(segundos<10?'Consultando a Jarvis':'Esperando al agente')+' · '+segundos+' s'
 },1000)
 const limite=setTimeout(()=>ctrl.abort('limite'),45000)
 try{
 const r=await fetch('/api/chat',{signal:ctrl.signal,method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mensaje})})
 const d=await r.json();estado.textContent=!r.ok?'Consulta fallida':d.demo?'Modo de prueba sin IA · Usa los ejemplos':'Gemini · Consultas independientes'
 bubble(d.texto.replace(/\*\*/g,''))
 if(!d.demo && r.ok)estado.textContent=(d.reutilizada?'Respuesta guardada de Gemini · ':'Gemini · ')+((Date.now()-inicio)/1000).toFixed(1)+' s · Consultas independientes'
 if(d.herramientas?.length){
  const nombres={producto:'Precio y stock',cotizar:'Cotización',concreto:'Volumen de concreto',manual:'Consulta del manual (RAG)'}
  const detalle=document.createElement('p')
  detalle.textContent='Herramientas usadas · '+d.herramientas.map(h=>nombres[h]).join(' · ')
  detalle.style.fontSize='14px'
  log.append(detalle)
 }
 for(const m of d.texto.matchAll(/página\s+(\d+)/gi)){let a=document.createElement('a');a.href='manual.pdf#page='+m[1];a.target='_blank';a.textContent='Abrir página '+m[1]+' ↗ ';log.append(a)}
 log.scrollTop=log.scrollHeight
 }catch{estado.textContent=ctrl.signal.aborted?(ctrl.signal.reason==='limite'?'Jarvis no respondió en 45 s. La consulta quedó sin confirmar.':'Espera cancelada.'):'Sin conexión al servidor. Intenta nuevamente.'}finally{clearInterval(timer);clearTimeout(limite);cancelar.hidden=true;send.disabled=false}
}
