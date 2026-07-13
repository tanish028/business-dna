// Every analysis run (one or more uploaded CSVs) is scoped by a session_id
// so that concurrent demo users / uploads never share state. See
// docs/IMPLEMENTATION_PLAN.md, "No session/dataset scoping on API endpoints."
const STORAGE_KEY = 'businessdna_session_id'

export function getSessionId() {
  return window.localStorage.getItem(STORAGE_KEY)
}

export function setSessionId(sessionId) {
  window.localStorage.setItem(STORAGE_KEY, sessionId)
}

export function clearSessionId() {
  window.localStorage.removeItem(STORAGE_KEY)
}
