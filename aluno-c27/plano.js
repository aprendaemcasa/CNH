/* Cronograma compartilhado pelo funil (prévia) e pela área de alunos.
   Usa só as apostilas reais do nível (window.APOSTILAS) e a data da prova informada. */
(function(){
const MIN_DIA={'30':30,'60':60,'120':120};
const FOLGAS=['12-25','01-01'];                       // Natal e Ano-Novo: sem estudo pesado
const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
const deISO=s=>{const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d)};
const hoje0=()=>{const d=new Date();d.setHours(0,0,0,0);return d};
const diasEntre=(a,b)=>Math.round((b-a)/864e5);
const curto=t=>String(t).replace(/ \(.*\)$/,'');

function montar(o){
 const apos=o.apostilas,tempo=String(o.tempo||'60'),inicio=deISO(o.inicio||iso(hoje0()));
 const total=o.prova?Math.max(diasEntre(inicio,deISO(o.prova)),3):56;  // dias do plano: hoje até a véspera
 const datas=[];for(let i=0;i<total;i++){const d=new Date(inicio);d.setDate(inicio.getDate()+i);datas.push(d)}
 const folga=d=>FOLGAS.includes(iso(d).slice(5));
 const plano=datas.map(d=>({data:iso(d),tipo:'',itens:[]}));
 // 1) feriados
 plano.forEach((p,i)=>{if(folga(datas[i])){p.tipo='folga';p.itens=[{tipo:'folga',txt:'Feriado: descanse. Se quiser, 15 min de leitura leve dos resumos.',min:15}]}});
 // 2) véspera e revisão final por matéria (última semana)
 const livres=()=>plano.map((p,i)=>i).filter(i=>!plano[i].tipo);
 let L=livres();
 if(o.prova&&L.length){const v=L[L.length-1];plano[v].tipo='vespera';plano[v].itens=[{tipo:'rev',txt:'Véspera: descanse, separe documento com foto e caneta e confira o local da prova.',min:0}]}
 L=livres();
 const nRev=L.length>=28?Math.min(6,apos.length):L.length>=14?Math.min(3,apos.length):L.length>=7?1:0;
 const finais=L.slice(L.length-nRev);
 finais.forEach((i,k)=>{const a=apos[(k)%apos.length];plano[i].tipo='revfinal';
  plano[i].itens=[{tipo:'rev',apo:a.id,txt:'Revisão final de '+curto(a.titulo)+': releia o resumo e refaça as questões que errou',min:MIN_DIA[tempo]}]});
 // 3) dias de estudo com revisão semanal
 L=livres();
 const unidades=[];const filas=apos.map(a=>a.capitulos.map((c,ci)=>({tipo:'cap',apo:a.id,cap:ci,txt:curto(a.titulo)+': '+c})).concat([{tipo:'q',apo:a.id,txt:'Questões de '+curto(a.titulo)}]));
 let resta=true;while(resta){resta=false;filas.forEach(f=>{if(f.length){unidades.push(f.shift());resta=true}})}
 const semanais=L.filter((i,k)=>(k+1)%7===0&&L.length>=10);
 const estudo=L.filter(i=>!semanais.includes(i));
 const maxDia=Math.max(1,Math.floor((MIN_DIA[tempo]||60)/15));          // no mínimo 15 min por tópico
 const porDia=Math.min(maxDia,Math.max(1,Math.ceil(unidades.length/Math.max(estudo.length,1))));   // espalha o conteúdo até a prova
 const cabe=porDia*estudo.length;let cortados=0;
 if(unidades.length>cabe){cortados=unidades.length-cabe;unidades.length=cabe}   // prova perto: fica o começo de cada matéria (ordem alternada)
 const minItem=n=>Math.max(15,Math.floor((MIN_DIA[tempo]||60)/n/5)*5);
 const segunda=unidades.filter(x=>x.tipo==='cap');let u=0,extra=0;
 estudo.forEach(i=>{
  if(u<unidades.length){const it=unidades.slice(u,u+porDia).map(x=>Object.assign({},x));u+=porDia;const m=minItem(it.length);it.forEach(x=>x.min=m);plano[i].tipo='estudo';plano[i].itens=it}
  else{const it=[];for(let k=0;k<porDia;k++){const x=segunda[extra%segunda.length];extra++;it.push({tipo:'rev',apo:x.apo,txt:'2ª volta · '+x.txt+': releia o resumo e refaça as questões'})}
   const m=minItem(it.length);it.forEach(x=>x.min=m);plano[i].tipo='rev';plano[i].itens=it}
 });
 semanais.forEach(i=>{
  plano[i].tipo='revsem';plano[i].itens=[{tipo:'rev',txt:'Revisão da semana: releia os resumos do que estudou nos últimos 6 dias e refaça as questões que errou',min:MIN_DIA[tempo]}];
 });
 plano.cortados=cortados;plano.semData=!o.prova;
 return plano;
}
const fmtMin=m=>!m?'':m>=60?(Math.floor(m/60)+'h'+(m%60?String(m%60).padStart(2,'0'):'')):m+' min';
window.PLANO={montar,iso,deISO,fmtMin,MIN_DIA};
})();
