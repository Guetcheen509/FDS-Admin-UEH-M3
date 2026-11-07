/** Seulement un chemin de ce site (jamais `//autre-site` ni une adresse complète). */
export function safeNextPath(value: string | null): string | null {
  return value && value.startsWith('/') && !value.startsWith('//') && !value.startsWith('/\\') ? value : null
}
