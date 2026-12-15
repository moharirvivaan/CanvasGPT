export type Health = { database: boolean; vector: boolean; worker: boolean; redis: boolean }
export type Course = { id: number; name: string }
export type DocumentInfo = {
  id: string
  names: string[]
  page_count: number | null
  status: 'queued' | 'ready' | 'partial' | 'needs_ocr' | 'failed'
  message: string | null
  added_at: string
  duplicate: boolean
}
export type Hit = { document_id: string; name: string; page: number; snippet: string }

async function get<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch('/api' + url, options)
  if (!response.ok) {
    const data = await response.json().catch(() => null)
    throw new Error(typeof data?.detail === 'string' ? data.detail : 'Could not reach the library.')
  }
  return response.json()
}

export const api = {
  health: () => get<Health>('/health'),
  courses: () => get<Course[]>('/courses'),
  documents: (course: number) => get<DocumentInfo[]>('/courses/' + course + '/documents'),
  file: (id: string) => '/api/documents/' + id + '/file',
  search: (course: number, q: string) =>
    get<Hit[]>('/courses/' + course + '/search?' + new URLSearchParams({ q })),
  upload: (course: number, file: File) => {
    const data = new FormData()
    data.set('file', file)
    return get<DocumentInfo>('/courses/' + course + '/documents', {
      method: 'POST',
      body: data,
      headers: { 'X-CanvasGPT': 'library' },
    })
  },
}
