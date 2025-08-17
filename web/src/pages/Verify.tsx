import { useEffect, useState } from 'react'
import axios from 'axios'

export default function Verify() {
  const api = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'
  const [email, setEmail] = useState<string>(localStorage.getItem('pending_email') || '')
  const [phone, setPhone] = useState<string>(localStorage.getItem('pending_phone') || '')
  const [code, setCode] = useState<string>('')
  const [status, setStatus] = useState<string>('')

  const sendEmail = async () => {
    if (!email) { alert('Provide email'); return }
    try {
      await axios.post(`${api}/auth/send-email-verification`, { email }, { withCredentials: true })
      setStatus('Verification email sent. Check your inbox (Mailhog in dev).')
    } catch (e: any) {
      alert(e?.response?.data?.detail || 'Failed to send email')
    }
  }
  const sendOtp = async () => {
    if (!phone) { alert('Provide phone'); return }
    try {
      await axios.post(`${api}/auth/send-phone-otp`, { phone }, { withCredentials: true })
      setStatus('OTP sent by SMS (console in dev).')
    } catch (e: any) {
      alert(e?.response?.data?.detail || 'Failed to send OTP')
    }
  }
  const verifyPhone = async () => {
    try {
      await axios.post(`${api}/auth/verify-phone`, { phone, code }, { withCredentials: true })
      alert('Phone verified. You can now login.')
      window.location.href = '/auth/login'
    } catch (e: any) {
      alert(e?.response?.data?.detail || 'Invalid code')
    }
  }

  return (
    <div className="max-w-xl mx-auto space-y-4">
      <h1 className="text-2xl font-bold text-green-700">Verify your account</h1>
      {status && <div className="text-sm text-orange-600">{status}</div>}
      <div className="space-y-2 p-3 border rounded">
        <h2 className="font-semibold">Email verification</h2>
        <input className="border p-2 w-full rounded" placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} />
        <button onClick={sendEmail} className="border px-3 py-1 rounded">Send verification email</button>
        <div className="text-xs text-gray-600">Click the link in your email. In dev, open Mailhog at http://localhost:8025</div>
      </div>
      <div className="space-y-2 p-3 border rounded">
        <h2 className="font-semibold">Phone verification</h2>
        <input className="border p-2 w-full rounded" placeholder="Phone" value={phone} onChange={e=>setPhone(e.target.value)} />
        <div className="flex gap-2">
          <button onClick={sendOtp} className="border px-3 py-1 rounded">Send OTP</button>
          <input className="border p-2 rounded" placeholder="Code" value={code} onChange={e=>setCode(e.target.value)} />
          <button onClick={verifyPhone} className="bg-green-600 text-white px-3 py-1 rounded">Verify</button>
        </div>
      </div>
      <div className="text-sm">Already verified? <a href="/auth/login" className="underline">Login</a></div>
    </div>
  )
} 