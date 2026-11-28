import{esc,translitFor}from"../util.js";import{page}from"./common.js";import{toHash}from"../router.js";import{speakText,isTtsSupported}from"../services/tts.js";import{readingInfo}from"../core/reading.js";
function textFor(map,lang,fallback="es"){if(typeof map==="string")return map;if(!map)return"";return map[lang]??map[fallback]??Object.values(map)[0]??"";}
export function renderLessonList({t,lessons,uiLang}){if(!lessons?.length)return page(t("lessons.title"),`<p class="muted">${{esc(t("lessons.empty"))}</p>`);return page(t("lessons.title"),`<div class="grid">${{lessons.map(l=>`<a class="card" href="${{toHash("lessons",l.id)}"><h3>U${{esc(l.unit)} · L${{esc(l.lesson)} — ${{esc(textFor(l.title,uiLang))}</h3></a>`).join("")}</div>`);}
export function renderLesson({t,lesson,uiLang,srcLang,translit=true}){
 const on=translit!==false,audio=(v,l)=>isTtsSupported()?` <button class="audio-btn" type="button" data-speak="${{esc(v)}" data-lang="${{esc(l)}" aria-label="Escuchar ${{esc(v)}">🔊</button>`:"";
 const dialogue=(lesson.dialogue||[]).map(line=>{const target=line[lesson.lang]||"",source=line[srcLang]||"",tl=on?translitFor(target,line.translit):"",sourceTl=on?translitFor(source,line.sourceTranslit):"";return`<article class="dialogue-line"><p><strong>${{esc(line.speaker)}:</strong> <span lang="${{esc(lesson.lang)}" dir="auto">${{esc(target)}</span>${{audio(target,lesson.lang)}${{tl?`<br><span class="translit muted">${{esc(tl)} <small>${{esc(readingInfo(lesson.lang).label)}</small></span>`:""}<br><span class="muted" lang="${{esc(srcLang)}" dir="auto">${{esc(source)}</span>${{source?audio(source,srcLang):""}${{sourceTl?`<br><span class="translit muted">${{esc(sourceTl)} <small>${{esc(readingInfo(srcLang).label)}</small></span>`:""}</p></article>`;}).join("");
 const tables=(lesson.tables||[]).map(tb=>`<h4>${{esc(tb.title)} <span class="muted">(${{esc(tb.type)})</span></h4><div class="table-wrap"><table><thead><tr>${{(tb.columns||[]).map(c=>`<th>${{esc(c)}</th>`).join("")}</tr></thead><tbody>${{(tb.rows||[]).map(r=>`<tr>${{r.map(c=>`<td>${{esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`).join("");
 const exercises=(lesson.exercises||[]).map((ex,ei)=>`<h2>${{esc(textFor(ex.title,uiLang))}</h2>${{(ex.items||[]).map((it,i)=>`<section class="card exercise lesson-exercise-question" data-question="${{ei}-${{i}"><p><strong>${{i+1}.</strong> ${{esc(it.prompt)} ${{audio(it.prompt,srcLang)}${{on&&it.promptTranslit?`<span class="translit muted">${{esc(translitFor(it.prompt,it.promptTranslit))} <small>${{esc(readingInfo(srcLang).label)}</small></span>`:""}</p><div class="lesson-options" role="group" aria-label="Opciones de respuesta">${{(it.options||[]).map(o=>{const answer=o===it.answer,tl=on?translitFor(o,it.optionTranslit?.[o]):"";return`<button type="button" class="btn lesson-option" data-correct="${{answer?"true":"false"}" data-option-label="${{esc(o)}" dir="auto">${{esc(o)}${{audio(o,lesson.lang)}${{tl?` <span class="translit muted">${{esc(tl)}</span>`:""}</button>`;}).join("")}</div><p class="lesson-answer-feedback muted" aria-live="polite"></p></section>`).join("")}`).join("");
 const total=(lesson.exercises||[]).reduce((n,ex)=>n+(ex.items||[]).length,0);
 return page(esc(`U${{lesson.unit} · L${{lesson.lesson} — ${{textFor(lesson.title,uiLang)}`),`<a class="muted" href="${{toHash("lessons")}">← ${{esc(t("lessons.back"))}</a><h2>${{esc(t("lessons.dialogue"))}</h2>${{dialogue}<h2>${{esc(t("lessons.explanation"))}</h2><p>${{esc(textFor(lesson.explanation,uiLang))}</p><h2>${{esc(t("lessons.tables"))}</h2>${{tables}${{exercises?`<h2>${{esc(t("lessons.exercises"))}</h2><p id="lessonExerciseScore" class="muted" aria-live="polite">0 / ${{total} respondidas</p>${{exercises}`:""}`);
}
export function mountLessonExercises(root){
 const questions=[...root.querySelectorAll(".lesson-exercise-question")],score=root.querySelector("#lessonExerciseScore");
 if(!questions.length)return;
 let answered=0,correct=0;
 questions.forEach(question=>{
  const buttons=[...question.querySelectorAll(".lesson-option")],feedback=question.querySelector(".lesson-answer-feedback");
  buttons.forEach(button=>button.addEventListener("click",()=>{
   if(buttons.some(b=>b.disabled))return;
   const isCorrect=button.dataset.correct==="true";answered++;if(isCorrect)correct++;
   buttons.forEach(option=>{option.disabled=true;option.setAttribute("aria-pressed",option===button?"true":"false");if(option.dataset.correct==="true")option.classList.add("is-correct");});
   if(!isCorrect){button.classList.add("is-wrong");const answer=buttons.find(option=>option.dataset.correct==="true")?.dataset.optionLabel||"";feedback.textContent=`No es correcto. Respuesta: ${{answer}`;}
   else feedback.textContent="¡Correcto!";
   if(score)score.textContent=`Aciertos: ${{correct} / ${{answered} · Preguntas: ${{questions.length}`;
  }));
 });
}
