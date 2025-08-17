import React, { useEffect, useState } from 'react'
import axios from 'axios'

export function Protected({ children }: { children: React.ReactElement }) {
  const [ok, setOk] = useState<boolean | null>(null)
  useEffect(()=>{
    axios.get(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/me`, { withCredentials: true })
      .then(()=> setOk(true))
      .catch(()=> setOk(false))
  },[])
  if (ok === null) return <div>Loading...</div>
  if (!ok) { window.location.href = '/auth/login'; return null }
  return children
}

export function RoleGuard({ role, children }: { role: 'business'|'trucker'|'admin', children: React.ReactElement }) {
  const [user, setUser] = useState<any | null>(null)
  useEffect(()=>{
    axios.get(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/me`, { withCredentials: true })
      .then(res=> setUser(res.data))
      .catch(()=> setUser(null))
  },[])
  if (user === null) return <div>Loading...</div>
  if (!user || user.role !== role) { window.location.href = '/'; return null }
  return children
} 