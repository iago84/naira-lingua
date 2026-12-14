import { test } from "node:test";
import assert from "node:assert/strict";
import { renderDataManagement } from "../views/data-management.js";
test("renders storage diagnostics without exposing learning data", () => {
  const html = renderDataManagement({bytes:128,mode:"persistent",corrupted:false,recoveryAvailable:false,pendingWrite:true,lastError:null});
  assert.match(html,/128 bytes/); assert.match(html,/Descargar copia JSON/);
  assert.match(html,/Descartar cambios pendientes/); assert.doesNotMatch(html,/hello|bonjour/i);
});
test("shows recovery controls only when corrupt data and backup exist", () => {
  const html = renderDataManagement({bytes:0,mode:"persistent",corrupted:true,recoveryAvailable:true,pendingWrite:false,lastError:"JSON"});
  assert.match(html,/Intentar recuperar datos dañados/); assert.match(html,/Descartar datos dañados/);
});
