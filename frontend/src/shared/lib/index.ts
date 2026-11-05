/** Joint une URL de base et un chemin sans doubler ni perdre la barre oblique. */
export function joinUrl(base: string, path: string): string {
  return `${base.replace(/\/+$/, '')}/${path.replace(/^\/+/, '')}`
}
