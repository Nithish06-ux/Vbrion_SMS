import { useState, type FormEvent } from 'react'
import { Button } from '../../components/ui/button'
import api from '../../api/axiosClient'

interface School {
  id?: string
  display_name: string
  education_board: string
  school_code: string
  subscription_plan: string
  status: string
  modules: string[]
}

export default function SchoolEditor({ school, modules, close }: {
  school: Partial<School>, modules: string[], close: (saved: boolean) => void
}) {
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    if (school.id && !window.confirm('Apply subscription, access and module changes for this school?')) return
    const body = { ...Object.fromEntries(data), modules: data.getAll('modules') }
    setBusy(true)
    try {
      if (school.id) await api.put('/platform/schools/' + school.id, body)
      else await api.post('/platform/schools', body)
      close(true)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'School could not be saved.')
      setBusy(false)
    }
  }
  const input = 'mt-1 w-full rounded-lg border border-slate-300 p-2'
  return <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/50 p-4">
    <form onSubmit={save} role="dialog" aria-modal="true" aria-label="School settings"
      className="max-h-[90vh] w-full max-w-xl space-y-4 overflow-y-auto rounded-2xl bg-white p-6 text-sm">
      <h2 className="text-lg font-semibold">{school.id ? 'Manage school' : 'Create school'}</h2>
      <label className="block">School name<input className={input} name="display_name" required minLength={2} defaultValue={school.display_name}/></label>
      {!school.id && <div className="grid grid-cols-2 gap-3">
        <label>School code<input className={input} name="school_code" required pattern="[a-z0-9][a-z0-9_]{1,29}"/></label>
        <label>Board<select className={input} name="education_board">
          {['CBSE','ICSE','STATE','IB','CAMBRIDGE','OTHER'].map(b => <option key={b}>{b}</option>)}
        </select></label>
      </div>}
      <div className="grid grid-cols-2 gap-3">
        <label>Subscription<input className={input} required name="subscription_plan" defaultValue={school.subscription_plan || 'basic'}/></label>
        <label>Status<select className={input} name="status" defaultValue={school.status}>
          {['active','suspended','inactive'].map(s => <option key={s}>{s}</option>)}
        </select></label>
      </div>
      <fieldset className="grid grid-cols-2 gap-2">
        <legend className="mb-2 font-semibold">Enabled modules</legend>
        {modules.map(m => <label key={m} className="capitalize">
          <input type="checkbox" name="modules" defaultChecked={school.modules?.includes(m)} value={m}/> {m.replaceAll('_',' ')}
        </label>)}
      </fieldset>
      {error && <p role="alert" className="text-rose-700">{error}</p>}
      <div className="flex justify-end gap-3">
        <Button className="px-4 py-2" variant="outline" type="button" onClick={() => close(false)}>Cancel</Button>
        <Button className="px-4 py-2" disabled={busy}>{busy ? 'Saving?' : 'Save school'}</Button>
      </div>
    </form>
  </div>
}
