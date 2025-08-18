import { useEffect, useRef, useState } from 'react'
import axios from 'axios'

export default function TruckerKyc() {
  const [form, setForm] = useState({ id_type: 'national_id', id_number: '', id_country: '', id_expiry: '', id_front_url: '', id_back_url: '', selfie_url: '' })
  const [status, setStatus] = useState<string>('')
  const videoRef = useRef<HTMLVideoElement>(null)
  const [stream, setStream] = useState<MediaStream | null>(null)

  const base = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'
  useEffect(()=>{
    (async ()=>{
      try {
        const { data } = await axios.get(`${base}/kyc/trucker`, { withCredentials: true })
        if (data && data.status && data.status !== 'none') {
          setStatus(data.status)
          setForm({
            id_type: data.id_type || 'national_id',
            id_number: data.id_number || '',
            id_country: data.id_country || '',
            id_expiry: data.id_expiry || '',
            id_front_url: data.id_front_url || '',
            id_back_url: data.id_back_url || '',
            selfie_url: data.selfie_url || '',
          })
        }
      } catch {}
    })()
    return ()=>{ stream?.getTracks().forEach(t=>t.stop()) }
  },[base, stream])

  const startCamera = async () => {
    const s = await navigator.mediaDevices.getUserMedia({ video: true })
    setStream(s)
    if (videoRef.current) videoRef.current.srcObject = s
  }
  const captureSelfie = async () => {
    if (!videoRef.current) return
    const canvas = document.createElement('canvas')
    canvas.width = videoRef.current.videoWidth
    canvas.height = videoRef.current.videoHeight
    const ctx = canvas.getContext('2d')!
    ctx.drawImage(videoRef.current, 0, 0)
    const dataUrl = canvas.toDataURL('image/png')
    setForm({ ...form, selfie_url: dataUrl })
  }

  const onFile = async (e: React.ChangeEvent<HTMLInputElement>, field: 'id_front_url'|'id_back_url') => {
    const f = e.target.files?.[0]
    if (!f) return
    const reader = new FileReader()
    reader.onload = ()=> setForm(prev => ({ ...prev, [field]: reader.result as string }))
    reader.readAsDataURL(f)
  }

  const save = async () => {
    await axios.post(`${base}/kyc/trucker`, form, { withCredentials: true })
    alert('Saved KYC draft')
  }
  const submit = async () => {
    await axios.post(`${base}/kyc/trucker/submit`, {}, { withCredentials: true })
    alert('Submitted KYC')
  }

  return (
    <div className="max-w-xl mx-auto space-y-3">
      <h1 className="text-2xl font-bold text-green-700">Trucker KYC</h1>
      {status && <div className="text-sm text-gray-600">Current status: {status}</div>}
      <select className="border p-2 w-full rounded" value={form.id_type} onChange={e=>setForm({...form, id_type: e.target.value})}>
        <option value="national_id">National ID</option>
        <option value="passport">Passport</option>
      </select>
      <input className="border p-2 w-full rounded" placeholder="ID Number" value={form.id_number} onChange={e=>setForm({...form, id_number: e.target.value})} />
      <input className="border p-2 w-full rounded" placeholder="Country" value={form.id_country} onChange={e=>setForm({...form, id_country: e.target.value})} />
      <input className="border p-2 w-full rounded" placeholder="ID Expiry" value={form.id_expiry} onChange={e=>setForm({...form, id_expiry: e.target.value})} />
      <div className="space-y-2">
        <label className="block">ID Front</label>
        <input type="file" accept="image/*" onChange={e=>onFile(e,'id_front_url')} />
        {form.id_front_url && <img src={form.id_front_url} className="max-w-full border" />}
      </div>
      <div className="space-y-2">
        <label className="block">ID Back</label>
        <input type="file" accept="image/*" onChange={e=>onFile(e,'id_back_url')} />
        {form.id_back_url && <img src={form.id_back_url} className="max-w-full border" />}
      </div>
      <div className="space-y-2">
        <label className="block">Selfie</label>
        <div className="flex gap-2 items-center">
          <button type="button" onClick={startCamera} className="border px-3 py-1 rounded">Start Camera</button>
          <button type="button" onClick={captureSelfie} className="border px-3 py-1 rounded">Capture</button>
        </div>
        <video ref={videoRef} autoPlay playsInline className="max-w-full border" />
        {form.selfie_url && <img src={form.selfie_url} className="max-w-full border" />}
      </div>
      <div className="flex gap-2">
        <button onClick={save} className="border px-3 py-2 rounded">Save Draft</button>
        <button onClick={submit} className="bg-green-600 text-white px-3 py-2 rounded">Submit</button>
      </div>
    </div>
  )
} 