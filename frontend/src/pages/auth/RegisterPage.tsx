import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { Button, Input, Label, Card, CardBody, Textarea } from '../../components/ui';

export default function RegisterPage(){
  const {register} = useAuth(); const nav = useNavigate();
  const [role,setRole]=useState<'volunteer'|'ngo'>('volunteer');
  const [form,setForm]=useState<any>({full_name:'',email:'',password:'',phone:'',city:'',organization_name:'',organization_description:'',organization_type:'',website:''});
  const [err,setErr]=useState(''); const [loading,setLoading]=useState(false);
  const set=(k:string,v:string)=>setForm((f:any)=>({...f,[k]:v}));
  const submit=async(e:any)=>{e.preventDefault(); setErr(''); setLoading(true); try{ await register({...form, role}); nav('/login'); }catch(ex:any){ setErr(ex?.response?.data?.detail||'Registration failed'); }finally{setLoading(false);} };
  return <div className="min-h-screen bg-[#f7faf8] flex items-center justify-center p-4">
    <Card className="w-full max-w-2xl"><CardBody className="p-8">
      <div className="flex items-center gap-2 mb-6"><div className="w-9 h-9 rounded-lg bg-emerald-700 text-white flex items-center justify-center font-bold">V</div><span className="font-bold text-slate-900">VolunteerMatch AI</span></div>
      <h2 className="text-2xl font-bold text-slate-900 mb-1">Create your account</h2>
      <p className="text-slate-500 mb-6">Join the community and start making impact.</p>
      {err && <div className="mb-4 p-3 rounded-lg bg-red-50 text-red-700 text-sm">{err}</div>}
      <form onSubmit={submit} className="space-y-4">
        <div><Label>I am a</Label><div className="grid grid-cols-2 gap-3">
          <button type="button" onClick={()=>setRole('volunteer')} className={`p-3 rounded-lg border text-sm font-medium ${role==='volunteer'?'border-emerald-600 bg-emerald-50 text-emerald-800':'border-slate-200 text-slate-600'}`}>Volunteer</button>
          <button type="button" onClick={()=>setRole('ngo')} className={`p-3 rounded-lg border text-sm font-medium ${role==='ngo'?'border-emerald-600 bg-emerald-50 text-emerald-800':'border-slate-200 text-slate-600'}`}>NGO / Organization</button>
        </div></div>
        <div className="grid md:grid-cols-2 gap-4">
          <div><Label>Full name</Label><Input value={form.full_name} onChange={e=>set('full_name',e.target.value)} required /></div>
          <div><Label>Email</Label><Input type="email" value={form.email} onChange={e=>set('email',e.target.value)} required /></div>
          <div><Label>Password</Label><Input type="password" value={form.password} onChange={e=>set('password',e.target.value)} required minLength={6} /></div>
          <div><Label>Phone</Label><Input value={form.phone} onChange={e=>set('phone',e.target.value)} /></div>
          <div className="md:col-span-2"><Label>City</Label><Input value={form.city} onChange={e=>set('city',e.target.value)} placeholder="e.g. Mumbai" /></div>
        </div>
        {role==='ngo' && <div className="grid md:grid-cols-2 gap-4 border-t border-slate-100 pt-4">
          <div className="md:col-span-2"><Label>Organization name</Label><Input value={form.organization_name} onChange={e=>set('organization_name',e.target.value)} required /></div>
          <div><Label>Organization type</Label><Input value={form.organization_type} onChange={e=>set('organization_type',e.target.value)} placeholder="e.g. Education, Healthcare" /></div>
          <div><Label>Website</Label><Input value={form.website} onChange={e=>set('website',e.target.value)} placeholder="https://..." /></div>
          <div className="md:col-span-2"><Label>Organization description</Label><Textarea value={form.organization_description} onChange={e=>set('organization_description',e.target.value)} rows={3} /></div>
        </div>}
        <Button type="submit" className="w-full" disabled={loading}>{loading?'Creating account...':'Create account'}</Button>
      </form>
      <p className="mt-6 text-sm text-slate-600">Already have an account? <Link to="/login" className="text-emerald-700 font-medium hover:underline">Sign in</Link></p>
    </CardBody></Card>
  </div>;
}
