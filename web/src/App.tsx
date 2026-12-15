import { useEffect, useRef, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import {
  ArrowUpRight,
  BookOpen,
  Check,
  ChevronDown,
  CircleAlert,
  Clock3,
  FileText,
  FolderOpen,
  HardDrive,
  History,
  Plus,
  Search,
  Upload,
  X,
} from 'lucide-react'
import { api, type DocumentInfo, type Health } from './api'
import { Distribution } from './Distribution'

const labels = {
  ready: 'Ready',
  queued: 'Queued',
  partial: 'Partial',
  needs_ocr: 'Needs OCR',
  failed: 'Failed',
}

function Status() {
  const { data, isError } = useQuery({
    queryKey: ['health'],
    queryFn: api.health,
    refetchInterval: 6000,
  })
  const healthy = !isError && data && Object.values(data).every(Boolean)
  const items: [keyof Health, string][] = [
    ['database', 'PostgreSQL'],
    ['vector', 'pgvector'],
    ['redis', 'Redis'],
    ['worker', 'PDF worker'],
  ]
  return (
    <details
      className="status"
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) e.currentTarget.open = false
      }}
    >
      <summary>
        <i className={healthy ? 'ok' : ''} />
        {isError
          ? 'Disconnected'
          : !data
            ? 'Connecting'
            : healthy
              ? 'Local workspace'
              : 'Check services'}
        <ChevronDown size={14} />
      </summary>
      <div className="services">
        {items.map(([key, title]) => (
          <div key={key}>
            {title}
            <span>{!isError && data?.[key] ? 'Online' : 'Unavailable'}</span>
          </div>
        ))}
      </div>
    </details>
  )
}

function FileRow({ doc, activity }: { doc: DocumentInfo; activity: boolean }) {
  return (
    <a className="fileRow" href={api.file(doc.id)} target="_blank" rel="noreferrer">
      <FileText size={22} />
      <div className="rowInfo">
        <strong>{doc.names[0]}</strong>
        {activity && doc.names.length > 1 && (
          <small className="aliases">Also imported as {doc.names.slice(1).join(', ')}</small>
        )}
        <small>
          {activity
            ? new Date(doc.added_at).toLocaleString()
            : doc.page_count
              ? doc.page_count + ' page' + (doc.page_count === 1 ? '' : 's')
              : 'PDF'}
        </small>
        {doc.message && <small className="warning">{doc.message}</small>}
      </div>
      <span className={'tag ' + doc.status}>{labels[doc.status]}</span>
      <ArrowUpRight size={16} />
    </a>
  )
}

function EmptyDrop({ choose }: { choose: () => void }) {
  return (
    <button className="drop" onClick={choose}>
      <span aria-hidden="true" className="papers">
        <span />
        <span />
        <span>
          <Upload size={24} />
        </span>
      </span>
      <strong>Drop PDFs here</strong>
      <span>
        or <u>browse files</u> to add course materials
      </span>
      <small>Up to 25 MB per PDF</small>
    </button>
  )
}

function Materials({ course, activity }: { course: number; activity: boolean }) {
  const client = useQueryClient()
  const key = ['documents', course]
  const docs = useQuery({
    queryKey: key,
    queryFn: () => api.documents(course),
    refetchInterval: (q) => (q.state.data?.some((doc) => doc.status === 'queued') ? 1200 : 8000),
  })
  const [text, setText] = useState('')
  const [query, setQuery] = useState('')
  const [busy, setBusy] = useState(false)
  const [over, setOver] = useState(false)
  const [notice, setNotice] = useState<{ text: string; error: boolean }>()
  const fileRef = useRef<HTMLInputElement>(null)
  const searchRef = useRef<HTMLInputElement>(null)
  useEffect(() => {
    const timer = window.setTimeout(() => setQuery(text.trim()), 225)
    return () => window.clearTimeout(timer)
  }, [text])
  useEffect(() => {
    function shortcut(e: KeyboardEvent) {
      if (e.key === '/' && e.target !== searchRef.current && !activity) {
        e.preventDefault()
        searchRef.current?.focus()
      }
    }
    document.addEventListener('keydown', shortcut)
    return () => document.removeEventListener('keydown', shortcut)
  }, [activity])
  const hits = useQuery({
    queryKey: [
      'search',
      course,
      query,
      docs.data?.filter((d) => d.status === 'ready' || d.status === 'partial').map((d) => d.id),
    ],
    queryFn: () => api.search(course, query),
    enabled: !!query && !activity,
  })
  const files = docs.data ?? []
  const choose = () => {
    if (!busy) fileRef.current?.click()
  }
  async function upload(input: File[]) {
    if (busy || !input.length) return
    setText('')
    setBusy(true)
    setNotice(undefined)
    let duplicates = 0,
      added = 0
    const errors: string[] = []
    for (const file of input) {
      try {
        if (file.size > 25 * 1024 ** 2) throw new Error('Limit is 25 MB per file.')
        const result = await api.upload(course, file)
        if (result.duplicate) duplicates++
        else added++
      } catch (e) {
        errors.push(file.name + ' — ' + (e instanceof Error ? e.message : 'Upload failed.'))
      }
    }
    await client.invalidateQueries({ queryKey: key })
    setNotice({
      error: !!errors.length,
      text: [
        added ? added + ' added for processing.' : '',
        duplicates ? duplicates + ' already in your library.' : '',
        ...errors,
      ]
        .filter(Boolean)
        .join(' '),
    })
    setBusy(false)
  }
  const searching = !activity && !!text.trim()
  const pages = files.reduce((n, d) => n + (d.page_count ?? 0), 0)
  return (
    <section
      className={over ? 'over' : ''}
      onDragOver={(e) => {
        e.preventDefault()
        setOver(true)
      }}
      onDragLeave={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget as Node | null)) setOver(false)
      }}
      onDrop={(e) => {
        e.preventDefault()
        setOver(false)
        void upload([...e.dataTransfer.files])
      }}
    >
      <div className="toolbar">
        <h2>{activity ? 'Import history' : 'Materials'}</h2>
        {!activity && (
          <label className="search">
            <Search size={16} />
            <input
              type="search"
              ref={searchRef}
              aria-label="Search page text"
              placeholder="Search pages"
              value={text}
              maxLength={120}
              onChange={(e) => setText(e.target.value)}
            />
            {!text && <kbd>/</kbd>}
          </label>
        )}
        <input
          hidden
          type="file"
          aria-label="Select PDFs"
          accept=".pdf,application/pdf"
          multiple
          ref={fileRef}
          onChange={(e) => {
            void upload(Array.from(e.target.files ?? []))
            e.target.value = ''
          }}
        />
        <button className="import" disabled={busy} onClick={choose}>
          <Plus size={17} />
          {busy ? 'Importing…' : 'Import PDFs'}
        </button>
      </div>
      {notice && (
        <div className="notice" role="status">
          {notice.error ? <CircleAlert size={17} /> : <Check size={17} />}
          <span>{notice.text}</span>
          <button aria-label="Dismiss" onClick={() => setNotice(undefined)}>
            <X size={16} />
          </button>
        </div>
      )}
      {docs.isError ? (
        <p role="alert">
          Library unavailable. <button onClick={() => docs.refetch()}>Try again</button>
        </p>
      ) : docs.isPending ? (
        <p>Opening library…</p>
      ) : searching ? (
        <div className="results">
          {query !== text.trim() || hits.isLoading ? (
            <p>Searching…</p>
          ) : hits.isError ? (
            <p>Couldn’t search the library.</p>
          ) : hits.data?.length ? (
            hits.data.map((hit) => (
              <a
                key={hit.document_id + '-' + hit.page}
                href={api.file(hit.document_id) + '#page=' + hit.page}
                target="_blank"
                rel="noreferrer"
              >
                <strong>
                  {hit.name} · p. {hit.page} <ArrowUpRight size={14} />
                </strong>
                <span>{hit.snippet}</span>
              </a>
            ))
          ) : (
            <p>No matching text on indexed pages.</p>
          )}
          {hits.data?.length === 50 && (
            <p>Showing the first 50 results. Narrow your search to see more.</p>
          )}
        </div>
      ) : files.length ? (
        files.map((doc) => <FileRow key={doc.id} doc={doc} activity={activity} />)
      ) : activity ? (
        <p className="empty">
          <History /> No PDFs imported yet.
        </p>
      ) : (
        <EmptyDrop choose={choose} />
      )}
      <footer>
        <span>
          <HardDrive size={14} />
          Files stay on this Mac
        </span>
        {!!files.length && (
          <span>
            {files.length} {files.length === 1 ? 'document' : 'documents'} · {pages}{' '}
            {pages === 1 ? 'page' : 'pages'}
          </span>
        )}
      </footer>
    </section>
  )
}

export default function App() {
  const courses = useQuery({ queryKey: ['courses'], queryFn: api.courses })
  const [activity, setActivity] = useState(false)
  const course = courses.data?.[0]
  return (
    <>
      <header>
        <div className="top">
          <div className="brand">
            <svg width="28" height="28" viewBox="0 0 32 32" fill="none" aria-hidden="true">
              {[0, 60, 120].map((r) => (
                <ellipse
                  key={r}
                  cx="16"
                  cy="16"
                  rx="6"
                  ry="14"
                  stroke="currentColor"
                  strokeWidth="1.5"
                  transform={'rotate(' + r + ' 16 16)'}
                />
              ))}
              <circle cx="16" cy="16" r="2.25" fill="currentColor" />
            </svg>
            CanvasGPT
          </div>
          <nav>
            <button aria-pressed={!activity} onClick={() => setActivity(false)}>
              <BookOpen />
              Library
            </button>
            <button aria-pressed={activity} onClick={() => setActivity(true)}>
              <Clock3 />
              Imports
            </button>
          </nav>
          <Status />
        </div>
      </header>
      <main>
        <div className="hero">
          <Distribution />
          <div className="title">
            <div className="eyebrow">
              <FolderOpen size={15} />
              Course library
            </div>
            <h1>{course?.name ?? (courses.isPending ? 'Loading…' : 'Library')}</h1>
          </div>
        </div>
        {course ? (
          <Materials course={course.id} activity={activity} />
        ) : (
          !courses.isPending && (
            <p role="alert">
              Couldn’t load your course.{' '}
              <button onClick={() => courses.refetch()}>Reconnect</button>
            </p>
          )
        )}
      </main>
    </>
  )
}
