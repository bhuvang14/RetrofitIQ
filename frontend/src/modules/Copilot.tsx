import { useEffect, useState, type FormEvent } from 'react'
import { askCopilot, copilotStatus, SimulateError, USE_MOCK } from '../api/simulate'
import type { CopilotReply, SimulateResponse } from '../types'

export const QUESTIONS = [
  'Which assets are most vulnerable?',
  'What happens with more rainfall?',
  'Which facilities lose road access?',
  'What is the best intervention within the budget?',
  'Why is the top choke point a bottleneck?',
]

export default function Copilot({ result }: { result: SimulateResponse }) {
  const [status, setStatus] = useState<{ available: boolean; message: string; token_required?: boolean } | null>(null)
  const [code, setCode] = useState('')
  const [question, setQuestion] = useState('')
  const [asked, setAsked] = useState('')
  const [answer, setAnswer] = useState<CopilotReply | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let current = true
    copilotStatus().then(
      (found) => current && setStatus(found),
      (e) => current && setStatus({ available: false, message: e.message }),
    )
    return () => {
      current = false
    }
  }, [])

  const ask = async (text: string) => {
    setQuestion(text)
    setAsked(text)
    setAnswer(null)
    setError(null)
    setBusy(true)
    try {
      setAnswer(await askCopilot(text, result.request, code.trim()))
    } catch (e) {
      setError(e instanceof SimulateError ? e.message : 'The copilot request failed.')
    } finally {
      setBusy(false)
    }
  }
  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (question.trim()) void ask(question.trim())
  }
  const blocked = busy || USE_MOCK || !status?.available

  return (
    <>
      <h2>Copilot</h2>
      <p className="hint">
        A language model that can only call the model tools listed with each answer. It explains their results;
        it does not calculate. Check important figures against the other modules. Scenario{' '}
        <code>{result.run_id}</code>.
      </p>
      {status && !status.available && (
        <p className="notice warning" role="status">
          Copilot unavailable: {status.message} All other modules work without it.
        </p>
      )}
      <div className="card">
        {status?.available && status.token_required && (
          <label>
            Demo access code{' '}
            <input type="password" autoComplete="off" value={code} onChange={(e) => setCode(e.target.value)} />
          </label>
        )}
        <p className="actions">
          {QUESTIONS.map((q) => (
            <button key={q} type="button" disabled={blocked} onClick={() => ask(q)}>{q}</button>
          ))}
        </p>
        <form onSubmit={submit}>
          <label>
            Your question{' '}
            <input type="text" className="question" maxLength={500} value={question}
              onChange={(e) => setQuestion(e.target.value)} />
          </label>{' '}
          <button type="submit" disabled={blocked || !question.trim()}>Ask</button>
        </form>
      </div>
      {busy && <p className="notice" role="status">Asking…</p>}
      {error && <p className="notice warning" role="alert">{error}</p>}
      {answer && (
        <div className="card" data-testid="copilot-answer">
          <h3>{asked}</h3>
          {answer.answer
            ? <p className="answer">{answer.answer}</p>
            : <p className="notice warning">{answer.message}</p>}
          <p className="hint">
            Based on scenario <code>{answer.run_id}</code>
            {answer.run_id === result.run_id ? ', the same result as the dashboard.' : ', which differs from the one on screen.'}
          </p>
          <h4>Tool calls ({answer.tool_calls.length})</h4>
          {answer.tool_calls.length === 0 && <p className="hint">None. Nothing above comes from the model results.</p>}
          {answer.tool_calls.map((call, i) => (
            <details key={i}>
              <summary>
                <code>{call.tool}({JSON.stringify(call.arguments)})</code>{call.is_error && ' · rejected'}
              </summary>
              <pre>{JSON.stringify(call.result, null, 2)}</pre>
            </details>
          ))}
        </div>
      )}
    </>
  )
}
