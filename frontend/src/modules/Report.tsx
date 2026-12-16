import { useState } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { sensitivity as runSensitivity, SimulateError } from '../api/simulate'
import styles from '../styles.css?inline'
import type { Area, SensitivityResponse, SimulateResponse } from '../types'
import ReportBody from './ReportBody'

/** A self-contained page: no scripts, no external requests. */
export function reportHtml(result: SimulateResponse, area: Area, sensitivity: SensitivityResponse | null) {
  const body = renderToStaticMarkup(<ReportBody result={result} area={area} sensitivity={sensitivity} />)
  return `<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>RetrofitIQ report ${result.scenario_id}</title><style>${styles}</style></head>
<body><main><h1>RetrofitIQ impact report</h1>${body}</main></body></html>`
}

export default function Report({ result, area }: { result: SimulateResponse; area: Area }) {
  const [checked, setChecked] = useState<SensitivityResponse | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function check() {
    setBusy(true)
    setError(null)
    try {
      setChecked(await runSensitivity(result.request))
    } catch (e) {
      setError(e instanceof SimulateError ? e.message : 'The sensitivity run failed.')
    } finally {
      setBusy(false)
    }
  }

  function download() {
    const url = URL.createObjectURL(new Blob([reportHtml(result, area, checked)], { type: 'text/html' }))
    const link = document.createElement('a')
    link.href = url
    link.download = `retrofitiq-report-${result.scenario_id}.html`
    link.click()
    URL.revokeObjectURL(url)
  }

  return (
    <>
      <h2>Impact and Reporting Centre</h2>
      <div className="actions no-print">
        <button type="button" onClick={check} disabled={busy}>
          {busy ? 'Checking…' : 'Run sensitivity check'}
        </button>
        <button type="button" onClick={download}>Download report (HTML)</button>
        <button type="button" onClick={() => window.print()}>Print or save as PDF</button>
      </div>
      {error && <p className="notice warning" role="alert">{error}</p>}
      <ReportBody result={result} area={area} sensitivity={checked} />
    </>
  )
}
