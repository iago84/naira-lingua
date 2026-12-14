import { test, expect } from "@playwright/test";

const PROGRESS_KEY = "naira-lingua:progress:v1";

test("dos pestañas detectan cambios externos y permiten refrescar explícitamente", async ({ context }) => {
  const tabA = await context.newPage();
  const tabB = await context.newPage();

  await tabB.goto("/#/data");
  await expect(tabB.getByRole("heading", { name: "Datos y almacenamiento" })).toBeVisible();
  await expect(tabB.locator("#dataRefresh")).toHaveCount(0);

  // The writer tab changes localStorage. The browser notifies the other tab.
  await tabA.goto("/");
  await tabA.evaluate(({ key, value }) => localStorage.setItem(key, value), {
    key: PROGRESS_KEY,
    value: JSON.stringify({ pairs: { "es>fr": { known: ["bonjour"] } } }),
  });

  await expect(tabB.getByRole("alert")).toContainText("ha cambiado en otra pestaña");
  await expect(tabB.locator("#dataRefresh")).toBeEnabled();

  await tabB.locator("#dataRefresh").click();
  await expect(tabB.locator("#dataMessage")).toContainText("Progreso actualizado");
  await expect(tabB.getByRole("alert")).toHaveCount(0);
  await expect(tabB.locator("#dataRefresh")).toHaveCount(0);

  // A later external write must be detected again after the explicit refresh.
  await tabA.evaluate(({ key, value }) => localStorage.setItem(key, value), {
    key: PROGRESS_KEY,
    value: JSON.stringify({ pairs: { "es>fr": { known: ["bonjour", "merci"] } } }),
  });
  await expect(tabB.getByRole("alert")).toContainText("ha cambiado en otra pestaña");

  await tabA.close();
  await tabB.close();
});