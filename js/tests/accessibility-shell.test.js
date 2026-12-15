import { test } from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const [html, css] = await Promise.all([
  readFile(new URL("../../index.html", import.meta.url), "utf8"),
  readFile(new URL("../../app.css", import.meta.url), "utf8"),
]);

test("el shell ofrece un enlace para saltar al contenido principal", () => {
  assert.match(html, /class="skip-link" href="#app"/);
  assert.match(html, /<main id="app"[^>]*tabindex="-1"/);
});

test("el selector de idioma tiene una etiqueta accesible en español", () => {
  assert.match(html, /id="uiLang"[^>]*aria-label="Idioma de la interfaz"/);
});

test("el CSS conserva un indicador visible de foco por teclado", () => {
  assert.match(css, /:focus-visible/);
  assert.match(css, /outline:3px solid var\(--accent\)/);
});

test("el shell respeta la preferencia de movimiento reducido", () => {
  assert.match(css, /prefers-reduced-motion:\s*reduce/);
  assert.match(css, /scroll-behavior:auto!important/);
});

test("el modo oscuro aplica una paleta completa al documento y a la barra superior", async () => {
  const main = await readFile(new URL("../main.js", import.meta.url), "utf8");
  assert.match(css, /\.theme-dark\s*\{/);
  assert.match(css, /--bg:#14130f/);
  assert.match(css, /--panel:#1c1a15/);
  assert.match(css, /background:var\(--grad\)/);
  assert.match(css, /background:var\(--topbar-bg\)/);
  assert.match(main, /classList\.toggle\("theme-dark",isDark\)/);
  assert.match(main, /classList\.toggle\("theme-light",!isDark\)/);
});
