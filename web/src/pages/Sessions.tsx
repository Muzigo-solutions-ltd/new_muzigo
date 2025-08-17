import { useEffect, useState } from 'react'
import axios from 'axios'

export default function Sessions() {
  const [rows, setRows] = useState<any[]>([])
  const load = async () => {
    const { data } = await axios.get(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/me/security/sessions`, { withCredentials: true })
    setRows(data)
  }
  useEffect(()=>{ load() },[])
  const revokeOne = async (id: string) => {
    await axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/me/security/sessions/revoke`, { id }, { withCredentials: true })
    load()
  }
  const revokeAll = async () => {
    await axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/me/security/sessions/revoke`, {}, { withCredentials: true })
    load()
  }
  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold text-green-700 mb-4">Sessions</h1>
      <button onClick={revokeAll} className="border px-3 py-1 rounded mb-3">Revoke All</button>
      <ul className="space-y-2">
        {rows.map(r => (
          <li key={r.id} className="border rounded p-3 flex items-center gap-2">
            <div className="flex-1">{r.user_agent} — {r.ip}</div>
            <button onClick={()=>revokeOne(r.id)} className="border px-3 py-1 rounded">Revoke</button>
          </li>
        ))}
      </ul>
    </div>
  )
} 