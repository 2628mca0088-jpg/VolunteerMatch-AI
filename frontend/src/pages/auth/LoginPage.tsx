import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { Button, Input, Label, Card, CardBody } from '../../components/ui';

export default function LoginPage(){
  const {login} = useAuth(); const nav = useNavigate();
  const [email,setEmail]=useState('volunteer@demo.com'); const [password,setPassword]=useState('Demo@123');
  const [err,setErr]=useState(''); const [loading,setLoading]=useState(false);
  const submit=async(e:any)=>{e.preventDefault(); setErr(''); setLoading(true); try{ const u=await login(email,password); nav(u.role==='admin'?'/admin/dashboard':u.role==='ngo'?'/ngo/dashboard':'/volunteer/dashboard'); }catch(ex:any){ setErr(ex?.response?.data?.detail||'Login failed'); }finally{setLoading(false);} };
  const fill=(e:string)=>{setEmail(e); setPassword('Demo@123');};
  return <div className="min-h-screen bg-[#f7faf8] flex items-center justify-center p-4">
    <div className="w-full max-w-5xl grid md:grid-cols-2 gap-8 items-center">
      <div className="hidden md:block">
        <div className="flex items-center gap-3 mb-6"><div className="w-12 h-12 rounded-xl bg-emerald-700 text-white flex items-center justify-center font-bold text-xl">V</div><div><div className="text-2xl font-bold text-slate-900">VolunteerMatch AI</div><div className="text-emerald-700">Connect skills to community impact</div></div></div>
        <h1 className="text-4xl font-bold text-slate-900 leading-tight mb-4">Find the right place to make a difference.</h1>
        <p className="text-slate-600 text-lg mb-6">An AI-powered platform that matches volunteers with meaningful opportunities and helps NGOs coordinate impact.</p>
        <div className="space-y-3 text-sm text-slate-700">
          <div className="flex gap-3"><span className="text-emerald-700 font-bold">✓</span> Smart compatibility matching with explainable scores</div>
          <div className="flex gap-3"><span className="text-emerald-700 font-bold">✓</span> Tools for NGOs to manage volunteers, tasks, and events</div>
          <div className="flex gap-3"><span className="text-emerald-700 font-bold">✓</span> Track your impact, hours, and achievements</div>
        </div>
      </div>
      <Card><CardBody className="p-8">
        <h2 className="text-2xl font-bold text-slate-900 mb-1">Welcome back</h2>
        <p className="text-slate-500 mb-6">Sign in to your account</p>
        {err && <div className="mb-4 p-3 rounded-lg bg-red-50 text-red-700 text-sm">{err}</div>}
        <form onSubmit={submit} className="space-y-4">
          <div><Label>Email</Label><Input type="email" value={email} onChange={e=>setEmail(e.target.value)} required /></div>
          <div><Label>Password</Label><Input type="password" value={password} onChange={e=>setPassword(e.target.value)} required /></div>
          <Button type="submit" className="w-full" disabled={loading}>{loading?'Signing in...':'Sign in'}</Button>
        </form>
        <div className="mt-6">
          <div className="text-xs text-slate-500 mb-2">Demo accounts (click to fill):</div>
          <div className="flex flex-wrap gap-2">
            <button onClick={()=>fill('volunteer@demo.com')} className="text-xs px-2.5 py-1.5 rounded bg-emerald-50 text-emerald-800 hover:bg-emerald-100">Volunteer</button>
            <button onClick={()=>fill('ngo@demo.com')} className="text-xs px-2.5 py-1.5 rounded bg-indigo-50 text-indigo-800 hover:bg-indigo-100">NGO</button>
            <button onClick={()=>fill('admin@demo.com')} className="text-xs px-2.5 py-1.5 rounded bg-slate-100 text-slate-800 hover:bg-slate-200">Admin</button>
          </div>
        </div>
        <p className="mt-6 text-sm text-slate-600">Don't have an account? <Link to="/register" className="text-emerald-700 font-medium hover:underline">Create one</Link></p>
      </CardBody></Card>
    </div>
  </div>;
}
