import{esc,translitFor}from"../util.js";import{page}from"./common.js";import{toHash}from"../router.js";import{isTtsSupported}from"../services/tts.js";import{readingInfo}from"../core/reading.js";
function textFor(map,lang,fallback="es"){if(typeof map==="string")return map;if(!map)return"";return map[lang]??map[fallback]??Object.values(map)[0]??"";}
export function renderLessonList({t,lessons,uiLang}){if(!lessons?.length)return page(t("lessons.title"),`<p class="muted">${esc(t("lessons.empty"))}</p>`);return page(t("lessons.title"),`<div class="grid">${lessons.map(l=>`<a class="card" href="${toHash("lessons",l.id)}"><h3>U${esc(l.unit)} · L${esc(l.lesson)} — ${esc(textFor(l.title,uiLang))}</h3><p class="muted">${esc((l.objectives?.[uiLang]||l.objectives?.es||[]).join(" · "))}</p></a>`).join("")}</div>`);}

function renderTypedExercise(type,it,esc,audio,lessonLang,sourceLang){
 const prompt=it.prompt||"";
 if(type==="typing")return '<label class="lesson-input-label">Escribe tu respuesta <input type="text" data-typing-input autocomplete="off"></label><button type="button" class="btn primary" data-typing-check data-answers="'+esc(JSON.stringify(it.answers||[it.answer||""]))+'">Comprobar</button>';
 if(type==="listening"){const spoken=it.audioText||it.prompt||"";return '<p>Escucha y responde</p>'+audio(spoken,it.audioLang||lessonLang)+'<div class="lesson-options" role="group">'+(it.options||[]).map(o=>'<button type="button" class="btn lesson-option" data-option-label="'+esc(o)+'" data-correct="'+(o===it.answer?'true':'false')+'">'+esc(o)+'</button>').join("")+'</div>';}
 if(type==="matching"){const pairs=it.pairs||[],rights=it.options||pairs.map(p=>p.right);return '<div class="lesson-matching">'+pairs.map(p=>'<label class="lesson-match-row"><span>'+esc(p.left)+'</span><select data-match-left="'+esc(p.left)+'"><option value="">—</option>'+rights.map(v=>'<option value="'+esc(v)+'">'+esc(v)+'</option>').join("")+'</select></label>').join("")+'</div><button type="button" class="btn primary" data-matching-check data-pairs="'+esc(JSON.stringify(pairs))+'">Comprobar asociaciones</button>';}
 if(type==="ordering"){const tokens=it.tokens||it.options||[];return '<ol class="lesson-order-list" data-order-list>'+tokens.map(v=>'<li data-order-token="'+esc(v)+'"><span>'+esc(v)+'</span> <button type="button" class="btn" data-move="-1" aria-label="Subir">↑</button> <button type="button" class="btn" data-move="1" aria-label="Bajar">↓</button></li>').join("")+'</ol><button type="button" class="btn primary" data-order-check data-order-answer="'+esc(JSON.stringify(it.answer||it.order||[]))+'">Comprobar orden</button>';}
 return '<div class="lesson-options" role="group" aria-label="Opciones de respuesta">'+(it.options||[]).map(o=>'<button type="button" class="btn lesson-option" data-correct="'+(o===it.answer?'true':'false')+'" data-option-label="'+esc(o)+'" dir="auto">'+esc(o)+'</button>').join("")+'</div>';
}

export function renderLesson({t,lesson,uiLang,srcLang,translit=true}){
 const on=translit!==false,audio=(v,l)=>isTtsSupported()?` <button class="audio-btn" type="button" data-speak="${esc(v)}" data-lang="${esc(l)}" aria-label="Escuchar ${esc(v)}">🔊</button>`:"";
 const objectives=lesson.objectives?.[uiLang]||lesson.objectives?.es||[];
 const objectiveHtml=objectives.length?`<section class="lesson-stage" data-lesson-stage="objectives"><h2>${esc(t("lessons.objectives"))}</h2><ul class="lesson-objectives">${objectives.map(item=>`<li>${esc(item)}</li>`).join("")}</ul></section>`:"";
 const explanation=textFor(lesson.explanation,uiLang);
 const dialogue=(lesson.dialogue||[]).map(line=>{const target=line[lesson.lang]||"",source=line[srcLang]||"",tl=on?translitFor(target,line.translit):"",sourceTl=on?translitFor(source,line.sourceTranslit):"";return`<article class="dialogue-line"><p><strong>${esc(line.speaker)}:</strong> <span lang="${esc(lesson.lang)}" dir="auto">${esc(target)}</span>${audio(target,lesson.lang)}${tl?`<br><span class="translit muted">${esc(tl)} <small>${esc(readingInfo(lesson.lang).label)}</small></span>`:""}<br><span class="muted" lang="${esc(srcLang)}" dir="auto">${esc(source)}</span>${source?audio(source,srcLang):""}${sourceTl?`<br><span class="translit muted">${esc(sourceTl)} <small>${esc(readingInfo(srcLang).label)}</small></span>`:""}</p></article>`;}).join("");
 const tables=(lesson.tables||[]).map(tb=>`<h4>${esc(tb.title)} <span class="muted">(${esc(tb.type)})</span></h4><div class="table-wrap"><table><thead><tr>${(tb.columns||[]).map(c=>`<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>${(tb.rows||[]).map(r=>`<tr>${r.map(c=>`<td>${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`).join("");
 const exercises=(lesson.exercises||[]).map((ex,ei)=>'<section class="lesson-stage" data-lesson-stage="practice"><h2>'+esc(textFor(ex.title,uiLang))+'</h2>'+(ex.items||[]).map((it,i)=>'<section class="card exercise lesson-exercise-question" data-question="'+ei+'-'+i+'" data-exercise-type="'+esc(ex.type||'choice')+'"><p><strong>'+(i+1)+'.</strong> '+esc(it.prompt||'')+' '+(it.prompt?audio(it.prompt,srcLang):'')+'</p>'+renderTypedExercise(ex.type||'choice',it,esc,audio,lesson.lang,srcLang)+'<p class="lesson-answer-feedback muted" aria-live="polite"></p></section>').join('')+'</section>').join('');
 const total=(lesson.exercises||[]).reduce((n,ex)=>n+(ex.items||[]).length,0);
 return page(esc(`U${lesson.unit} · L${lesson.lesson} — ${textFor(lesson.title,uiLang)}`),`<a class="muted" href="${toHash("lessons")}">← ${esc(t("lessons.back"))}</a>${objectiveHtml}${explanation?`<section class="lesson-stage" data-lesson-stage="explanation"><h2>${esc(t("lessons.explanation"))}</h2><p>${esc(explanation)}</p></section>`:""}<section class="lesson-stage" data-lesson-stage="dialogue"><h2>${esc(t("lessons.dialogue"))}</h2>${dialogue}</section><section class="lesson-stage" data-lesson-stage="vocabulary"><h2>${esc(t("lessons.tables"))}</h2>${tables}</section>${exercises?`<section class="lesson-stage" data-lesson-stage="practice"><h2>${esc(t("lessons.exercises"))}</h2><p id="lessonExerciseScore" class="muted" aria-live="polite">0 / ${total} ${esc(t("lessons.answered"))}</p><p id="lessonCompletion" class="lesson-completion muted" aria-live="polite"></p>${exercises}</section>`:""}`);
}
export function mountLessonExercises(root,{store=null,src="",tgt="",lessonId="",t=(key)=>key}={}){
 const questions=[...root.querySelectorAll(".lesson-exercise-question")],score=root.querySelector("#lessonExerciseScore"),completion=root.querySelector("#lessonCompletion");
 if(!questions.length)return;
 const total=questions.length;
 let progress=store&&lessonId?store.getLessonProgress(src,tgt,lessonId):{answers:{},answered:0,correct:0,total,completed:false};
 let answered=progress.answered||0,correct=progress.correct||0;
 function paint(){if(score)score.textContent=`${correct} / ${answered} · ${total} ${t("lessons.answered")}`;if(completion)completion.textContent=progress.completed?t("lessons.completed"):"";}
 questions.forEach(question=>{
  const id=question.dataset.question,buttons=[...question.querySelectorAll(".lesson-option")],feedback=question.querySelector(".lesson-answer-feedback");
  const saved=progress.answers?.[id];
  if(saved){
   buttons.forEach(option=>{option.disabled=true;if(option.dataset.correct==="true")option.classList.add("is-correct");if(option.dataset.optionLabel===saved.selected){option.setAttribute("aria-pressed","true");if(!saved.correct)option.classList.add("is-wrong");}});
   const answer=buttons.find(option=>option.dataset.correct==="true")?.dataset.optionLabel||"";
   feedback.textContent=saved.correct?t("quiz.correct"):`${t("quiz.wrong")}: ${answer}`;
  }
  buttons.forEach(button=>button.addEventListener("click",()=>{
   if(buttons.some(b=>b.disabled))return;
   const isCorrect=button.dataset.correct==="true";answered++;if(isCorrect)correct++;
   buttons.forEach(option=>{option.disabled=true;option.setAttribute("aria-pressed",option===button?"true":"false");if(option.dataset.correct==="true")option.classList.add("is-correct");});
   if(!isCorrect){button.classList.add("is-wrong");const answer=buttons.find(option=>option.dataset.correct==="true")?.dataset.optionLabel||"";feedback.textContent=`${t("quiz.wrong")}: ${answer}`;}
   else feedback.textContent=t("quiz.correct");
   if(store&&lessonId)progress=store.recordLessonAnswer(src,tgt,lessonId,id,button.dataset.optionLabel,isCorrect,total);
   else progress={...progress,answered,correct,total,completed:answered>=total};
   paint();
  }));
 });
 paint();
}
