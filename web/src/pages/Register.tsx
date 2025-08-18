import { useState } from "react";
import { useForm } from "react-hook-form";
import { yupResolver } from "@hookform/resolvers/yup";
import * as yup from "yup";
import axios from "axios";

const addressSchema = yup.object({
	label: yup.string().optional(),
	formatted: yup.string().optional(),
	country_code: yup.string().length(2).optional(),
	region: yup.string().optional(),
	city: yup.string().optional(),
	street: yup.string().optional(),
	postal_code: yup.string().optional(),
	latitude: yup.number().optional(),
	longitude: yup.number().optional(),
	place_id: yup.string().optional(),
});

const businessSchema = yup.object({
	name: yup.string().required(),
	email: yup.string().email().required(),
	phone: yup.string().required(),
	password: yup.string().min(8).required(),
	business_name: yup.string().required(),
	trading_name: yup.string().optional(),
	tin_vat_number: yup.string().optional(),
	registration_number: yup.string().optional(),
	address: addressSchema.optional(),
	contact_person_name: yup.string().optional(),
	contact_person_email: yup.string().email().optional(),
	contact_person_phone: yup.string().optional(),
	industry: yup.string().optional(),
	company_size: yup.string().optional(),
});
const truckerSchema = yup.object({
	name: yup.string().required(),
	email: yup.string().email().required(),
	phone: yup.string().required(),
	password: yup.string().min(8).required(),
	first_name: yup.string().optional(),
	last_name: yup.string().optional(),
	dob: yup.string().optional(),
	gender: yup.string().optional(),
	national_id_number: yup.string().optional(),
	passport_number: yup.string().optional(),
	address: addressSchema.optional(),
	emergency_contact_name: yup.string().optional(),
	emergency_contact_phone: yup.string().optional(),
	driver_license_number: yup.string().optional(),
	driver_license_class: yup.string().optional(),
	driver_license_country: yup.string().optional(),
	driver_license_expiry: yup.string().optional(),
	profile_photo_url: yup.string().url().optional(),
	years_experience: yup.number().optional(),
	languages: yup.array(yup.string()).optional(),
});

export default function Register() {
	const [tab, setTab] = useState<"business" | "trucker">("business");
	const bizForm = useForm({ resolver: yupResolver(businessSchema) });
	const trForm = useForm({ resolver: yupResolver(truckerSchema) });

	const api = `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8088'}`;

	const useMyLocation = async (setValue: (k: any, v: any)=>void) => {
		if (!navigator.geolocation) { alert('Geolocation not supported'); return; }
		navigator.geolocation.getCurrentPosition((pos)=>{
			setValue('address.latitude', Number(pos.coords.latitude.toFixed(6)));
			setValue('address.longitude', Number(pos.coords.longitude.toFixed(6)));
		}, ()=>{
			alert('Failed to get location');
		});
	};

	const onSubmitBiz = async (v: any) => {
		try {
			await axios.post(`${api}/auth/register/business`, v, { withCredentials: true });
			localStorage.setItem('pending_email', v.email);
			localStorage.setItem('pending_phone', v.phone);
			window.location.href = "/auth/verify";
		} catch (e: any) {
			alert(e?.response?.data?.detail || "Registration failed");
		}
	};
	const onSubmitTr = async (v: any) => {
		try {
			await axios.post(`${api}/auth/register/trucker`, v, { withCredentials: true });
			localStorage.setItem('pending_email', v.email);
			localStorage.setItem('pending_phone', v.phone);
			window.location.href = "/auth/verify";
		} catch (e: any) {
			alert(e?.response?.data?.detail || "Registration failed");
		}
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
					<div className="grid grid-cols-1 md:grid-cols-2 gap-3">
						<input className="border p-2 w-full rounded" placeholder="Full Name" {...bizForm.register("name")} />
						<input className="border p-2 w-full rounded" placeholder="Email" {...bizForm.register("email")} />
						<input className="border p-2 w-full rounded" placeholder="Phone" {...bizForm.register("phone")} />
						<input className="border p-2 w-full rounded" type="password" placeholder="Password" {...bizForm.register("password")} />
						<input className="border p-2 w-full rounded" placeholder="Business Legal Name" {...bizForm.register("business_name")} />
						<input className="border p-2 w-full rounded" placeholder="Trading Name" {...bizForm.register("trading_name")} />
						<input className="border p-2 w-full rounded" placeholder="TIN / VAT Number" {...bizForm.register("tin_vat_number")} />
						<input className="border p-2 w-full rounded" placeholder="Registration Number" {...bizForm.register("registration_number")} />
					</div>
					<div className="p-3 border rounded space-y-2">
						<div className="font-semibold">Business Address</div>
						<div className="grid grid-cols-1 md:grid-cols-2 gap-3">
							<input className="border p-2 w-full rounded" placeholder="Country Code (e.g. RW, UG)" {...bizForm.register("address.country_code")} />
							<input className="border p-2 w-full rounded" placeholder="Region/Province" {...bizForm.register("address.region")} />
							<input className="border p-2 w-full rounded" placeholder="City" {...bizForm.register("address.city")} />
							<input className="border p-2 w-full rounded" placeholder="Street" {...bizForm.register("address.street")} />
							<input className="border p-2 w-full rounded" placeholder="Postal Code" {...bizForm.register("address.postal_code")} />
							<input className="border p-2 w-full rounded" placeholder="Latitude" type="number" step="0.000001" {...bizForm.register("address.latitude")} />
							<input className="border p-2 w-full rounded" placeholder="Longitude" type="number" step="0.000001" {...bizForm.register("address.longitude")} />
							<input className="border p-2 w-full rounded" placeholder="Formatted Address" {...bizForm.register("address.formatted")} />
						</div>
						<button type="button" onClick={()=>useMyLocation(bizForm.setValue)} className="border px-3 py-1 rounded">Use my location</button>
					</div>
					<div className="grid grid-cols-1 md:grid-cols-2 gap-3">
						<input className="border p-2 w-full rounded" placeholder="Contact Person Name" {...bizForm.register("contact_person_name")} />
						<input className="border p-2 w-full rounded" placeholder="Contact Person Email" {...bizForm.register("contact_person_email")} />
						<input className="border p-2 w-full rounded" placeholder="Contact Person Phone" {...bizForm.register("contact_person_phone")} />
						<input className="border p-2 w-full rounded" placeholder="Industry" {...bizForm.register("industry")} />
						<input className="border p-2 w-full rounded" placeholder="Company Size" {...bizForm.register("company_size")} />
					</div>
					<button className="bg-green-600 text-white px-4 py-2 rounded">Create Business Account</button>
				</form>
			) : (
				<form onSubmit={trForm.handleSubmit(onSubmitTr)} className="space-y-3">
					<div className="grid grid-cols-1 md:grid-cols-2 gap-3">
						<input className="border p-2 w-full rounded" placeholder="Full Name" {...trForm.register("name")} />
						<input className="border p-2 w-full rounded" placeholder="Email" {...trForm.register("email")} />
						<input className="border p-2 w-full rounded" placeholder="Phone" {...trForm.register("phone")} />
						<input className="border p-2 w-full rounded" type="password" placeholder="Password" {...trForm.register("password")} />
						<input className="border p-2 w-full rounded" placeholder="First Name" {...trForm.register("first_name")} />
						<input className="border p-2 w-full rounded" placeholder="Last Name" {...trForm.register("last_name")} />
						<input className="border p-2 w-full rounded" placeholder="Date of Birth" {...trForm.register("dob")} />
						<input className="border p-2 w-full rounded" placeholder="Gender" {...trForm.register("gender")} />
						<input className="border p-2 w-full rounded" placeholder="National ID Number" {...trForm.register("national_id_number")} />
						<input className="border p-2 w-full rounded" placeholder="Passport Number" {...trForm.register("passport_number")} />
					</div>
					<div className="p-3 border rounded space-y-2">
						<div className="font-semibold">Home/Base Address</div>
						<div className="grid grid-cols-1 md:grid-cols-2 gap-3">
							<input className="border p-2 w-full rounded" placeholder="Country Code (e.g. RW, UG)" {...trForm.register("address.country_code")} />
							<input className="border p-2 w-full rounded" placeholder="Region/Province" {...trForm.register("address.region")} />
							<input className="border p-2 w-full rounded" placeholder="City" {...trForm.register("address.city")} />
							<input className="border p-2 w-full rounded" placeholder="Street" {...trForm.register("address.street")} />
							<input className="border p-2 w-full rounded" placeholder="Postal Code" {...trForm.register("address.postal_code")} />
							<input className="border p-2 w-full rounded" placeholder="Latitude" type="number" step="0.000001" {...trForm.register("address.latitude")} />
							<input className="border p-2 w-full rounded" placeholder="Longitude" type="number" step="0.000001" {...trForm.register("address.longitude")} />
							<input className="border p-2 w-full rounded" placeholder="Formatted Address" {...trForm.register("address.formatted")} />
						</div>
						<button type="button" onClick={()=>useMyLocation(trForm.setValue)} className="border px-3 py-1 rounded">Use my location</button>
					</div>
					<div className="grid grid-cols-1 md:grid-cols-2 gap-3">
						<input className="border p-2 w-full rounded" placeholder="Emergency Contact Name" {...trForm.register("emergency_contact_name")} />
						<input className="border p-2 w-full rounded" placeholder="Emergency Contact Phone" {...trForm.register("emergency_contact_phone")} />
						<input className="border p-2 w-full rounded" placeholder="Driver License Number" {...trForm.register("driver_license_number")} />
						<input className="border p-2 w-full rounded" placeholder="Driver License Class" {...trForm.register("driver_license_class")} />
						<input className="border p-2 w-full rounded" placeholder="Driver License Country" {...trForm.register("driver_license_country")} />
						<input className="border p-2 w-full rounded" placeholder="Driver License Expiry" {...trForm.register("driver_license_expiry")} />
					</div>
					<button className="bg-green-600 text-white px-4 py-2 rounded">Create Trucker Account</button>
				</form>
			)}
		</div>
	);
} 