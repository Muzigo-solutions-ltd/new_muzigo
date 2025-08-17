import { useState } from "react";
import { useForm } from "react-hook-form";
import { yupResolver } from "@hookform/resolvers/yup";
import * as yup from "yup";
import axios from "axios";

const businessSchema = yup.object({
  name: yup.string().required(),
  email: yup.string().email().required(),
  phone: yup.string().required(),
  password: yup.string().min(8).required(),
  business_name: yup.string().required(),
});
const truckerSchema = yup.object({
  name: yup.string().required(),
  email: yup.string().email().required(),
  phone: yup.string().required(),
  password: yup.string().min(8).required(),
});

type BizForm = yup.InferType<typeof businessSchema>;
type TruckerForm = yup.InferType<typeof truckerSchema>;

export default function Register() {
  const [tab, setTab] = useState<"business" | "trucker">("business");
  const bizForm = useForm<BizForm>({ resolver: yupResolver(businessSchema) });
  const trForm = useForm<TruckerForm>({ resolver: yupResolver(truckerSchema) });

  const onSubmitBiz = async (v: BizForm) => {
    await axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/auth/register/business`, v, { withCredentials: true });
    localStorage.setItem('pending_email', v.email)
    localStorage.setItem('pending_phone', v.phone)
    window.location.href = "/auth/verify";
  };
  const onSubmitTr = async (v: TruckerForm) => {
    await axios.post(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}/auth/register/trucker`, v, { withCredentials: true });
    localStorage.setItem('pending_email', v.email)
    localStorage.setItem('pending_phone', v.phone)
    window.location.href = "/auth/verify";
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold text-green-700 mb-4">Register</h1>
      <div className="flex gap-2 mb-4">
        <button onClick={()=>setTab("business")} className={`px-3 py-1 rounded ${tab==='business'?'bg-green-600 text-white':'border'}`}>Business</button>
        <button onClick={()=>setTab("trucker")} className={`px-3 py-1 rounded ${tab==='trucker'?'bg-green-600 text-white':'border'}`}>Trucker</button>
      </div>

      {tab === 'business' ? (
        <form onSubmit={bizForm.handleSubmit(onSubmitBiz)} className="space-y-3">
          <input className="border p-2 w-full rounded" placeholder="Full Name" {...bizForm.register("name")} />
          <input className="border p-2 w-full rounded" placeholder="Email" {...bizForm.register("email")} />
          <input className="border p-2 w-full rounded" placeholder="Phone" {...bizForm.register("phone")} />
          <input className="border p-2 w-full rounded" type="password" placeholder="Password" {...bizForm.register("password")} />
          <input className="border p-2 w-full rounded" placeholder="Business Legal Name" {...bizForm.register("business_name")} />
          <button className="bg-green-600 text-white px-4 py-2 rounded">Create Business Account</button>
        </form>
      ) : (
        <form onSubmit={trForm.handleSubmit(onSubmitTr)} className="space-y-3">
          <input className="border p-2 w-full rounded" placeholder="Full Name" {...trForm.register("name")} />
          <input className="border p-2 w-full rounded" placeholder="Email" {...trForm.register("email")} />
          <input className="border p-2 w-full rounded" placeholder="Phone" {...trForm.register("phone")} />
          <input className="border p-2 w-full rounded" type="password" placeholder="Password" {...trForm.register("password")} />
          <button className="bg-green-600 text-white px-4 py-2 rounded">Create Trucker Account</button>
        </form>
      )}
    </div>
  );
} 