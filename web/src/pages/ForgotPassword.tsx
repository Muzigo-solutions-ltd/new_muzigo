import { useForm } from 'react-hook-form'
import axios from 'axios'

export default function ForgotPassword() {
  const { register, handleSubmit, formState: { isSubmitting } } = useForm<{ identifier: string }>()
  const onSubmit = async (v: { identifier: string }) => {
    await axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/auth/forgot-password`, v, { withCredentials: true })
    alert('If account exists, a reset was sent.')
  }
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="max-w-md mx-auto space-y-3">
      <h1 className="text-2xl font-bold text-green-700">Forgot Password</h1>
      <input className="border p-2 w-full rounded" placeholder="Email or Phone" {...register('identifier')} />
      <button disabled={isSubmitting} className="bg-green-600 text-white px-4 py-2 rounded">Send</button>
    </form>
  )
} 