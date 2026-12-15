import { afterEach, expect, it, vi } from 'vitest'
import '@testing-library/jest-dom/vitest'
import { act, cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import App from './App'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const doc = {
  id: 'a',
  names: ['Lecture.pdf'],
  status: 'ready',
  page_count: 2,
  added_at: '2026-12-01T12:00:00Z',
  message: null,
}

function openLibrary(documents: unknown[], post = { ...doc, duplicate: false }) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (path: string, options?: RequestInit) => {
      if (options?.method === 'POST') return Response.json(post)
      if (path === '/api/health')
        return Response.json({ database: true, redis: true, worker: true, vector: true })
      if (path === '/api/courses') return Response.json([{ id: 1, name: 'Probability' }])
      if (path.includes('/search?'))
        return Response.json([
          { document_id: 'a', name: 'Lecture.pdf', page: 2, snippet: 'Conditional probability' },
        ])
      return Response.json(documents)
    }),
  )
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>,
  )
  return client
}

it('offers an empty library and reports an existing import', async () => {
  openLibrary([], { ...doc, duplicate: true })
  expect(await screen.findByText(/drop PDFs here/i)).toBeVisible()
  await userEvent.upload(
    screen.getByLabelText('Select PDFs'),
    new File(['data'], 'Lecture.pdf', { type: 'application/pdf' }),
  )
  expect(await screen.findByText(/already in your library/i)).toBeVisible()
})

it('keeps failed and queued files visible', async () => {
  openLibrary([
    { ...doc, status: 'queued' },
    { ...doc, id: 'b', names: ['Bad.pdf'], status: 'failed', message: 'Could not read this file.' },
  ])
  expect(await screen.findByText('Queued')).toBeVisible()
  expect(screen.getByText('Could not read this file.')).toBeVisible()
})

it('opens the matched page of the source', async () => {
  openLibrary([doc])
  await userEvent.type(await screen.findByRole('searchbox'), 'conditional')
  const hit = await screen.findByText('Conditional probability')
  expect(hit.closest('a')).toHaveAttribute('href', '/api/documents/a/file#page=2')
})

it('keeps page hits cached when a status poll returns the same documents', async () => {
  const client = openLibrary([doc])
  await userEvent.type(await screen.findByRole('searchbox'), 'conditional')
  await screen.findByText('Conditional probability')
  await act(async () => {
    await client.refetchQueries({ queryKey: ['documents'] })
    await new Promise((done) => setTimeout(done, 10))
  })
  expect(client.getQueryCache().findAll({ queryKey: ['search', 1, 'conditional'] })).toHaveLength(1)
})

it('shows alternate filenames for a renamed duplicate in Imports', async () => {
  openLibrary([{ ...doc, names: ['Lecture.pdf', 'Week 1.pdf'] }])
  await userEvent.click(await screen.findByRole('button', { name: 'Imports' }))
  expect(await screen.findByText(/Week 1.pdf/)).toBeVisible()
})
