import { useForm } from "react-hook-form";
import { yupResolver } from "@hookform/resolvers/yup";
import * as yup from "yup";
import axios from "axios";

const schema = yup.object({
  identifier: yup.string().required("Email or phone is required"),
  password: yup.string().min(8, "Min 8 characters").required("Password is required"),
});

type FormData = yup.InferType<typeof schema>;

export default function Login() {
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormData>({ resolver: yupResolver(schema) });

  const onSubmit = async (values: FormData) => {
    try {
      await axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/auth/login`, values, { withCredentials: true });
      window.location.href = "/";
    } catch (e: any) {
      alert(e?.response?.data?.detail || "Login failed");
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="max-w-md mx-auto space-y-4">
      <h1 className="text-2xl font-bold text-green-700">Login</h1>
      <input className="border p-2 w-full rounded" placeholder="Email or Phone" {...register("identifier")} />
      {errors.identifier && <p className="text-red-600 text-sm">{errors.identifier.message}</p>}
      <input className="border p-2 w-full rounded" type="password" placeholder="Password" {...register("password")} />
      {errors.password && <p className="text-red-600 text-sm">{errors.password.message}</p>}
      <button disabled={isSubmitting} className="bg-green-600 text-white px-4 py-2 rounded">Login</button>
      <div className="text-sm">
        <a href="/auth/forgot" className="underline">Forgot password?</a>
      </div>
    </form>
  );
} 