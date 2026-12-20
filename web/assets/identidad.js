"use strict";

// Una lectura temporal no autoriza a atribuir toda la pista a una persona.
function nombreGlobal(t) {
  if (!t?.pname) return null;
  const dorsal=["dorsal","dorsal-enlace"].includes(t.pname_src) || /^#\d+$/.test(t.pname);
  if (!t.pseg?.length) return dorsal ? null : t.pname;
  let next=0, supported=false;
  for (const [a,b,name,sure] of t.pseg) {
    if (name!==t.pname || a!==next || b<a) return null;
    next=b+1;
    supported ||= !!sure;
  }
  if (next!==(t.n ?? t.x?.length) || (dorsal && !supported)) return null;
  return t.pname;
}

function pistaEnRevision(t,manual) {
  return !!(t?.pname && !manual?.[t.label] && !nombreGlobal(t));
}

// Leer antes de fillBoxGaps. IDs de seguimiento y personas no son equivalentes.
function identidadTemporal(t, f) {
  if (!t.pseg) return [t.pname || null,false];
  const k = f-t.f0;
  const seg = t.pseg.find(([a,b])=>a<=k && k<=b);
  return seg ? [seg[2],!!seg[3]] : [null,false];
}

function reviewDecoder() {
  const source=document.createElement("video");
  source.muted=true;
  source.playsInline=true;
  source.preload="auto";
  const waitFor=(event,action)=>new Promise((resolve,reject)=>{
    const cleanup=()=>{
      clearTimeout(timer);
      source.removeEventListener(event,ok);
      source.removeEventListener("error",fail);
    };
    const ok=()=>{ cleanup(); resolve(); };
    const fail=()=>{ cleanup(); reject(new Error(event)); };
    const timer=setTimeout(fail,15000);
    source.addEventListener(event,ok);
    source.addEventListener("error",fail);
    try { action(); } catch { fail(); }
  });
  return {source,waitFor};
}

async function compararEquipacion(first,second) {
  const {source,waitFor}=reviewDecoder();
  const canvas=document.createElement("canvas");
  canvas.width=8; canvas.height=12;
  const ctx=canvas.getContext("2d",{willReadFrequently:true});
  ctx.imageSmoothingQuality="high";
  async function sample({focus,box:[x,y,u,v]}) {
    if (u-x<8 || v-y<24 || x<0 || y<0 || u>source.videoWidth || v>source.videoHeight) return null;
    const time=(focus+.5)/state.fps;
    await waitFor("seeked",()=>{source.currentTime=time;});
    if (Math.abs(source.currentTime-time)>1/state.fps || source.readyState<2) throw Error();
    ctx.drawImage(source,x,y,u-x,v-y,0,0,8,12);
    return ctx.getImageData(0,0,8,12).data.filter((_,i)=>i%4!==3);
  }
  try {
    await waitFor("loadedmetadata",()=>{source.src=video.currentSrc || video.src;});
    if (source.videoWidth!==state.data.meta.width || source.videoHeight!==state.data.meta.height) throw Error();
    return coincideEquipacion(await sample(first),await sample(second));
  } finally {source.removeAttribute("src"); source.load();}
}

function reviewedSummary(label,clips) {
  const stats=Coach.reviewedStats(state.data,clips,label);
  if (!stats) return "";

  const values=[
    [t("Tiempo revisado"),fmt(stats.duration,1)+" s"],
    [t("Tiempo medido"),fmt(stats.measured,1)+" s"],
    [t("Distancia parcial"),stats.distance===null?"—":fmt(stats.distance,1)+" m"],
    [t("Pases con salida conocida"),stats.passes??"—"],
    [t("Recepciones"),stats.received]
  ];
  const coverage=stats.coverage;
  return `<div class="reviewMetrics">${values.map(([k,v])=>`<div><small>${k}</small><strong>${v}</strong></div>`).join("")}</div>
    <small>${t("La distancia solo cubre el tiempo medido. Pases y recepciones estimados en tramos aceptados. La raya indica datos insuficientes.")}</small>
    <small>${t("Tiempo sin posición")}: ${fmt(coverage.missing,1)} s · ${t("Posición estimada")}: ${fmt(coverage.estimated,1)} s · ${t("Sin velocidad válida")}: ${fmt(coverage.speed,1)} s</small>`;
}

async function exportPlayerReview(label, clips) {
  const summary=reviewedSummary(label,clips);
  const en=window.PIZARRA_LANG==="en";
  const {source,waitFor}=reviewDecoder(), canvas=document.createElement("canvas");
  const ctx=canvas.getContext("2d");
  canvas.width=960; canvas.height=540;
  const title=esc(state.match.title || state.id);
  const playerTitle=label.includes("#") ? esc(teamName(label[0]))+" · "+esc(label) : esc(label);
  const pages=[];
  try {
    await waitFor("loadedmetadata",()=>{ source.src=video.currentSrc || video.src; });
    const w=source.videoWidth,h=source.videoHeight;
    if (w!==state.data.meta.width || h!==state.data.meta.height) throw Error();
    for (const r of clips) {
      const time=(r.focus+.5)/state.fps;
      await waitFor("seeked",()=>{source.currentTime=time;});
      if (Math.abs(source.currentTime-time)>1/state.fps || source.readyState<2) throw Error();
      const [x,y,u,v]=r.box;
      const cw=Math.min(w,h*16/9,Math.max(w*.36,(v-y)*7));
      const ch=cw*9/16;
      const left=Math.max(0,Math.min(w-cw,(x+u-cw)/2));
      const top=Math.max(0,Math.min(h-ch,(y+v-ch)/2));
      ctx.drawImage(source,left,top,cw,ch,0,0,960,540);
      const scale=960/cw;
      for (const [color,width] of [["#10201d",8],["#5bffcf",4]]) {
        ctx.lineWidth=width; ctx.strokeStyle=color;
        ctx.strokeRect((x-left)*scale-4,(y-top)*scale-4,(u-x)*scale+8,(v-y)*scale+8);
      }
      const note=r.note.trim();
      pages.push(`<article><img alt="${esc(label)} · ${mmss(r.focus/state.fps)}" src="${canvas.toDataURL("image/jpeg",.88)}">
        <section><strong>${r.start===r.end?mmss(r.focus/state.fps):mmss(r.start/state.fps)+" – "+mmss(r.end/state.fps)}</strong>
        <small>${en?"Still":"Fotograma"} · ${mmss(r.focus/state.fps)}</small>
        ${note?`<p>${esc(note)}</p>`:""}</section></article>`);
    }
  } finally { source.removeAttribute("src"); source.load(); }
  const body=`<!doctype html><html lang="${en?"en":"es"}"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
    <title>Pizarra · ${esc(label)} · ${title}</title><style>
    *{box-sizing:border-box}body{font:16px/1.45 system-ui;color:#122937;background:#eff4f5;max-width:980px;margin:auto;padding:3%;overflow-wrap:anywhere}
    header{border-top:5px solid #08795d;padding:18px 0}b{color:#08795d;letter-spacing:2px;font-size:13px}
    .reviewMetrics{display:flex;flex-wrap:wrap;gap:12px 24px;margin:6px 0}
    .reviewMetrics strong{color:#08795d}header>small{font-size:12px}
    h1{margin:.25em 0;font-size:32px;line-height:1.2}
    article{display:grid;grid-template-columns:55% 1fr;align-items:center;background:white;border:1px solid #cddade;border-radius:12px;overflow:hidden;margin:0 0 16px;break-inside:avoid}
    img{width:100%;display:block}section{padding:18px}strong{font-size:20px}small{display:block;color:#465f69}p{white-space:pre-wrap;margin:12px 0 0}
    @media screen and (max-width:660px){article{display:block}}@media print{body{padding:0;background:white;font-size:11pt}header{break-after:avoid}}
    </style><header><b>PIZARRA · ${t("FICHA INDIVIDUAL")}</b><h1>${playerTitle}</h1>${title}${summary}</header>
    ${pages.join("")}<small>${t("Selección de tramos revisados. Los tiempos corresponden al vídeo original.")}</small></html>`;
  downloadText("pizarra_"+label.replace("#","-")+"_"+Date.now()+".html","text/html",body);
}

function setupIdentityReview() {
  const hints = (state.data.shirt_candidates || []).slice().sort((a,b)=>a.frame-b.frame);
  if (hints.length) {
    $("shirtReview").hidden = false;
    const picker = $("shirtSuggestions");
    for (const h of hints) picker.add(new Option(
      mmss(h.frame/state.fps)+" · "+h.team+" #"+h.number+"? · "+h.votes+" frames"));
    $("shirtJump").onclick = () => {
      const h = hints[picker.selectedIndex];
      video.pause();
      video.currentTime = h.frame/state.fps;
      select(h.track >= 0 ? h.track : null);
    };
  }
  const panel=$("idReview"), picker=$("idFile"), list=$("idCases"), status=$("idStatus");
  const key="pizarra.identity."+state.id;
  const format="pizarra-identity-v1";
  $("idExport").onclick=()=>{
    if (!rows.length) return;
    const report={format,video:state.data.meta.video,frames:state.n,fps:state.fps,aliases:rows};
    downloadText("pizarra_identidades_"+state.id+"_"+Date.now()+".json","application/json",JSON.stringify(report));
  };
  let rows=[], saved=true;
  const labels=["Pending","Accepted","Original"];
  const refresh=()=>{
    $("idControls").hidden=!rows.length;
    const pending=rows.filter(r=>!r.decision).length;
    const index=Math.max(0,list.selectedIndex);
    list.replaceChildren(...rows.map((r,i)=>new Option(
      (r.start===r.end?mmss(r.focus/state.fps):mmss(r.start/state.fps)+" – "+mmss(r.end/state.fps))+"   "+(r.track===null?t("Recuadro manual"):r.original)+" → "+r.display+" · "+t(labels[r.decision]),i)));
    if (rows.length) list.selectedIndex=index;
    $("idNote").value=rows[index]?.note || "";
    const groups=new Map();
    rows.forEach((r,i)=>{
      if (r.decision!==1) return;
      if (!groups.has(r.display)) groups.set(r.display,[]);
      groups.get(r.display).push(i);
    });
    $("idClips").hidden=!groups.size;
    $("idGroups").replaceChildren();
    for (const [label,indices] of groups) {
      const group=document.createElement("div"), name=document.createElement("strong");
      group.className="idRow";
      name.textContent=label.includes("#")?teamName(label[0])+" · "+label:label;
      group.append(name);
      for (const i of indices) {
        const btn=document.createElement("button"), r=rows[i];
        btn.type="button";
        btn.className="chip";
        btn.textContent=r.start===r.end?mmss(r.focus/state.fps):mmss(r.start/state.fps)+" – "+mmss(r.end/state.fps);
        btn.setAttribute("aria-current",String(i===index));
        btn.onclick=()=>{ list.selectedIndex=i; jump(); };
        group.append(btn);
      }
      const card=document.createElement("button");
      card.type="button"; card.className="chip";
      card.textContent=t("Descargar ficha");
      card.onclick=async()=>{
        card.disabled=true;
        const clips=indices.map(i=>({...rows[i]}));
        try { await exportPlayerReview(label,clips); }
        catch { toast(t("No se pudo crear la ficha. Comprueba el vídeo y vuelve a intentarlo."),6000); }
        finally { card.disabled=false; }
      };
      group.append(card);
      const summary=reviewedSummary(label,indices.map(i=>rows[i]));
      if (summary) {
        const metrics=document.createElement("div");
        metrics.className="reviewSummary";
        metrics.innerHTML=summary;
        group.append(metrics);
      }
      $("idGroups").append(group);
    }
    const manual=rows[index]?.manual===true;
    $("idExtend").hidden=!manual;
    $("idReturn1").hidden=$("idReturn2").hidden=!manual;
    $("idCompare").hidden=!originOf(rows[index]);
    showEvidence(rows[index]);
    $("idRemove").hidden=!manual;
    for (const id of ["idYes","idNo","idUndo"]) $(id).hidden=manual;
    $("idUndo").disabled=!rows[index]?.decision;
    $("idNext").disabled=!pending;
    status.textContent=saved ? (rows.length ? t("Pendientes")+"  "+pending+" / "+rows.length : "") : t("Sin guardar en este navegador");
    drawOverlay();
  };
  state.refreshReview=refresh;
  function persist(rebuild=true) {
    try { localStorage.setItem(key,JSON.stringify(rows)); saved=true; } catch { saved=false; }
    if (rebuild) refresh();
    else if (!saved) status.textContent=t("Sin guardar en este navegador");
  }
  $("idNote").oninput=()=>{
    rows[list.selectedIndex].note=$("idNote").value;
    persist(false);
  };
  function validate(items) {
    if (!Array.isArray(items) || !items.length || items.length>500) throw Error();
    const clean=[];
    for (const {track,start,end,focus,original,display,box,decision=0,note="",manual=false,sourceFocus} of items) {
      if (typeof manual!=="boolean" || typeof display!=="string" ||
          (manual && (start!==end || decision!==1 || !display.includes("#"))) ||
          typeof note!=="string" || note.length>400 || ![start,end,focus].every(Number.isInteger) ||
          !/^(?:[AB]#[1-9]\d?|C\d{2,4})$/.test(display) || start<0 || start>focus || focus>end ||
          end>=state.rawBoxes.length || ![0,1,2].includes(decision) || !Array.isArray(box) || box.length!==4 ||
          clean.some(a=>((track!==null && a.track===track) || a.display===display) && start<=a.end && end>=a.start)) throw Error();
      if (track===null) {
        if (!manual || original!=="" || !validBox(box)) throw Error();
      } else {
        const row=state.data.tracks[track];
        if (!Number.isInteger(track) || !row || row.role!=="player" || row.label!==original ||
            (!manual && display.includes("#") && display[0]!==row.team) ||
            !state.rawBoxes[focus]?.some(b=>b[0]===track && box.every((x,j)=>x===b[j+1]))) throw Error();
      }
      if (sourceFocus!==undefined && (!Number.isInteger(sourceFocus) || sourceFocus<0 || manual ||
          start!==end || sourceFocus>=focus || focus-sourceFocus>2*state.fps+1.5)) throw Error();
      clean.push({track,start,end,focus,original,display,box,decision,note,manual,sourceFocus});
    }
    return clean.sort((a,b)=>a.start-b.start);
  }
  function jump() {
    const row=rows[list.selectedIndex];
    if (!row) return;
    video.pause();
    seekFrame(row.focus);
    refresh();
  }
  function validBox([x,y,u,v]) {
    const {width,height}=state.data.meta;
    return [x,y,u,v].every(Number.isInteger) && x>=0 && y>=0 && u<=width && v<=height && u-x>=4 && v-y>=8;
  }
  let draft=null;
  function cancelMark() {
    draft=null;
    overlay.style.cursor="";
    $("idDraw").textContent=t("Marcar a mano");
    previousTrack=undefined;
  }
  $("idDraw").onclick=()=>{
    if (draft) cancelMark();
    else {
      video.pause();
      draft={focus:state.frame};
      overlay.style.cursor="crosshair";
      $("idDraw").textContent=t("Cancelar marca");
      $("idTeam").value=state.data.tracks[state.selected]?.team==="B"?"B":"A";
      $("idNumber").value="";
    }
    drawOverlay();
  };
  overlay.addEventListener("click",e=>{
    if (!draft) return;
    e.stopImmediatePropagation();
    const r=overlay.getBoundingClientRect(), {width,height}=state.data.meta;
    const x=Math.round((e.clientX-r.left)*width/r.width), y=Math.round((e.clientY-r.top)*height/r.height);
    if (!draft.point || draft.box) draft={focus:state.frame,point:[x,y]};
    else {
      const [a,b]=draft.point;
      const box=[Math.min(a,x),Math.min(b,y),Math.max(a,x),Math.max(b,y)];
      if (!validBox(box)) { status.textContent=t("Amplía el recuadro del jugador"); return; }
      draft.box=box;
      status.textContent="";
      $("idNumber").focus({preventScroll:true});
    }
    drawOverlay();
  },true);
  function currentDetection() {
    if (draft) return draft.box ? {...draft,track:null,player:{label:""}} : null;
    const track=state.selected, player=state.data.tracks[track];
    if (player?.role!=="player" || !["A","B"].includes(player.team)) return null;
    const f=state.frame;
    for (const focus of [f,f-1,f+1]) {
      const boxes=state.rawBoxes[focus]?.filter(b=>b[0]===track);
      if (boxes?.length===1) return {track,player,focus,box:boxes[0].slice(1,5)};
    }
    return null;
  }
  $("idTeam").replaceChildren(...["A","B"].map(k=>new Option(k+" · "+teamName(k),k)));
  let previousTrack;
  function showSelection() {
    if (!panel.open) return;
    if (draft && (!video.paused || draft.focus!==state.frame)) cancelMark();
    if (!draft && previousTrack!==state.selected) {
      previousTrack=state.selected;
      $("idTeam").value=state.data.tracks[state.selected]?.team || "";
      $("idNumber").value="";
    }
    const selected=video.paused && currentDetection();
    const text=draft ? (draft.box?t("Recuadro manual"):draft.point?t("Toca la esquina opuesta"):t("Toca una esquina del recuadro del jugador")) :
      selected ? selected.player.label+" · "+mmss(selected.focus/state.fps) : t("Pausa y selecciona un jugador visible");
    if ($("idSelected").textContent!==text) $("idSelected").textContent=text;
    $("idAdd").disabled=!selected;
  }
  $("idAdd").onclick=()=>{
    const item=currentDetection(), number=$("idNumber").valueAsNumber;
    if (!item || !video.paused) return;
    if (!Number.isInteger(number) || number<1 || number>99) {
      status.textContent=t("Introduce un dorsal del 1 al 99");
      return;
    }
    const {track,player,focus,box}=item, display=$("idTeam").value+"#"+number;
    const existing=rows.findIndex(r=>r.start<=focus && focus<=r.end && ((track!==null && r.track===track) || r.display===display));
    if (existing>=0) {
      if (draft) cancelMark();
      list.selectedIndex=existing;
      jump();
      status.textContent=t("Ya hay un tramo para esa pista o dorsal en este instante");
      return;
    }
    try {
      rows=validate([...rows,{track,focus,box,start:focus,end:focus,display,original:player.label,decision:1,manual:true}]);
    } catch { status.textContent=t("No se pudo añadir el fotograma"); return; }
    if (draft) cancelMark();
    persist();
    list.selectedIndex=rows.findIndex(r=>r.focus===focus && r.display===display);
    jump();
    $("idNote").focus({preventScroll:true});
  };
  $("idExtend").onclick=()=>{
    const anchor=rows[list.selectedIndex];
    const info={};
    const found=proponerContinuidad(anchor,state.rawBoxes,state.data.tracks,state.fps,rows,info);
    if (!found.length) {
      status.textContent=info.occlusion ? t("Hay recuadros cercanos o superpuestos. Marca al jugador cuando se vea separado.") :
        t("Sin continuidad clara o tramo ya revisado");
      return;
    }
    try { rows=validate([...rows,...found]); }
    catch { status.textContent=t("No se pudieron añadir los tramos"); return; }
    persist();
    list.selectedIndex=rows.findIndex(r=>r.focus===found[0].focus && r.display===anchor.display);
    jump();
    status.textContent=t("Revisa los extremos antes de aceptar cada tramo")+" · "+found.length;
  };
  function originOf(row) {
    if (!row || row.manual || row.start!==row.end) return null;
    return rows.find(r=>r.manual && r.display===row.display && r.focus===row.sourceFocus);
  }
  function reading(row) {
    if (!row || row.track===null || !row.display.includes("#")) return null;
    const player=state.data.tracks[row.track];
    if (player.pname_src!=="dorsal") return null;
    const [name,sure]=identidadTemporal(player,row.focus);
    const number=sure && /^#?([1-9]\d?)(?:\s|$)/.exec(name||"");
    return number ? {number:number[1],conflict:row.display.split("#")[1]!==number[1]} : null;
  }

  let currentPair=null;
  function showEvidence(row) {
    const read=reading(row), note=$("idReading");
    note.hidden=!read;
    note.classList.toggle("conflict",!!read?.conflict);
    note.textContent=read ? t("Dorsal del análisis")+" · #"+read.number+
      (read.conflict ? " · "+t("No coincide con la etiqueta. Comprueba el vídeo.") : "") : "";
    const origin=originOf(row), wrap=$("idPair"), images=$("idPairImages"), msg=$("idPairState");
    const resetSamples=()=>{
      $("idNearby").hidden=true;
      $("idNearby").disabled=false;
      $("idNearbyImages").replaceChildren();
      $("idNearbyState").textContent="";
    };
    if (!panel.open || !origin) {
      resetSamples();
      currentPair=null;
      wrap.hidden=true;
      images.replaceChildren();
      return;
    }
    const token=JSON.stringify([origin.focus,origin.box,row.focus,row.box,row.display]);
    if (currentPair?.token===token) return;
    resetSamples();
    const request=currentPair={token};
    wrap.hidden=false;
    images.replaceChildren();
    msg.textContent=t("Ampliando los dos fotogramas…");
    renderPair(origin,row,request).catch(()=>{
      if (currentPair!==request) return;
      currentPair=null;
      msg.textContent=t("No se pudieron ampliar las imágenes. Revisa el vídeo.");
    });
  }

  async function evidenceCrop(source,waitFor,item,color) {
    const w=source.videoWidth,h=source.videoHeight;
    if (w!==state.data.meta.width || h!==state.data.meta.height) throw Error();
    const time=(item.focus+.5)/state.fps;
    await waitFor("seeked",()=>{source.currentTime=time;});
    if (Math.abs(source.currentTime-time)>1/state.fps || source.readyState<2) throw Error();
    const [x,y,u,v]=item.box;
    const canvas=document.createElement("canvas");
    canvas.width=240; canvas.height=264;
    const ctx=canvas.getContext("2d");
    const scale=Math.min(192/(u-x),216/(v-y));
    const dx=120-(x+u)*scale/2,dy=132-(y+v)*scale/2;
    ctx.drawImage(source,dx,dy,w*scale,h*scale);
    ctx.strokeStyle=color;
    ctx.lineWidth=2;
    ctx.strokeRect(dx+x*scale-4,dy+y*scale-4,(u-x)*scale+8,(v-y)*scale+8);
    return canvas;
  }

  $("idNearby").onclick=async()=>{
    const request=currentPair, row=rows[list.selectedIndex];
    if (!request || !originOf(row)) return;
    const items=muestrasCercanas(row,state.rawBoxes,state.data.tracks,state.fps,rows);
    const msg=$("idNearbyState"), btn=$("idNearby");
    if (!items.length) {
      msg.textContent=t("No hay continuidad suficiente para mostrar otros instantes.");
      return;
    }
    const {source,waitFor}=reviewDecoder();
    btn.disabled=true;
    msg.textContent=t("Preparando la secuencia…");
    const results=[];
    try {
      await waitFor("loadedmetadata",()=>{source.src=video.currentSrc || video.src;});
      for (const item of items) {
        if (currentPair!==request) return;
        const canvas=await evidenceCrop(source,waitFor,item,"#d4dfe8");
        const button=document.createElement("button");
        button.type="button";
        const [x,y,u,v]=item.box;
        if (u-x>=16 && v-y>=45 && x>=0 && y>=0 && u<=source.videoWidth && v<=source.videoHeight) {
          const patch=document.createElement("canvas");
          patch.width=patch.height=24;
          const ctx=patch.getContext("2d");
          ctx.drawImage(source,x+.16*(u-x),y+.12*(v-y),.68*(u-x),.35*(v-y),0,0,24,24);
          button.dataset.detail=detalleCamiseta(ctx.getImageData(0,0,24,24).data).toFixed(1);
        }
        const dt=(item.focus-row.focus)/state.fps;
        const text=(dt>0?"+":"")+dt.toFixed(2)+" s";
        button.append(canvas,document.createTextNode(text));
        button.onclick=()=>{video.pause(); seekFrame(item.focus);};
        results.push(button);
      }
      if (currentPair!==request) return;
      const best=results.slice().sort((a,b)=>(Number(b.dataset.detail)||0)-(Number(a.dataset.detail)||0))[0];
      if (Number(best.dataset.detail)>=18) {
        best.classList.add("idDetail");
        const badge=document.createElement("strong");
        badge.textContent=t("Mayor contraste");
        best.append(badge);
      }
      $("idNearbyImages").replaceChildren(...results);
      msg.textContent=t("Toca una imagen para verla en el vídeo. La etiqueta solo se aplica al candidato.");
      btn.hidden=true;
    } catch {
      if (currentPair===request) msg.textContent=t("No se pudieron ampliar las imágenes. Revisa el vídeo.");
    } finally {
      if (currentPair===request) btn.disabled=false;
      source.removeAttribute("src"); source.load();
    }
  };

  async function renderPair(origin,row,request) {
    const {source,waitFor}=reviewDecoder();
    const figures=[];
    try {
      await waitFor("loadedmetadata",()=>{source.src=video.currentSrc || video.src;});
      const w=source.videoWidth,h=source.videoHeight;
      if (w!==state.data.meta.width || h!==state.data.meta.height) throw Error();
      for (const item of [origin,row]) {
        if (currentPair!==request) return;
        const canvas=await evidenceCrop(source,waitFor,item,item===origin?"#68f3c1":"#ffd279");
        const fig=document.createElement("figure"), caption=document.createElement("figcaption");
        caption.textContent=(item===origin?t("Origen"):t("Candidato"))+" · "+mmss(item.focus/state.fps);
        canvas.setAttribute("aria-label",caption.textContent);
        fig.append(caption,canvas);
        figures.push(fig);
      }
      if (currentPair!==request) return;
      $("idPairImages").replaceChildren(...figures);
      $("idNearby").hidden=false;
      $("idPairState").textContent=row.display+" · "+t("Comprueba el dorsal y la equipación en ambas imágenes.");
    } finally {source.removeAttribute("src"); source.load();}
  }
  $("idCompare").onclick=()=>{
    const origin=originOf(rows[list.selectedIndex]);
    if (origin) { video.pause(); seekFrame(origin.focus); }
  };
  for (const seconds of [1,2]) $("idReturn"+seconds).onclick=async()=>{
    const anchor=rows[list.selectedIndex];
    const args=[anchor,state.rawBoxes,state.data.tracks,state.fps,seconds];
    let candidate=proponerReaparicion(...args), visual=false;
    if (!candidate) {
      const extra=proponerReaparicion(...args,true);
      if (extra) {
        $("idReturn1").disabled=$("idReturn2").disabled=true;
        status.textContent=t("Comparando equipaciones…");
        try {
          visual=await compararEquipacion(anchor,extra);
          if (visual) candidate=extra;
        } catch {
          status.textContent=t("No se pudo comparar la equipación en el vídeo.");
          return;
        } finally { $("idReturn1").disabled=$("idReturn2").disabled=false; }
        if (anchor!==rows[list.selectedIndex] || !panel.open) return;
      }
    }
    if (!candidate) {
      status.textContent=t("Sin candidato claro. Busca al jugador en el vídeo y márcalo a mano.");
      return;
    }
    try { rows=validate([...rows,candidate]); }
    catch {
      status.textContent=t("No se pudo añadir el fotograma");
      return;
    }
    persist();
    list.selectedIndex=rows.findIndex(r=>r.focus===candidate.focus && r.display===candidate.display);
    jump();
    status.textContent=visual ? t("Movimiento y equipación compatibles. Comprueba el dorsal antes de aceptar.") :
      t("Candidato por movimiento. Alterna Ver origen y Ver fotograma antes de aceptar.");
  };
  $("idRemove").onclick=()=>{
    const i=list.selectedIndex;
    if (!rows[i]?.manual || !confirm(t("¿Eliminar este fotograma y su nota de la ficha?"))) return;
    rows.splice(i,1);
    list.selectedIndex=Math.max(0,Math.min(i,rows.length-1));
    persist();
  };
  $("chooseReview").onclick=()=>picker.click();
  picker.onchange=async()=>{
    const file=picker.files[0];
    if (!file) return;
    picker.disabled=true;
    try {
      if (file.size>2000000) throw Error();
      const report=JSON.parse(await file.text());
      const portable=report.format===format;
      if (report.video!==state.data.meta.video || (report.format!==undefined && !portable) ||
          (portable && (report.frames!==state.n || report.fps!==state.fps))) throw Error();
      const incoming=validate(report.aliases);
      if (!portable && incoming.some(r=>r.manual)) throw Error();
      const same=(a,b)=>a.manual===b.manual && a.track===b.track && a.start===b.start && a.end===b.end &&
        a.focus===b.focus && a.display===b.display && a.box.every((v,i)=>v===b.box[i]);
      // Un informe de propuestas no puede aprobar etiquetas en nombre del entrenador.
      for (const r of incoming) {
        const previous=rows.find(a=>same(a,r));
        if (!portable || !r.note) r.note=previous?.note || "";
        if (!portable || !r.decision) r.decision=previous?.decision || 0;
      }
      const conflicts=rows.filter(a=>(a.decision || a.note) && !incoming.some(b=>same(a,b) && (!a.decision || a.decision===b.decision) && (!a.note || a.note===b.note)));
      if (conflicts.length && !confirm(t("Se cambiarán o perderán notas o decisiones locales. ¿Continuar?")+" ("+conflicts.length+")")) return;
      rows=incoming;
      list.replaceChildren();
      persist();
      jump();
    } catch { status.textContent=t("Revisión incompatible con este análisis"); }
    finally { picker.value=""; picker.disabled=false; }
  };
  for (const [id,value] of [["idYes",1],["idNo",2],["idUndo",0]]) {
    $(id).onclick=()=>{
      const row=rows[list.selectedIndex];
      if (value===1 && reading(row)?.conflict &&
          !confirm(t("El dorsal leído es distinto. ¿Aceptar la etiqueta de todos modos?"))) return;
      row.decision=value;
      persist();
    };
  }
  $("idNext").onclick=()=>{
    for (let step=1;step<=rows.length;step++) {
      const i=(list.selectedIndex+step)%rows.length;
      if (!rows[i].decision) { list.selectedIndex=i; jump(); break; }
    }
  };
  $("idJump").onclick=list.onchange=jump;
  $("idPlay").onclick=()=>{
    const row=rows[list.selectedIndex];
    const neighbour=rows.find(other=>other!==row && other.display===row.display &&
      Math.min(Math.abs(other.end-row.start),Math.abs(row.end-other.start))<=12);
    const cut=neighbour ? Math.max(neighbour.start,row.start) : row.focus;
    seekFrame(Math.max(0,cut-Math.round(2*state.fps)));
    video.play().catch(()=>{ video.pause(); });
  };
  panel.ontoggle=()=>{ if (!panel.open && draft) cancelMark(); showEvidence(rows[list.selectedIndex]); drawOverlay(); };
  for (const event of ["play","pause"]) video.addEventListener(event,showSelection);
  state.identityOverlay=(ctx,f,s)=>{
    if (!panel.open) return;
    showSelection();
    if (draft?.point) {
      const [x,y,u,v]=draft.box || draft.point;
      ctx.save();
      ctx.strokeStyle="#ffda59"; ctx.lineWidth=3;
      if (draft.box) ctx.strokeRect(x*s,y*s,(u-x)*s,(v-y)*s);
      else ctx.strokeRect(x*s-5,y*s-5,10,10);
      ctx.restore();
    }
    for (const [i,r] of rows.entries()) {
      if (f<r.start || f>r.end) continue;
      const selected=rows[list.selectedIndex];
      if (i!==list.selectedIndex && r.decision!==1 && r.display!==selected?.display) continue;
      const b=r.manual ? [r.track,...r.box] : state.data.boxes[f]?.find(b=>b[0]===r.track);
      if (!b) continue;
      const label=r.decision===1 ? r.display : r.decision===2 ? r.original : r.display+" ?";
      ctx.save();
      ctx.font="bold 14px system-ui";
      ctx.textAlign="left"; ctx.textBaseline="middle";
      const w=ctx.measureText(label).width+14;
      const x=Math.max(0,Math.min(b[1]*s,state.data.meta.width*s-w)), y=Math.max(0,b[2]*s-23);
      ctx.strokeStyle=ctx.fillStyle=r.decision===1?"#68f3c1":r.decision===2?"#eeeeee":"#ffd279";
      ctx.lineWidth=2;
      ctx.strokeRect(b[1]*s,b[2]*s,(b[3]-b[1])*s,(b[4]-b[2])*s);
      ctx.fillRect(x,y,w,22); ctx.fillStyle="#101820"; ctx.fillText(label,x+7,y+11);
      ctx.restore();
    }
  };
  try { const raw=localStorage.getItem(key); if (raw && raw!=="[]") { rows=validate(JSON.parse(raw)); refresh(); } }
  catch { status.textContent=t("Revisión incompatible con este análisis"); }
}

function downloadText(name, type, body) {
  if (window.pywebview?.api?.save_text) {                     // en la app de Mac la descarga de un blob no hace nada
    window.pywebview.api.save_text(name, body).then((r) => toast(r.ok ? `Guardado en Descargas: ${name}` : `No se pudo guardar: ${r.error}`, 5000));
    return;
  }
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([body], { type })); a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

