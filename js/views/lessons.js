import{esc,translitFor}from"../util.js";import{page}from"./common.js";import{toHash}from"../router.js";import{isTtsSupported}from"../services/tts.js";import{readingInfo}from"../core/reading.js";
function normalizeAnswer(value){return String(value??"").normalize("NFC").trim().toLocaleLowerCase();}
function textFor(map,lang,fallback="es"){if(typeof map==="string")return map;if(!map)return"";return map[lang]??map[fallback]??Object.values(map)[0]??"";}
export function renderLessonList({t,lessons,uiLang}){if(!lessons?.length)return page(t("lessons.title"),`<p class="muted">${esc(t("lessons.empty"))}</p>`);return page(t("lessons.title"),`<div class="grid">${lessons.map(l=>{const obj=l.objectives?.[uiLang]||l.objectives?.es;const objArr=Array.isArray(obj)?obj:(obj?[obj]:[]);return '<a class="card" href="'+toHash("lessons",l.id)+'"><h3>U'+esc(l.unit)+' · L'+esc(l.lesson)+' — '+esc(textFor(l.title,uiLang))+'</h3><p class="muted">'+esc(objArr.join(" · "))+'</p>'+(l.level?'<p class="muted">'+esc(t("lessons.level"))+': '+esc(l.level)+'</p>':"")+'</a>'}).join("")}</div>`);}

function renderTypedExercise(type,it,esc,audio,lessonLang,sourceLang,on,translitFor,readingInfo,metadataByTerm,lexicalHint){
 const prompt=it.prompt||"";
 if(type==="typing")return '<label class="lesson-input-label">Escribe tu respuesta <input type="text" data-typing-input autocomplete="off"></label><button type="button" class="btn primary" data-typing-check data-answers="'+esc(JSON.stringify(it.answers||[it.answer||""]))+'">Comprobar</button>';
 if(type==="listening"){const spoken=it.audioText||it.prompt||"",playback=audio(spoken,it.audioLang||lessonLang);return '<p>Escucha y responde</p>'+playback+(playback?'':'<p class="muted">Texto de apoyo: <span lang="'+esc(it.audioLang||lessonLang)+'" dir="auto">'+esc(spoken)+'</span></p>')+'<div class="lesson-options" role="group">'+(it.options||[]).map(o=>'<button type="button" class="btn lesson-option" data-option-label="'+esc(o)+'" data-correct="'+(normalizeAnswer(o)===normalizeAnswer(it.answer)?'true':'false')+'">'+esc(o)+'</button>').join("")+'</div>';}
 if(type==="matching"){const pairs=it.pairs||[],rights=it.options||pairs.map(p=>p.right);return '<div class="lesson-matching">'+pairs.map(p=>'<label class="lesson-match-row"><span>'+esc(p.left)+'</span><select data-match-left="'+esc(p.left)+'"><option value="">—</option>'+rights.map(v=>'<option value="'+esc(v)+'">'+esc(v)+'</option>').join("")+'</select></label>').join("")+'</div><button type="button" class="btn primary" data-matching-check data-pairs="'+esc(JSON.stringify(pairs))+'">Comprobar asociaciones</button>';}
 if(type==="ordering"){const tokens=it.tokens||it.options||[];return '<ol class="lesson-order-list" data-order-list>'+tokens.map(v=>'<li data-order-token="'+esc(v)+'"><span>'+esc(v)+'</span> <button type="button" class="btn" data-move="-1" aria-label="Subir">↑</button> <button type="button" class="btn" data-move="1" aria-label="Bajar">↓</button></li>').join("")+'</ol><button type="button" class="btn primary" data-order-check data-order-answer="'+esc(JSON.stringify(it.answer||it.order||[]))+'">Comprobar orden</button>';}
 return '<div class="lesson-options" role="group" aria-label="Opciones de respuesta">'+(it.options||[]).map(o=>{const tl=on?translitFor(o,it.optionTranslit?.[o]):"";return '<button type="button" class="btn lesson-option" data-correct="'+(normalizeAnswer(o)===normalizeAnswer(it.answer)?'true':'false')+'" data-option-label="'+esc(o)+'" dir="auto">'+esc(o)+(tl?' <span class="translit muted">'+esc(tl)+'</span>':'')+lexicalHint(metadataByTerm[o])+'</button>';}).join("")+'</div>';
}

export function renderLesson({t,lesson,uiLang,srcLang,translit=true}){
 const on=translit!==false,metadataByTerm=Object.fromEntries(Object.values(lesson.lexical_metadata||{}).map(meta=>[meta.term,meta])),lexicalHint=(meta)=>{if(!meta)return"";const parts=[];if(meta.stress_marked&&meta.stress_marked!==meta.term)parts.push("Acento: "+meta.stress_marked);if(meta.gender)parts.push("Género: "+({masculine:"masculino",feminine:"femenino",neuter:"neutro"}[meta.gender]||meta.gender));if(meta.morphology?.aspect)parts.push("Aspecto: "+({perfective:"perfectivo",imperfective:"imperfectivo"}[meta.morphology.aspect]||meta.morphology.aspect));return parts.length?'<small class="lexical-hint muted">'+parts.map(esc).join(" · ")+'</small>':"";},audio=(v,l)=>isTtsSupported()?` <button class="audio-btn" type="button" data-speak="${esc(v)}" data-lang="${esc(l)}" aria-label="Escuchar ${esc(v)}">🔊</button>`:"";
  const objectivesRaw=lesson.objectives?.[uiLang]||lesson.objectives?.es;
  const objectives=Array.isArray(objectivesRaw)?objectivesRaw:(objectivesRaw?[objectivesRaw]:[]);
 const objectiveHtml=objectives.length?`<section class="lesson-stage" data-lesson-stage="objectives"><h2>${esc(t("lessons.objectives"))}</h2><ul class="lesson-objectives">${objectives.map(item=>`<li>${esc(item)}</li>`).join("")}</ul></section>`:"";
 const explanation=textFor(lesson.explanation,uiLang);
 const dialogue=(lesson.dialogue||[]).map(line=>{const target=line[lesson.lang]||"",source=line[srcLang]||"",tl=on?translitFor(target,line.translit):"",sourceTl=on?translitFor(source,line.sourceTranslit):"",hint=lexicalHint(lesson.lexical_metadata?.[line.concept]);return`<article class="dialogue-line"><p><strong>${esc(line.speaker)}:</strong> <span lang="${esc(lesson.lang)}" dir="auto">${esc(target)}</span>${audio(target,lesson.lang)}${hint?`<br>${hint}`:""}${tl?`<br><span class="translit muted">${esc(tl)} <small>${esc(readingInfo(lesson.lang).label)}</small></span>`:""}<br><span class="muted" lang="${esc(srcLang)}" dir="auto">${esc(source)}</span>${source?audio(source,srcLang):""}${sourceTl?`<br><span class="translit muted">${esc(sourceTl)} <small>${esc(readingInfo(srcLang).label)}</small></span>`:""}</p></article>`;}).join("");
 const tables=(lesson.tables||[]).map(tb=>`<h4>${esc(tb.title)} <span class="muted">(${esc(tb.type)})</span></h4><div class="table-wrap"><table><thead><tr>${(tb.columns||[]).map(c=>`<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${(tb.rows||[]).map((r,ri)=>{const meta=lesson.lexical_metadata?.[lesson.concepts?.[ri]];return `<tr>${r.map((c,ci)=>`<td>${esc(c)}${ci===(tb.columns||[]).indexOf(lesson.lang)?lexicalHint(meta):""}</td>`).join("")}</tr>`;}).join("")}</tbody></table></div>`).join("");
 const exercises=(lesson.exercises||[]).map((ex,ei)=>'<section class="lesson-stage" data-lesson-stage="practice"><h2>'+esc(textFor(ex.title,uiLang))+'</h2>'+(ex.items||[]).map((it,i)=>'<section class="card exercise lesson-exercise-question" data-question="'+ei+'-'+i+'" data-exercise-type="'+esc(ex.type||'choice')+'"><p><strong>'+(i+1)+'.</strong> '+esc(it.prompt||'')+' '+(it.prompt?audio(it.prompt,srcLang):'')+(on&&it.promptTranslit?'<span class="translit muted">'+esc(translitFor(it.prompt,it.promptTranslit))+' <small>'+esc(readingInfo(srcLang).label)+'</small></span>':'')+'</p>'+renderTypedExercise(ex.type||'choice',it,esc,audio,lesson.lang,srcLang,on,translitFor,readingInfo,metadataByTerm,lexicalHint)+'<p class="lesson-answer-feedback muted" aria-live="polite"></p></section>').join('')+'</section>').join('');
 const total=(lesson.exercises||[]).reduce((n,ex)=>n+(ex.items||[]).length,0);
 return page(esc(`U${lesson.unit} · L${lesson.lesson} — ${textFor(lesson.title,uiLang)}`),`<a class="muted" href="${toHash("lessons")}">← ${esc(t("lessons.back"))}</a>${lesson.level?`<p class="muted">${esc(t("lessons.level"))}: ${esc(lesson.level)}</p>`:""}${objectiveHtml}${explanation?`<section class="lesson-stage" data-lesson-stage="explanation"><h2>${esc(t("lessons.explanation"))}</h2><p>${esc(explanation)}</p></section>`:""}<section class="lesson-stage" data-lesson-stage="dialogue"><h2>${esc(t("lessons.dialogue"))}</h2>${dialogue}</section><section class="lesson-stage" data-lesson-stage="vocabulary"><h2>${esc(t("lessons.tables"))}</h2>${tables}</section>${exercises?`<section class="lesson-stage" data-lesson-stage="practice"><h2>${esc(t("lessons.exercises"))}</h2><p id="lessonExerciseScore" class="muted" aria-live="polite">0 / ${total} ${esc(t("lessons.answered"))}</p><p id="lessonCompletion" class="lesson-completion muted" aria-live="polite"></p>${exercises}</section>`:""}`);
}
export function mountLessonExercises(root,{store=null,src="",tgt="",lessonId="",t=(key)=>key}={}){
 const questions=[...root.querySelectorAll(".lesson-exercise-question")],score=root.querySelector("#lessonExerciseScore"),completion=root.querySelector("#lessonCompletion");
 if(!questions.length)return;
 const total=questions.length;
 let progress=store&&lessonId?store.getLessonProgress(src,tgt,lessonId):{answers:{},answered:0,correct:0,total,completed:false};
 let answered=progress.answered||0,correct=progress.correct||0;
 const norm=normalizeAnswer;
 function paint(){if(score)score.textContent=correct+" / "+answered+" · "+total+" "+t("lessons.answered");if(completion)completion.textContent=progress.completed?t("lessons.completed"):"";}
 function finish(q,selected,ok,message){
  if(q.dataset.done==="true")return;
  q.dataset.done="true";answered++;if(ok)correct++;
  q.querySelectorAll("button,input,select").forEach(el=>{el.disabled=true;});
  const feedback=q.querySelector(".lesson-answer-feedback");if(feedback)feedback.textContent=message||(ok?t("quiz.correct"):t("quiz.wrong"));
  const id=q.dataset.question;
  if(store&&lessonId)progress=store.recordLessonAnswer(src,tgt,lessonId,id,selected,ok,total);
  else{progress={...progress,answers:{...(progress.answers||{}),[id]:{selected,correct:ok}},answered,correct,total,completed:answered>=total};}
  paint();
 }
 questions.forEach(q=>{
  const type=q.dataset.exerciseType||"choice",id=q.dataset.question,saved=progress.answers?.[id],feedback=q.querySelector(".lesson-answer-feedback");
  if(saved){
   q.dataset.done="true";
   if(type==="typing"){const input=q.querySelector("[data-typing-input]");if(input)input.value=saved.selected;}
   if(type==="matching"){let values={};try{values=JSON.parse(saved.selected);}catch{}q.querySelectorAll("[data-match-left]").forEach(s=>s.value=values[s.dataset.matchLeft]||"");}
   if(type==="ordering"){let values=[];try{values=JSON.parse(saved.selected);}catch{}const list=q.querySelector("[data-order-list]");if(list&&values.length){const nodes=[...list.children];values.forEach(v=>{const n=nodes.find(x=>x.dataset.orderToken===v);if(n)list.append(n);});}}
   q.querySelectorAll("button,input,select").forEach(el=>{el.disabled=true;});
   if(feedback)feedback.textContent=saved.correct?t("quiz.correct"):t("quiz.wrong");
   return;
  }
  if(type==="choice"||type==="listening"){
   const buttons=[...q.querySelectorAll(".lesson-option")];
   buttons.forEach(b=>b.addEventListener("click",()=>{const ok=b.dataset.correct==="true";buttons.forEach(x=>{x.disabled=true;if(x.dataset.correct==="true")x.classList.add("is-correct");});if(!ok)b.classList.add("is-wrong");finish(q,b.dataset.optionLabel,ok,ok?t("quiz.correct"):t("quiz.wrong")+": "+(buttons.find(x=>x.dataset.correct==="true")?.dataset.optionLabel||""));}));
  }else if(type==="typing"){
   const input=q.querySelector("[data-typing-input]"),check=q.querySelector("[data-typing-check]");
   check?.addEventListener("click",()=>{let answers=[];try{answers=JSON.parse(check.dataset.answers||"[]");}catch{}const value=input?.value||"",ok=answers.some(a=>norm(a)===norm(value));finish(q,value,ok);});
   input?.addEventListener("keydown",e=>{if(e.key==="Enter")check?.click();});
  }else if(type==="matching"){
   const check=q.querySelector("[data-matching-check]");
   check?.addEventListener("click",()=>{let pairs=[];try{pairs=JSON.parse(check.dataset.pairs||"[]");}catch{}const values={};q.querySelectorAll("[data-match-left]").forEach(s=>values[s.dataset.matchLeft]=s.value);const ok=pairs.length>0&&pairs.every(p=>values[p.left]===p.right);finish(q,JSON.stringify(values),ok);});
  }else if(type==="ordering"){
   const list=q.querySelector("[data-order-list]"),check=q.querySelector("[data-order-check]");
   list?.addEventListener("click",e=>{const b=e.target.closest("[data-move]");if(!b)return;const item=b.closest("li"),siblings=[...list.children],i=siblings.indexOf(item),target=siblings[i+Number(b.dataset.move)];if(!target)return;if(Number(b.dataset.move)<0)list.insertBefore(item,target);else list.insertBefore(target,item);});
   check?.addEventListener("click",()=>{let expected=[];try{expected=JSON.parse(check.dataset.orderAnswer||"[]");}catch{}const selected=[...(list?.children||[])].map(n=>n.dataset.orderToken);const ok=expected.length>0&&expected.length===selected.length&&expected.every((v,i)=>v===selected[i]);finish(q,JSON.stringify(selected),ok);});
  }
 });
 paint();
}
