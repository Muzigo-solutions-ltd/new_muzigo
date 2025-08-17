import { useForm } from 'react-hook-form'
import axios from 'axios'

export default function ResetPassword() {
  const { register, handleSubmit, formState: { isSubmitting } } = useForm<{ token?: string; code?: string; password: string }>()
  const onSubmit = async (v: { token?: string; code?: string; password: string }) => {
    await axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/auth/reset-password`, v, { withCredentials: true })
    alert('Password changed. Please login.');
    window.location.href = '/auth/login'
  }
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="max-w-md mx-auto space-y-3">
      <h1 className="text-2xl font-bold text-green-700">Reset Password</h1>
      <input className="border p-2 w-full rounded" placeholder="Token (from email)" {...register('token')} />
      <input className="border p-2 w-full rounded" placeholder="Code (from SMS)" {...register('code')} />
      <input className="border p-2 w-full rounded" type="password" placeholder="New Password" {...register('password')} />
      <button disabled={isSubmitting} className="bg-green-600 text-white px-4 py-2 rounded">Reset</button>
    </form>
  )
} 