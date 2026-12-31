let cachedXlsx = null

export async function getXlsx() {
  if (!cachedXlsx) {
    const module = await import('xlsx')
    cachedXlsx = module.default || module
  }
  return cachedXlsx
}
