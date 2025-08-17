import { useEffect, useState } from 'react'
import axios from 'axios'

export default function VerifyEmail() {
  const [status, setStatus] = useState<'pending'|'ok'|'error'>('pending')
  useEffect(()=>{
    const params = new URLSearchParams(window.location.search)
    const token = params.get('token')
    if (!token) { setStatus('error'); return }
    axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/auth/verify-email`, { token }, { withCredentials: true })
      .then(()=> setStatus('ok'))
      .catch(()=> setStatus('error'))
  },[])
  if (status==='pending') return <div>Verifying...</div>
  if (status==='ok') return <div className="text-green-700">Email verified. <a className="underline" href="/auth/login">Login</a></div>
  return <div className="text-red-600">Invalid or expired token.</div>
} 