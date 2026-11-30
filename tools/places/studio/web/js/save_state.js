// What the save line says (main.js saveState), and the rule that a save is stored only on the server's word.
export const NOT_STORED = new Set(['failed', 'conflict']);

// The state the line moves to: once a save was not stored, an edit or a retry never hides it; only a store does.
export function nextSaveState(cur, next) {
  if (NOT_STORED.has(cur) && (next === 'unsaved' || next === 'saving')) return cur;
  return next;
}

// A save's answer: stored only with a revision in it. {stored, conflict, error}
export function readSaveAnswer(status, j) {
  if (status === 409) return { stored: false, conflict: true, error: j?.error || 'refused' };
  if (status < 200 || status >= 300) return { stored: false, error: j?.error || `the build machine answered ${status}` };
  if (!j || typeof j.rev !== 'number') return { stored: false, error: 'the build machine did not confirm it stored the save' };
  return { stored: true };
}
