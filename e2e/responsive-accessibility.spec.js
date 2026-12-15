import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const viewports = [
  { width: 360, height: 800, name: "small-mobile" },
  { width: 390, height: 844, name: "mobile" },
  { width: 430, height: 932, name: "large-mobile" },
  { width: 768, height: 1024, name: "tablet-portrait" },
  { width: 1024, height: 768, name: "tablet-landscape" },
  { width: 1366, height: 768, name: "desktop" },
];

test("la portada no genera desbordamiento horizontal en la matriz responsive", async ({ page }) => {
  for (const viewport of viewports) {
    await page.setViewportSize({ width: viewport.width, height: viewport.height });
    await page.goto("/");
    await expect(page.locator("#home-title")).toBeVisible();
    const dimensions = await page.evaluate(() => ({
      viewport: window.innerWidth,
      document: document.documentElement.scrollWidth,
      body: document.body.scrollWidth,
    }));
    expect(
      dimensions.document,
      `overflow horizontal en ${viewport.name}: ${JSON.stringify(dimensions)}`,
    ).toBeLessThanOrEqual(dimensions.viewport + 1);
    expect(dimensions.body).toBeLessThanOrEqual(dimensions.viewport + 1);
  }
});

test("el menú móvil abre, expone estado accesible y se cierra al navegar", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  const toggle = page.locator("#mobileMenuToggle");
  const menu = page.locator("#topbarMenu");
  await expect(toggle).toBeVisible();
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await toggle.click();
  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await expect(menu).toHaveClass(/is-open/);
  await page.locator('#nav a[href="#/study"]').click();
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await expect(menu).not.toHaveClass(/is-open/);
});

test("el menú móvil se cierra con Escape", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.getByRole("button", { name: "Abrir menú" }).click();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("button", { name: "Abrir menú" })).toHaveAttribute("aria-expanded", "false");
});

test("la navegación de escritorio permanece visible y no usa el toggle móvil", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto("/");
  await expect(page.locator("#nav")).toBeVisible();
  await expect(page.locator("#mobileMenuToggle")).toBeHidden();
});

test("el enlace de salto permite alcanzar el contenido principal con teclado", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.keyboard.press("Tab");
  await expect(page.locator(".skip-link")).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.locator("#app")).toBeFocused();
});

test("axe no encuentra infracciones críticas o graves en portada móvil y escritorio", async ({ page }) => {
  for (const viewport of [{ width: 390, height: 844 }, { width: 1366, height: 768 }]) {
    await page.setViewportSize(viewport);
    await page.goto("/");
    await expect(page.locator("#home-title")).toBeVisible();
    const results = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
      .analyze();
    const blocking = results.violations.filter((violation) =>
      ["critical", "serious"].includes(violation.impact),
    );
    expect(
      blocking.map(({ id, impact, description, nodes }) => ({
        id, impact, description, nodes: nodes.map((node) => node.target),
      })),
    ).toEqual([]);
  }
});

test("la página corporativa no tiene infracciones críticas o graves", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/studio.html");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
    .analyze();
  const blocking = results.violations.filter((violation) =>
    ["critical", "serious"].includes(violation.impact),
  );
  expect(
    blocking.map(({ id, impact, description, nodes }) => ({
      id, impact, description, nodes: nodes.map((node) => node.target),
    })),
  ).toEqual([]);
});


test("la PWA mantiene la portada y la navegación disponibles tras una primera visita y pérdida de red", async ({ page, context }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.locator("#home-title")).toBeVisible();

  await page.evaluate(async () => {
    if (!("serviceWorker" in navigator)) throw new Error("Service Worker no soportado");
    await navigator.serviceWorker.ready;
  });
  await expect.poll(() => page.evaluate(() => Boolean(navigator.serviceWorker.controller))).toBe(true);

  await context.setOffline(true);
  await page.reload();
  await expect(page.locator("#home-title")).toBeVisible();

  // On mobile the navigation disclosure is intentionally collapsed by default.
  // Verify the offline shell exposes the toggle and that it opens the cached nav.
  const toggle = page.locator("#mobileMenuToggle");
  const menu = page.locator("#topbarMenu");
  await expect(toggle).toBeVisible();
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await toggle.click();
  await expect(toggle).toHaveAttribute("aria-expanded", "true");
  await expect(menu).toHaveClass(/is-open/);
  await expect(page.locator("#nav a").first()).toBeVisible();

  await context.setOffline(false);
});

test("el cambio manual entre tema claro y oscuro modifica toda la interfaz y persiste", async ({ page }) => {
  // El tema oscuro debe funcionar aunque el sistema operativo prefiera el modo claro.
  await page.emulateMedia({ colorScheme: "light" });
  await page.goto("/");
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await expect(page.locator("#home-title")).toBeVisible();

  const root = page.locator("html");
  const themeToggle = page.locator("#themeToggle");
  await expect(root).toHaveClass(/theme-light/);

  const light = await page.evaluate(() => ({
    background: getComputedStyle(document.body).backgroundImage,
    text: getComputedStyle(document.body).color,
    topbar: getComputedStyle(document.querySelector(".topbar")).backgroundColor,
    scheme: getComputedStyle(document.documentElement).colorScheme,
  }));
  expect(light.background).toContain("rgb(253, 243, 215)");
  expect(light.text).toBe("rgb(46, 42, 34)");
  expect(light.scheme).toBe("light");

  await themeToggle.click();
  await expect(root).toHaveClass(/theme-dark/);
  const dark = await page.evaluate(() => ({
    background: getComputedStyle(document.body).backgroundImage,
    text: getComputedStyle(document.body).color,
    topbar: getComputedStyle(document.querySelector(".topbar")).backgroundColor,
    scheme: getComputedStyle(document.documentElement).colorScheme,
    themeColor: document.querySelector('meta[name="theme-color"]').content,
  }));
  expect(dark.background).toContain("rgb(28, 25, 18)");
  expect(dark.background).toContain("rgb(20, 19, 15)");
  expect(dark.text).toBe("rgb(239, 233, 220)");
  expect(dark.topbar).toBe("rgba(28, 26, 21, 0.88)");
  expect(dark.scheme).toBe("dark");
  expect(dark.themeColor).toBe("#14130f");

  // La preferencia elegida debe sobrevivir a una recarga.
  await page.reload();
  await expect(root).toHaveClass(/theme-dark/);

  await themeToggle.click();
  await expect(root).toHaveClass(/theme-light/);
  const restoredLight = await page.evaluate(() => ({
    background: getComputedStyle(document.body).backgroundImage,
    scheme: getComputedStyle(document.documentElement).colorScheme,
  }));
  expect(restoredLight.background).toContain("rgb(253, 243, 215)");
  expect(restoredLight.scheme).toBe("light");
});

test("el botón PWA ofrece instrucciones de instalación cuando el navegador no expone el prompt", async ({ page }) => {
  await page.goto("/");
  await page.setViewportSize({ width: 390, height: 844 });
  const install = page.locator("#pwaInstallButton");
  const help = page.locator("#pwaInstallHelp");
  await expect(page.locator("#topbarMenu")).not.toHaveClass(/is-open/);
  await expect(install).toBeVisible();
  await expect(install).toBeVisible();
  await expect(install).toHaveText(/Instalar aplicación|Install app/);
  await install.click();
  await expect(help).toBeVisible();
  await expect(help).toContainText(/menú del navegador|browser menu/);
});

test("el botón PWA invoca el diálogo nativo cuando beforeinstallprompt está disponible", async ({ page }) => {
  await page.goto("/");
  await page.evaluate(() => {
    let calls = 0;
    const event = new Event("beforeinstallprompt", { cancelable: true });
    event.prompt = async () => { calls += 1; };
    event.userChoice = Promise.resolve({ outcome: "accepted", platform: "web" });
    window.__pwaPromptCalls = () => calls;
    window.dispatchEvent(event);
  });
  await page.locator("#pwaInstallButton").click();
  await expect.poll(() => page.evaluate(() => window.__pwaPromptCalls())).toBe(1);
  await expect(page.locator("#pwaInstallHelp")).toContainText(/Solicitud de instalación|Installation request sent/);
});

test("una lección china desde español adapta listening, typing y matching al par activo", async ({ page }) => {
  await page.goto("/#/pick");
  await expect(page.locator("#srcLang")).toBeVisible();
  await page.locator("#uiLang").selectOption("es");
  await page.locator("#srcLang").selectOption("es");
  await page.locator("#tgtLang").selectOption("zh");
  await page.locator("#pickGo").click();

  await page.goto("/#/lessons/zh-u1-l1");
  const typing = page.locator('[data-exercise-type="typing"]').first();
  await expect(typing.locator("p").first()).toContainText("hola");
  await typing.locator("[data-typing-input]").fill("你好");
  await typing.locator("[data-typing-check]").click();
  await expect(typing.locator(".lesson-answer-feedback")).toContainText(/Correcto|Correct!/);

  const listening = page.locator('[data-exercise-type="listening"]').first();
  const listeningOptions = (await listening.locator(".lesson-option").allTextContents()).join(" ");
  expect(listeningOptions).toContain("hola");
  expect(listeningOptions).not.toContain("Hello.");

  const matching = page.locator('[data-exercise-type="matching"]').first();
  await expect(matching.locator(".lesson-match-row").first().locator("span")).toHaveText("hola");
  await expect(matching.locator(".lesson-match-row").first().locator("select option").nth(1)).toHaveText("你好");
});


test("pares con escritura RTL, kana/kanji, devanagari y cirílico conservan sus idiomas", async ({ page }) => {
  const cases = [
    { ui: "ru", source: "ur", target: "ja", direction: "ltr" },
    { ui: "ur", source: "ja", target: "hi", direction: "rtl" },
    { ui: "ja", source: "hi", target: "ru", direction: "ltr" },
  ];
  for (const pair of cases) {
    await page.goto("/#/pick");
    await page.locator("#uiLang").selectOption(pair.ui);
    await page.locator("#tgtLang").selectOption(pair.target);
    await page.locator("#srcLang").selectOption(pair.source);
    await page.locator("#pickGo").click();
    await page.goto(`/#/lessons/${pair.target}-u1-l1`);

    await expect(page.locator("html")).toHaveAttribute("lang", pair.ui);
    await expect(page.locator("html")).toHaveAttribute("dir", pair.direction);
    if (pair.ui === "ru") await expect(page.locator(".lesson-cover h2")).toContainText("Приветствия");
    const typing = page.locator('[data-exercise-type="typing"]').first();
    await expect(typing).toBeVisible();
    const prompt = typing.locator('p span[lang]').first();
    await expect(prompt).toHaveAttribute("lang", pair.source);
    const accepted = await typing.locator("[data-typing-check]").getAttribute("data-answers");
    const acceptedAnswers = JSON.parse(accepted || "[]");
    expect(acceptedAnswers.length).toBeGreaterThan(0);
    const hasTargetScript = {
      ja: value => [...value].some(char => { const cp = char.codePointAt(0); return (cp >= 0x3040 && cp <= 0x30ff) || (cp >= 0x3400 && cp <= 0x9fff); }),
      hi: value => [...value].some(char => { const cp = char.codePointAt(0); return cp >= 0x0900 && cp <= 0x097f; }),
      ru: value => [...value].some(char => { const cp = char.codePointAt(0); return cp >= 0x0400 && cp <= 0x04ff; }),
    };
    expect(hasTargetScript[pair.target](acceptedAnswers.join(" "))).toBe(true);
    await expect(typing.locator("[data-typing-check]")).toBeVisible();
  }
});


test("los selectores de pares solo muestran idiomas activos", async ({ page }) => {
  await page.goto("/#/pick");
  await expect(page.locator("#srcLang")).toBeVisible();
  await expect(page.locator("#tgtLang")).toBeVisible();
  const sourceCodes = await page.locator("#srcLang option").evaluateAll(options => options.map(option => option.value));
  const targetCodes = await page.locator("#tgtLang option").evaluateAll(options => options.map(option => option.value));
  const active = ["de", "en", "es", "fr", "gl", "hi", "it", "ja", "pt", "ru", "sw", "ur", "zh"];
  const drafts = ["bm", "ha", "ny", "wo", "yo", "zu"];
  expect(sourceCodes).toEqual(expect.arrayContaining(active.filter(code => code !== "en")));
  expect(targetCodes).toEqual(expect.arrayContaining(active.filter(code => code !== "de")));
  expect([...sourceCodes, ...targetCodes].some(code => drafts.includes(code))).toBe(false);
});
