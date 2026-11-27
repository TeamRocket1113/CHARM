// MVP: profile picture stored in the browser only (localStorage), so it
// won't sync across devices/browsers. If you want it persisted
// server-side instead, that needs one new column on HealthProfile (or a
// dedicated table) plus an upload endpoint — say the word and I'll wire it up.
const PFP_KEY = "charm_pfp";

export function getAvatar(): string | null {
  return localStorage.getItem(PFP_KEY);
}

export function setAvatar(dataUrl: string | null): void {
  if (dataUrl) localStorage.setItem(PFP_KEY, dataUrl);
  else localStorage.removeItem(PFP_KEY);
  window.dispatchEvent(new Event("charm:avatar-changed"));
}
