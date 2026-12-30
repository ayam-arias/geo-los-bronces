const $=i=>document.getElementById(i),nf=(v,d=2)=>Number(v).toLocaleString("es-CL",{maximumFractionDigits:d}),esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
if(new URLSearchParams(location.search).has("panel"))document.documentElement.classList.add("panel");
const quieto=matchMedia("(prefers-reduced-motion:reduce)").matches,movil=()=>innerWidth<=760;
const mapa=L.map("fondo",{zoomControl:false,scrollWheelZoom:false,dragging:!L.Browser.mobile,zoomSnap:.25,doubleClickZoom:false,preferCanvas:true,keyboard:false});
const sat=L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",{maxZoom:17,attribution:"Esri, Maxar, Earthstar Geographics"}),
 osc=L.layerGroup([L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",{maxZoom:16,attribution:"Esri, HERE, Garmin, OpenStreetMap"}),L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}",{maxZoom:16})]);
const mem={},trae=n=>mem[n]??=fetch(`data/${n}.geojson`).then(r=>{if(!r.ok)throw Error(n);return r.json()});
const pto=(c,x,o)=>L.circleMarker(c,{radius:9,color:"#fff",weight:1.6,fillColor:"#b04fd0",fillOpacity:.95,...o}),rot=(l,t,d="right")=>l.bindTooltip(t,{permanent:true,direction:d,offset:d==="right"?[12,0]:d==="left"?[-12,0]:[0,d==="top"?-10:10],className:"rot"});
const rio=async(col="#21A9D8",w=4)=>L.geoJSON(await trae("certeza_por_tramo"),{style:{color:col,weight:w,opacity:.95}});
const rad=v=>5+Math.sqrt(v)*1.55;
const V={
 0:async()=>[osc,[await rio()],[[-33.86,-71.72],[-33.1,-70.15]]],
 1:async()=>[sat,[await rio(),rot(pto([-33.2054,-70.3406],0,{fillColor:"#ffd54a"}),"Relaves de La Disputada","left")],[[-33.46,-70.62],[-33.14,-70.24]]],
 2:async()=>[sat,[await rio(),rot(pto([-33.2125,-70.3341],0,{fillColor:"#E8772A"}),"Tranque Pérez Caldera")],[[-33.262,-70.40],[-33.15,-70.27]]],
 3:async()=>[sat,[await rio("#ff4d5e",5),rot(pto([-33.1742,-70.333],0,{fillColor:"#ff4d5e"}),"Rebalse hacia la quebrada")],[[-33.215,-70.37],[-33.155,-70.30]]],
 4:async()=>[osc,[await rio("#4b5f86",3),...M4.map(m=>rot(pto(m[2],0,{radius:rad(m[1]),fillColor:m[3]?"#21A9D8":"#b04fd0"}),`${m[4]||m[0]}: ${nf(m[1],2)}`,m[5]))],[[-33.42,-70.52],[-33.20,-70.27]]],
 5:async()=>[osc,[await rio("#ff4d5e",5),rot(pto([-33.37389,-70.39812],0,{radius:rad(95.25)}),"Los Almendros: 95,25 mg/L","top")],[[-33.5,-70.75],[-33.16,-70.25]]],
 6:async()=>[osc,[await rio("#4b5f86",3),L.geoJSON(await trae("bocatomas_mapocho"),{pointToLayer:(f,c)=>pto(c,0,{radius:7,fillColor:"#ff4d5e"}).bindTooltip(esc(f.properties.nombre))}),...M6.map(m=>rot(pto(m[2],0,{radius:10}),`${m[0]}: ${nf(m[1])}`,m[3]))],[[-33.74,-71.08],[-33.34,-70.44]]],
 7:async()=>[osc,[await rio("#35c08e",4),L.geoJSON(await trae("bocatomas_mapocho"),{pointToLayer:(f,c)=>pto(c,0,{radius:7,fillColor:"#35c08e"}).bindTooltip(esc(f.properties.nombre))}),rot(pto([-33.36322,-70.4816]),"San Enrique: 0,58 mg/L","top")],[[-33.74,-71.08],[-33.34,-70.44]]],
 8:async()=>[osc,[await rio("#4b5f86",3),L.geoJSON(await trae("certeza_por_tramo"),{filter:f=>/Maipo/i.test(f.properties.tramo),style:{color:"#ffd54a",weight:6}}),rot(pto([-33.6166,-71.6312],0,{fillColor:"#ffd54a"}),"Mar: primeros resultados","top")],[[-33.86,-71.72],[-33.52,-70.85]]],
 9:async()=>[sat,[await rio(),L.geoJSON(await trae("espejo_tranque"),{style:{color:"#21d0ff",weight:2,fillOpacity:.25}}),rot(pto([-33.2125,-70.3341],0,{fillColor:"#E8772A"}),"Pérez Caldera")],[[-33.24,-70.37],[-33.185,-70.305]]],
 10:async()=>[osc,[L.geoJSON(await trae("relaves_chile"),{pointToLayer:(f,c)=>L.circleMarker(c,{radius:f.properties.agua2km?5:3.2,color:"#0F1726",weight:.6,fillColor:f.properties.agua2km?"#E8772A":"#8f9db8",fillOpacity:.95}).bindTooltip(()=>`${esc(f.properties.nombre)}, ${esc(f.properties.comuna)}<br>${esc(f.properties.estado)}`)})],[[-36.2,-74],[-20,-67]]],
 11:async()=>[osc,[L.geoJSON(await trae("casos_chile"),{pointToLayer:(f,c)=>pto(c,0,{fillColor:"#ffd54a",radius:9}).bindTooltip(`${f.properties.anio} · ${esc(f.properties.nombre)}`,{className:"rot",direction:"right",permanent:[1938,2010,2013,1928].includes(f.properties.anio)}).bindPopup(`<b>${f.properties.anio} · ${esc(f.properties.nombre)}</b><br>${esc(f.properties.que)}<br><i>${esc(f.properties.agua)}</i><br><a target="_blank" rel="noopener" href="${esc(f.properties.url)}">${esc(f.properties.fuente)}</a>`)})],[[-36,-74],[-25.5,-67.5]]],
 12:async()=>[osc,[L.geoJSON(await trae("comunas_concesiones"),{style:f=>({color:"#0F1726",weight:.5,fillColor:coro(f.properties.pct),fillOpacity:.85})}).bindTooltip(l=>`${esc(l.feature.properties.comuna)}: ${nf(l.feature.properties.pct,1)} %`)],[[-56,-76],[-17.4,-66]]]};
const coro=p=>p>=75?"#ffe08a":p>=50?"#f5a04a":p>=25?"#d2603a":p>=10?"#8c3b4a":p>0?"#4a3154":"#22304d";
const M4=[["Confluencia La Disputada",152,[-33.23619,-70.34445],0,"La Disputada","left"],["San Francisco, antes del Yerba Loca",82.3,[-33.34086,-70.36378],0,"San Francisco","left"],["Mapocho en Los Almendros",15.9,[-33.37067,-70.45097],0,"Los Almendros","bottom"],["Estero Yerba Loca, sin descarga",.656,[-33.34451,-70.36],1,"Yerba Loca","right"],["Río Molina, sin descarga",.242,[-33.37664,-70.385],1,"Molina","right"]],
 M6=[["Las Mercedes",4.032,[-33.5032,-70.82274],"left"],["Esperanza Bajo",3.205,[-33.54716,-70.83898],"right"],["Lo Aguirre",2.452,[-33.67014,-70.9484],"left"],["Mallarauco",.114,[-33.59019,-70.89263],"left"]];
const barras=(id,D,mx)=>$(id).innerHTML=D.map(m=>`<li class="${m[3]===1?"ref":m[1]<.2?"baja":""}"><span>${m[0]}</span><b>${nf(m[1],3)}</b><i style="width:${Math.max(.8,100*m[1]/mx)}%"></i></li>`).join("");
barras("b4",M4,152);barras("b6",M6,4.032);
const P=(c,t,k="")=>`<span><i class="${k}" style="background:${c}"></i>${t}</span>`,LEY={4:P("#b04fd0","Río con descarga (mg/L)")+P("#21A9D8","Afluente sin descarga"),6:P("#ff4d5e","Toma de riego cerrada")+P("#b04fd0","Manganeso, mg/L"),7:P("#35c08e","Toma de riego reabierta"),8:P("#ffd54a","Maipo: datos en disputa","l"),9:P("#21d0ff","Agua acumulada, vista por satélite","l"),10:P("#E8772A","Relave a menos de 2 km de agua")+P("#8f9db8","Otro relave"),11:P("#ffd54a","Caso documentado"),12:[["#ffe08a","75 % o más"],["#f5a04a","50 a 75 %"],["#d2603a","25 a 50 %"],["#8c3b4a","10 a 25 %"],["#4a3154","Menos de 10 %"]].map(x=>P(...x,"c")).join("")};
let cap=[],act=-1,base=null;
const encuadre=b=>movil()?{paddingTopLeft:[16,46],paddingBottomRight:[16,28]}:{paddingTopLeft:[Math.min(innerWidth*.04+470,innerWidth*.5),60],paddingBottomRight:[60,60]};
async function paso(n){if(n===act)return;act=n;let v;try{v=await V[n]()}catch(e){$("ley").textContent="No se pudo cargar esta capa. Revise su conexión.";return}
 if(n!==act)return;const[b,c,e]=v;cap.forEach(l=>l.remove());cap=c;if(b!==base){base&&base.remove();b.addTo(mapa);base=b}
 c.forEach(l=>l.addTo(mapa));$("ley").innerHTML=LEY[n]||"";const o={...(n?encuadre():{padding:[20,20]}),maxZoom:15};
 quieto?mapa.fitBounds(e,{...o,animate:false}):mapa.flyToBounds(e,{...o,duration:1.5})}
mapa.setView([-33.5,-70.9],9);
const S=[...document.querySelectorAll("section[data-p]")];
function mide(){const y=innerHeight*(movil()?.72:.55);let n=0;for(const s of S){if(s.getBoundingClientRect().top<=y)n=+s.dataset.p}paso(n);$("prog").style.transform=`scaleX(${Math.min(1,scrollY/Math.max(1,document.body.scrollHeight-innerHeight))})`}
let tk=0;addEventListener("scroll",()=>{if(!tk){tk=1;requestAnimationFrame(()=>{tk=0;mide()})}},{passive:true});addEventListener("resize",()=>{mapa.invalidateSize();act=-1;mide()});mide();
