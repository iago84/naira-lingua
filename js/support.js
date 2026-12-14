import { BUY_ME_A_COFFEE_URL } from "./support-config.js";

const validUrl = (() => {
  try {
    const url = new URL(BUY_ME_A_COFFEE_URL);
    return url.protocol === "https:" && url.hostname === "buymeacoffee.com" && url.pathname.length > 1
      ? url.href.replace(/\/$/, "")
      : "";
  } catch {
    return "";
  }
})();

const linkAttrs = 'target="_blank" rel="noopener noreferrer"';

document.querySelectorAll("[data-support-link]").forEach((link) => {
  if (!validUrl) {
    link.hidden = true;
    return;
  }
  link.href = validUrl;
  link.hidden = false;
});

document.querySelectorAll("[data-support-unconfigured]").forEach((node) => {
  node.hidden = Boolean(validUrl);
});

document.querySelectorAll("[data-support-configured]").forEach((node) => {
  node.hidden = !validUrl;
});

document.querySelectorAll("[data-support-link]").forEach((link) => {
  link.insertAdjacentHTML("beforeend", "");
  link.setAttribute("target", "_blank");
  link.setAttribute("rel", "noopener noreferrer");
});
