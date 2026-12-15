import { esc } from "../util.js";
import { page } from "./common.js";
import { downloadLanguagePack, getLanguagePackStatus, removeLanguagePack } from "../offline-packs.js";
import { estimateStorage, requestStoragePersistence } from "../storage-resilience.js";

const labels = {
  title: "Datos y almacenamiento", intro: "Administra tu progreso y conserva una copia de seguridad local.",
  importHelp: "La importación sustituye el progreso actual. Se pedirá confirmación antes de hacerlo.",
  status: "Estado del almacenamiento", size: "Tamaño guardado", mode: "Modo",
  corrupted: "Datos dañados", recovery: "Copia de recuperación", pending: "Cambios pendientes de exportar",
  error: "Último error", persistent: "Almacenamiento del navegador",
  unavailable: "Memoria temporal o almacenamiento no disponible", yes: "Sí", no: "No",
  ready: "Almacenamiento disponible", exported: "Copia preparada para descargar.",
  imported: "Copia importada correctamente.", recovered: "Datos recuperados correctamente.",
  discarded: "Datos dañados descartados.", pendingDiscarded: "Cambios pendientes descartados.",
  external: "El progreso ha cambiado en otra pestaña. Actualiza los datos antes de continuar trabajando.",
  refresh: "Actualizar datos desde otra pestaña",
  pendingRefresh: "Hay cambios locales pendientes. Descarga una copia JSON y después descarta explícitamente esos cambios para poder actualizar.",
  refreshed: "Progreso actualizado desde el almacenamiento compartido.",
  confirmImport: "La importación reemplazará el progreso guardado. ¿Continuar?",
  confirmDiscard: "Se eliminarán los datos dañados y su copia de recuperación. ¿Continuar?",
  confirmPending: "Se perderán los cambios pendientes que aún no se han guardado. ¿Continuar?",
  offlineTitle: "Contenido sin conexión", offlineHelp: "Descarga los datos de un idioma para estudiar sin conexión. Cada paquete incluye vocabulario, lecciones y recursos compartidos.",
  offlineDownload: "Descargar idioma", offlineRemove: "Eliminar descarga", offlineChecking: "Comprobando disponibilidad…",
  offlineReady: "Paquete disponible sin conexión.", offlineMissing: "Paquete no descargado.", offlineDownloading: "Descargando paquete…",
  offlineDownloaded: "Paquete descargado y disponible sin conexión.", offlineRemoved: "Descarga eliminada.", offlineError: "No se pudo gestionar el paquete:",
  storageTitle: "Espacio del navegador", storageChecking: "Consultando espacio disponible…",
  storageUnsupported: "Este navegador no ofrece una estimación de almacenamiento.",
  storageUnavailable: "No se pudo consultar el almacenamiento. La descarga puede seguir funcionando, pero el espacio no está garantizado.",
  storageUsage: "En uso", storageQuota: "Cuota aproximada", storageRemaining: "Disponible aproximado",
  storageDisclaimer: "Estimaciones orientativas: el navegador puede cambiar la cuota y una descarga todavía puede fallar.",
  persistButton: "Solicitar protección del almacenamiento", persistGranted: "El navegador ha concedido almacenamiento persistente.",
  persistDenied: "El navegador no ha concedido almacenamiento persistente.", persistUnsupported: "Este navegador no permite solicitar almacenamiento persistente."
};
function statusRows(m) {
  const yn = value => value ? labels.yes : labels.no;
  const mode = m.mode === "persistent" ? labels.persistent : labels.unavailable;
  return `<dl class="data-metrics"><dt>${labels.size}</dt><dd>${m.bytes.toLocaleString("es-ES")} bytes</dd>
  <dt>${labels.mode}</dt><dd>${esc(mode)}</dd><dt>${labels.corrupted}</dt><dd>${yn(m.corrupted)}</dd>
  <dt>${labels.recovery}</dt><dd>${yn(m.recoveryAvailable)}</dd><dt>${labels.pending}</dt><dd>${yn(m.pendingWrite)}</dd>
  <dt>${labels.error}</dt><dd>${esc(m.lastError || labels.no)}</dd></dl>`;
}
export function renderDataManagement(metrics, message = "", languages = ["es"]) {
  const actions = ['<button class="btn primary" id="dataExport" type="button">Descargar copia JSON</button>',
    '<label class="btn" for="dataImportFile">Importar copia JSON</label>',
    '<input id="dataImportFile" type="file" accept="application/json,.json" hidden>'];
  if (metrics.externalChange) actions.push(`<button class="btn" id="dataRefresh" type="button" ${metrics.pendingWrite ? "disabled" : ""}>Actualizar datos desde otra pestaña</button>`);
  if (metrics.corrupted && metrics.recoveryAvailable) actions.push('<button class="btn" id="dataRecover" type="button">Intentar recuperar datos dañados</button>');
  if (metrics.corrupted) actions.push('<button class="btn" id="dataDiscard" type="button">Descartar datos dañados</button>');
  if (metrics.pendingWrite) actions.push('<button class="btn" id="dataDiscardPending" type="button">Descartar cambios pendientes</button>');
  const externalNotice = metrics.externalChange
    ? `<p class="notice" role="alert">${labels.external}</p>${metrics.pendingWrite ? `<p class="muted">${labels.pendingRefresh}</p>` : ""}`
    : "";
  return page(labels.title, `<p class="muted">${labels.intro}</p>
    <section class="card data-management" aria-labelledby="dataStatusTitle"><h2 id="dataStatusTitle">${labels.status}</h2>
    ${externalNotice}${statusRows(metrics)}<p class="muted" id="dataMessage" role="status" aria-live="polite">${esc(message || labels.ready)}</p></section>
    <section class="card data-management" aria-labelledby="dataBackupTitle"><h2 id="dataBackupTitle">Copia de seguridad</h2>
    <p>${labels.importHelp}</p><div class="data-actions">${actions.join("")}</div></section>
    <section class="card data-management" aria-labelledby="offlinePackTitle"><h2 id="offlinePackTitle">${labels.offlineTitle}</h2>
    <p>${labels.offlineHelp}</p><div class="data-actions"><label for="offlineLanguage">Idioma</label>
    <select id="offlineLanguage">${languages.map(lang => `<option value="${esc(lang)}">${esc(lang.toUpperCase())}</option>`).join("")}</select>
    <button class="btn primary" id="offlineDownload" type="button">${labels.offlineDownload}</button>
    <button class="btn" id="offlineRemove" type="button" hidden>${labels.offlineRemove}</button></div>
    <p class="muted" id="offlinePackStatus" role="status" aria-live="polite">${labels.offlineChecking}</p>
    <h3>${labels.storageTitle}</h3><p class="muted" id="storageEstimate" role="status" aria-live="polite">${labels.storageChecking}</p>
    <p class="muted">${labels.storageDisclaimer}</p><button class="btn" id="storagePersist" type="button">${labels.persistButton}</button>
    <p class="muted" id="storagePersistenceStatus" role="status" aria-live="polite"></p></section>`);
}
export function mountDataManagement(root, { store, languages = ["es"] }) {
  let message = "";
  let disposed = false;
  const draw = () => {
    if (disposed) return;
    const metrics = { ...store.getStorageMetrics(), externalChange: store.hasExternalChanges() ? store.getStorageStatus().externalChange : null };
    root.innerHTML = renderDataManagement(metrics, message, languages);
    const languageSelect = root.querySelector("#offlineLanguage");
    const packStatus = root.querySelector("#offlinePackStatus");
    const removeButton = root.querySelector("#offlineRemove");
    const updatePackStatus = async () => {
      try {
        const status = await getLanguagePackStatus(languageSelect.value);
        if (packStatus) packStatus.textContent = status.available ? labels.offlineReady : `${labels.offlineMissing} (${status.cached}/${status.total} archivos)`;
        if (removeButton) removeButton.hidden = !status.available;
      } catch (error) { if (packStatus) packStatus.textContent = `${labels.offlineError} ${error.message || error}`; }
    };
    languageSelect?.addEventListener("change", updatePackStatus);
    root.querySelector("#offlineDownload")?.addEventListener("click", async () => {
      const button = root.querySelector("#offlineDownload");
      button.disabled = true;
      if (packStatus) packStatus.textContent = labels.offlineDownloading;
      try {
        await downloadLanguagePack(languageSelect.value);
        if (packStatus) packStatus.textContent = labels.offlineDownloaded;
      } catch (error) {
        if (packStatus) packStatus.textContent = `${labels.offlineError} ${error.message || error}`;
      } finally { button.disabled = false; await updatePackStatus(); }
    });
    removeButton?.addEventListener("click", async () => {
      try {
        await removeLanguagePack(languageSelect.value);
        if (packStatus) packStatus.textContent = labels.offlineRemoved;
      } catch (error) { if (packStatus) packStatus.textContent = `${labels.offlineError} ${error.message || error}`; }
      await updatePackStatus();
    });
    updatePackStatus();
    const formatBytes = value => {
      if (!Number.isFinite(value)) return "—";
      const units = ["B", "KB", "MB", "GB", "TB"];
      let amount = value, unit = 0;
      while (amount >= 1024 && unit < units.length - 1) { amount /= 1024; unit++; }
      return `${amount.toLocaleString("es-ES", { maximumFractionDigits: 1 })} ${units[unit]}`;
    };
    const storageEstimate = root.querySelector("#storageEstimate");
    estimateStorage().then(result => {
      if (!storageEstimate) return;
      if (!result.supported) storageEstimate.textContent = labels.storageUnsupported;
      else if (!result.available) storageEstimate.textContent = labels.storageUnavailable;
      else storageEstimate.textContent = `${labels.storageUsage}: ${formatBytes(result.usage)} · ${labels.storageQuota}: ${formatBytes(result.quota)} · ${labels.storageRemaining}: ${formatBytes(result.remaining)}`;
    });
    root.querySelector("#storagePersist")?.addEventListener("click", async event => {
      const button = event.currentTarget;
      const status = root.querySelector("#storagePersistenceStatus");
      button.disabled = true;
      try {
        const result = await requestStoragePersistence();
        if (status) status.textContent = !result.supported ? labels.persistUnsupported : result.persisted ? labels.persistGranted : labels.persistDenied;
      } catch (error) {
        if (status) status.textContent = `${labels.persistDenied} ${error.message || error}`;
      } finally { button.disabled = false; }
    });
    root.querySelector("#dataExport")?.addEventListener("click", () => {
      try {
        const blob = new Blob([store.exportData()], { type: "application/json" });
        const url = URL.createObjectURL(blob), link = document.createElement("a");
        link.href = url; link.download = "naira-lingua-backup-" + new Date().toISOString().slice(0, 10) + ".json";
        document.body.append(link); link.click(); link.remove(); URL.revokeObjectURL(url);
        message = labels.exported;
      } catch (error) { message = error.message || String(error); }
      draw();
    });
    root.querySelector("#dataRefresh")?.addEventListener("click", () => {
      try { store.refreshFromStorage(); message = labels.refreshed; }
      catch (error) { message = error.message || String(error); }
      draw();
    });
    root.querySelector("#dataImportFile")?.addEventListener("change", async event => {
      const file = event.target.files?.[0]; if (!file) return;
      try {
        const raw = await file.text(); JSON.parse(raw);
        if (!globalThis.confirm(labels.confirmImport)) return;
        store.importData(raw); message = labels.imported;
      } catch (error) { message = error.message || "Selecciona un archivo JSON válido."; }
      draw();
    });
    root.querySelector("#dataRecover")?.addEventListener("click", () => {
      try { store.recoverData(); message = labels.recovered; }
      catch (error) { message = error.message || String(error); } draw();
    });
    root.querySelector("#dataDiscard")?.addEventListener("click", () => {
      if (!globalThis.confirm(labels.confirmDiscard)) return;
      try { store.discardCorruptedData(); message = labels.discarded; }
      catch (error) { message = error.message || String(error); } draw();
    });
    root.querySelector("#dataDiscardPending")?.addEventListener("click", () => {
      if (!globalThis.confirm(labels.confirmPending)) return;
      store.discardPendingWrite(); message = labels.pendingDiscarded; draw();
    });
  };
  const unsubscribe = store.subscribeExternalChanges(() => {
    message = labels.external;
    draw();
  });
  draw();
  return () => {
    disposed = true;
    unsubscribe();
  };
}
