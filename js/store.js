const NS = "naira-lingua:progress:v1";
const THEME_KEY = "naira-lingua-theme";
const RECOVERY_KEY = NS + ":recovery";
const EMPTY = { ui: { lang: null, translit: true }, lastPair: null, pairs: {} };

export class StorageConflictError extends Error {
  constructor(message = "Los datos cambiaron en otra pestaña. Recarga antes de volver a guardar.") {
    super(message);
    this.name = "StorageConflictError";
  }
}

export class StorageQuotaError extends Error {
  constructor(message = "No queda espacio suficiente para guardar el progreso. Exporta la copia pendiente y libera espacio.") {
    super(message);
    this.name = "StorageQuotaError";
  }
}

export class StorageRecoveryError extends Error {
  constructor(message = "El almacenamiento contiene datos que requieren recuperación.") {
    super(message);
    this.name = "StorageRecoveryError";
  }
}

export function memoryStorage() {
  const map = new Map();
  return {
    getItem: key => map.has(key) ? map.get(key) : null,
    setItem: (key, value) => map.set(key, String(value)),
    removeItem: key => map.delete(key)
  };
}

export function defaultStorage() {
  try {
    if (typeof localStorage !== "undefined") {
      const probe = NS + ":probe";
      localStorage.setItem(probe, "1");
      localStorage.removeItem(probe);
      return localStorage;
    }
  } catch (_) {}
  return memoryStorage();
}

function clone(value) {
  return typeof structuredClone === "function"
    ? structuredClone(value)
    : JSON.parse(JSON.stringify(value));
}

function normalizeState(data) {
  if (!data || typeof data !== "object" || Array.isArray(data)) {
    throw new TypeError("El archivo de progreso no contiene un objeto válido.");
  }
  if (data.pairs !== undefined && (!data.pairs || typeof data.pairs !== "object" || Array.isArray(data.pairs))) {
    throw new TypeError("La estructura de pares lingüísticos no es válida.");
  }
  const pairs = {};
  for (const [key, value] of Object.entries(data.pairs || {})) {
    if (!value || typeof value !== "object" || Array.isArray(value)) {
      throw new TypeError("Se encontró un par lingüístico no válido: " + key);
    }
    pairs[key] = {
      known: Array.isArray(value.known) ? value.known : [],
      review: Array.isArray(value.review) ? value.review : [],
      correct: Number(value.correct) || 0,
      wrong: Number(value.wrong) || 0,
      ...value,
      schedules: value.schedules && typeof value.schedules === "object" ? value.schedules : {},
      lessons: value.lessons && typeof value.lessons === "object" ? value.lessons : {}
    };
  }
  return {
    ...clone(EMPTY),
    ...data,
    ui: { ...EMPTY.ui, ...(data.ui || {}) },
    pairs
  };
}

export function createStore(storage, options = {}) {
  let corrupted = false;
  let storageMode = "persistent";
  let lastStorageError = null;
  let baselineRaw = null;
  let pendingWrite = null;
  let externalChange = null;
  const listeners = new Set();
  const eventTarget = options.eventTarget ?? (typeof globalThis.addEventListener === "function" ? globalThis : null);
  let storageListener = null;

  function notifyExternalChange(detail) {
    if (!detail || (detail.key !== null && detail.key !== NS && detail.key !== RECOVERY_KEY)) return;
    if (detail.key === NS && detail.newValue === baselineRaw) return;
    externalChange = { key: detail.key, observedAt: Date.now() };
    const snapshot = { ...externalChange };
    for (const listener of listeners) listener(snapshot);
  }

  function handleStorageEvent(event) {
    notifyExternalChange({ key: event.key, newValue: event.newValue });
  }

  function subscribeExternalChanges(callback) {
    if (typeof callback !== "function") throw new TypeError("El listener debe ser una función.");
    listeners.add(callback);
    if (!storageListener && eventTarget?.addEventListener) {
      storageListener = handleStorageEvent;
      eventTarget.addEventListener("storage", storageListener);
    }
    return () => {
      listeners.delete(callback);
      if (listeners.size === 0 && storageListener) {
        eventTarget.removeEventListener?.("storage", storageListener);
        storageListener = null;
      }
    };
  }

  function hasExternalChanges() { return externalChange !== null; }

  function refreshFromStorage() {
    if (pendingWrite) throw new StorageQuotaError("Hay cambios pendientes. Expórtalos o descártalos antes de actualizar desde otra pestaña.");
    if (corrupted) throw new StorageRecoveryError("Recupera los datos dañados antes de actualizar.");
    const raw = storage.getItem(NS);
    const state = raw ? normalizeState(JSON.parse(raw)) : clone(EMPTY);
    baselineRaw = raw;
    externalChange = null;
    return clone(state);
  }

  function dispose() {
    if (storageListener) eventTarget.removeEventListener?.("storage", storageListener);
    storageListener = null;
    listeners.clear();
  }

  function readAll() {
    if (corrupted) return clone(EMPTY);
    let raw;
    try {
      raw = storage.getItem(NS);
      baselineRaw = raw;
      if (!raw) return clone(EMPTY);
      return normalizeState(JSON.parse(raw));
    } catch (error) {
      if (error instanceof SyntaxError || error instanceof TypeError) {
        corrupted = true;
        try {
          if (raw != null) storage.setItem(RECOVERY_KEY, raw);
        } catch (backupError) {
          lastStorageError = backupError;
        }
        lastStorageError = error;
        return clone(EMPTY);
      }
      lastStorageError = error;
      storageMode = "memory-or-unavailable";
      return clone(EMPTY);
    }
  }

  function save(state) {
    if (corrupted) throw new StorageRecoveryError();
    if (pendingWrite) throw new StorageQuotaError("Hay cambios pendientes de exportar. Exporta esos datos o descártalos antes de continuar.");
    if (externalChange) throw new StorageConflictError("Otra pestaña ha modificado el progreso. Actualiza los datos antes de guardar.");
    const currentRaw = storage.getItem(NS);
    if (currentRaw !== baselineRaw) {
      lastStorageError = new StorageConflictError();
      throw lastStorageError;
    }
    const serialized = JSON.stringify(state);
    try {
      storage.setItem(NS, serialized);
      baselineRaw = serialized;
      externalChange = null;
    } catch (error) {
      lastStorageError = error;
      if (error?.name === "QuotaExceededError" || error?.name === "NS_ERROR_DOM_QUOTA_REACHED" || error?.code === 22 || error?.code === 1014) {
        pendingWrite = serialized;
        throw new StorageQuotaError();
      }
      throw error;
    }
  }

  const pairKey = (a, b) => a + ">" + b;
  function ensure(state, a, b) {
    const key = pairKey(a, b);
    if (!state.pairs[key]) state.pairs[key] = { known: [], review: [], correct: 0, wrong: 0, schedules: {}, lessons: {} };
    state.pairs[key].schedules ||= {};
    state.pairs[key].lessons ||= {};
    return state.pairs[key];
  }

  function reviewCard(src, tgt, id, grade, now = Date.now(), contentVersion = null) {
    const state = readAll(), pair = ensure(state, src, tgt);
    const previous = pair.schedules[id] || { repetitions: 0, interval: 0, ease: 2.5 };
    const changed = Boolean(contentVersion && previous.contentVersion && previous.contentVersion !== contentVersion);
    const old = changed ? { repetitions: 0, interval: 0, ease: 2.5 } : previous;
    const quality = Math.max(0, Math.min(5, Math.round(Number(grade))));
    let repetitions = old.repetitions || 0, interval, ease = old.ease || 2.5;
    if (quality < 3) { repetitions = 0; interval = 1; }
    else { repetitions++; interval = repetitions === 1 ? 1 : repetitions === 2 ? 6 : Math.max(1, Math.round((old.interval || 6) * ease)); }
    ease = Math.max(1.3, ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)));
    pair.schedules[id] = {
      repetitions, interval, ease: Number(ease.toFixed(2)),
      dueAt: now + interval * 86400000, lastReviewedAt: now,
      lastGrade: quality, contentVersion: contentVersion || previous.contentVersion || null
    };
    if (quality >= 3) {
      pair.review = pair.review.filter(item => item !== id);
      if (!pair.known.includes(id)) pair.known.push(id);
    } else {
      pair.known = pair.known.filter(item => item !== id);
      if (!pair.review.includes(id)) pair.review.push(id);
    }
    save(state);
    return pair.schedules[id];
  }

  function getLessonProgress(src, tgt, id) {
    const pair = readAll().pairs[pairKey(src, tgt)];
    return clone(pair?.lessons?.[id] || { answers: {}, answered: 0, correct: 0, total: 0, completed: false });
  }

  function recordLessonAnswer(src, tgt, lessonId, questionId, selected, isCorrect, total) {
    const state = readAll(), pair = ensure(state, src, tgt);
    const old = pair.lessons[lessonId] || { answers: {}, answered: 0, correct: 0, total: 0, completed: false };
    if (old.answers[questionId]) return old;
    old.answers[questionId] = { selected: String(selected), correct: Boolean(isCorrect), answeredAt: Date.now() };
    old.answered = Object.keys(old.answers).length;
    old.correct = Object.values(old.answers).filter(answer => answer.correct).length;
    old.total = Number(total) || old.total || 0;
    old.completed = old.total > 0 && old.answered >= old.total;
    old.updatedAt = Date.now();
    pair.lessons[lessonId] = old;
    save(state);
    return clone(old);
  }

  function getTheme() {
    try { return storage.getItem(THEME_KEY); }
    catch (error) { lastStorageError = error; return null; }
  }
  function setTheme(theme) {
    if (!["light", "dark"].includes(theme)) throw new TypeError("Tema no válido.");
    try { storage.setItem(THEME_KEY, theme); }
    catch (error) { lastStorageError = error; throw error; }
  }

  function exportData() {
    if (corrupted) throw new StorageRecoveryError("Recupera los datos dañados antes de exportar.");
    const state = pendingWrite ? normalizeState(JSON.parse(pendingWrite)) : readAll();
    return JSON.stringify({ schemaVersion: 1, exportedAt: new Date().toISOString(), state }, null, 2);
  }

  function hasPendingWrite() { return pendingWrite !== null; }
  function discardPendingWrite() { pendingWrite = null; }

  function importData(serialized) {
    const payload = typeof serialized === "string" ? JSON.parse(serialized) : serialized;
    const state = normalizeState(payload?.state ?? payload);
    const previousPending = pendingWrite;
    const encoded = JSON.stringify(state);
    pendingWrite = null;
    try {
      if (corrupted) {
        storage.setItem(NS, encoded);
        baselineRaw = encoded;
        corrupted = false;
      } else {
        save(state);
      }
    } catch (error) {
      pendingWrite = previousPending;
      lastStorageError = error;
      throw error;
    }
    try { storage.removeItem(RECOVERY_KEY); } catch (error) { lastStorageError = error; }
    return clone(state);
  }

  function recoverData() {
    const raw = storage.getItem(RECOVERY_KEY);
    if (!raw) throw new StorageRecoveryError("No hay una copia de recuperación disponible.");
    const state = normalizeState(JSON.parse(raw));
    storage.setItem(NS, JSON.stringify(state));
    storage.removeItem(RECOVERY_KEY);
    corrupted = false;
    lastStorageError = null;
    return clone(state);
  }

  function discardCorruptedData() {
    try { storage.removeItem(NS); storage.removeItem(RECOVERY_KEY); }
    catch (error) { lastStorageError = error; throw error; }
    corrupted = false;
    lastStorageError = null;
  }

  function getStorageMetrics() {
    let serialized = "";
    try { serialized = storage.getItem(NS) || ""; }
    catch (error) { lastStorageError = error; }
    return {
      bytes: typeof TextEncoder === "function" ? new TextEncoder().encode(serialized).length : serialized.length * 2,
      characters: serialized.length,
      mode: storageMode,
      corrupted,
      pendingWrite: pendingWrite !== null,
      recoveryAvailable: (() => { try { return storage.getItem(RECOVERY_KEY) != null; } catch (_) { return false; } })(),
      lastError: lastStorageError ? String(lastStorageError.message || lastStorageError) : null
    };
  }

  return {
    _storage: storage,
    getState: readAll,
    getPair(a, b) { return readAll().pairs[pairKey(a, b)] ?? null; },
    setUiLang(lang) { const state = readAll(); state.ui.lang = lang; save(state); },
    setShowTranslit(on) { const state = readAll(); state.ui.translit = Boolean(on); save(state); },
    showTranslit() { return readAll().ui.translit !== false; },
    setLastPair(src, tgt) { const state = readAll(); state.lastPair = { src, tgt }; save(state); },
    reviewCard,
    dueCards(src, tgt, now = Date.now()) { const pair = readAll().pairs[pairKey(src, tgt)]; return pair ? Object.values(pair.schedules || {}).filter(item => item.dueAt <= now).length : 0; },
    markKnown(a, b, id) { reviewCard(a, b, id, 4); },
    markReview(a, b, id) { reviewCard(a, b, id, 1); },
    recordQuiz(a, b, ok) { const state = readAll(), pair = ensure(state, a, b); if (ok) pair.correct++; else pair.wrong++; save(state); },
    getLessonProgress, recordLessonAnswer,
    resetPair(a, b) { const state = readAll(); delete state.pairs[pairKey(a, b)]; save(state); },
    getTheme, setTheme, exportData, importData, recoverData, discardCorruptedData, getStorageMetrics, hasPendingWrite, discardPendingWrite,
    getStorageStatus() { return { corrupted, pendingWrite: pendingWrite !== null, externalChange: externalChange ? { ...externalChange } : null, mode: storageMode, lastError: lastStorageError ? String(lastStorageError.message || lastStorageError) : null }; },
    subscribeExternalChanges, hasExternalChanges, refreshFromStorage, dispose
  };
}
