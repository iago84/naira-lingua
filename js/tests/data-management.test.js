import { test } from "node:test";
import assert from "node:assert/strict";
import { renderDataManagement } from "../views/data-management.js";

const base = { bytes:128, mode:"persistent", corrupted:false, recoveryAvailable:false, pendingWrite:false, lastError:null, externalChange:null };

test("renders storage diagnostics without exposing learning data", () => {
  const html = renderDataManagement({ ...base, pendingWrite:true });
  assert.match(html,/128 bytes/); assert.match(html,/Descargar copia JSON/);
  assert.match(html,/Descartar cambios pendientes/); assert.doesNotMatch(html,/hello|bonjour/i);
  assert.match(html,/progreso personal de aprendizaje/);
  assert.match(html,/No incluye los idiomas, corpus, vocabularios, traducciones, transliteraciones/);
  assert.match(html,/progreso de aprendizaje guardado en este navegador/);
});

test("shows recovery controls only when corrupt data and backup exist", () => {
  const html = renderDataManagement({ ...base, bytes:0, corrupted:true, recoveryAvailable:true, lastError:"JSON" });
  assert.match(html,/Intentar recuperar datos dañados/); assert.match(html,/Descartar datos dañados/);
});

test("shows an external-change warning and explicit refresh action", () => {
  const html = renderDataManagement({ ...base, externalChange:{key:"naira-lingua:progress:v1",observedAt:1} });
  assert.match(html,/ha cambiado en otra pestaña/);
  assert.match(html,/id="dataRefresh"/);
  assert.doesNotMatch(html,/id="dataRefresh"[^>]*disabled/);
});

test("blocks refresh while a local quota-failed write is pending and explains resolution", () => {
  const html = renderDataManagement({ ...base, pendingWrite:true, externalChange:{key:"naira-lingua:progress:v1",observedAt:1} });
  assert.match(html,/id="dataRefresh"[^>]*disabled/);
  assert.match(html,/Descarga una copia JSON y después descarta explícitamente esos cambios/);
  assert.match(html,/Descartar cambios pendientes/);
});

test("does not render refresh controls when there is no external change", () => {
  const html = renderDataManagement(base);
  assert.doesNotMatch(html,/id="dataRefresh"/);
  assert.doesNotMatch(html,/ha cambiado en otra pestaña/);
});
