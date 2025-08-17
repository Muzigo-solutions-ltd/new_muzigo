import { useEffect, useState } from 'react'
import axios from 'axios'

export default function AdminReviews() {
  const [rows, setRows] = useState<any[]>([])
  const load = async () => {
    const { data } = await axios.get(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/admin/reviews`, { withCredentials: true })
    setRows(data)
  }
  useEffect(()=>{ load() },[])
  const decide = async (id: string, decision: 'approved'|'rejected') => {
    await axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/admin/reviews/${id}/decision`, { decision }, { withCredentials: true })
    await load()
  }
  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold text-green-700 mb-4">Admin Reviews</h1>
      <ul className="space-y-2">
        {rows.map(r => (
          <li key={r.id} className="border rounded p-3 flex items-center gap-2">
            <div className="flex-1">#{r.id} — user {r.subject_user_id}</div>
            <button onClick={()=>decide(r.id,'approved')} className="border px-3 py-1 rounded">Approve</button>
            <button onClick={()=>decide(r.id,'rejected')} className="border px-3 py-1 rounded">Reject</button>
          </li>
        ))}
      </ul>
    </div>
  )
} 