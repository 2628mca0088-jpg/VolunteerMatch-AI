import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Button, Input, Label, Textarea, Select } from '../../components/ui';

const ALL_SKILLS = ['Teaching','Programming','Healthcare','Communication','Event Management','Fundraising','Graphic Design','Content Writing','Environmental Awareness','Social Work'];
const ALL_INTERESTS = ['Education','Environment','Healthcare','Animal Welfare','Women Empowerment','Community Development','Disaster Relief','Child Welfare'];
const DAYS = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];

export default function VolunteerProfile(){
  const [p,setP]=useState<any>(null); const [saving,setSaving]=useState(false); const [msg,setMsg]=useState('');
  const [newSkill,setNewSkill]=useState('');
  useEffect(()=>{ api.get('/volunteers/me/profile').then(r=>setP(r.data)); },[]);
  if(!p) return <div>Loading...</div>;
  const set=(k:string,v:any)=>setP((x:any)=>({...x,[k]:v}));
  const toggleArr=(k:string,val:string)=>setP((x:any)=>{ const a=x[k]||[]; return {...x,[k]: a.includes(val)?a.filter((i:string)=>i!==val):[...a,val]}; });
  const toggleDay=(day:string)=>setP((x:any)=>{ const a=x.availability||[]; const has=a.find((s:any)=>s.day_of_week===day); return {...x, availability: has? a.filter((s:any)=>s.day_of_week!==day): [...a,{day_of_week:day,start_time:'09:00',end_time:'13:00'}]}; });
  const save=async()=>{ setSaving(true); setMsg(''); try{ const payload={...p, availability:(p.availability||[]).map((a:any)=>({day_of_week:a.day_of_week,start_time:a.start_time,end_time:a.end_time}))}; const {data}=await api.put('/volunteers/me/profile',payload); setP(data); setMsg('Profile saved successfully.'); }catch(e:any){ setMsg(e?.response?.data?.detail||'Save failed'); }finally{setSaving(false);} };
  return <div>
    <PageTitle title="My Profile" subtitle="Keep your profile updated to get better opportunity matches." action={<Button onClick={save} disabled={saving}>{saving?'Saving...':'Save profile'}</Button>} />
    {msg && <div className={`mb-4 p-3 rounded-lg text-sm ${msg.includes('success')?'bg-emerald-50 text-emerald-800':'bg-red-50 text-red-700'}`}>{msg}</div>}
    <div className="grid lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2 space-y-6">
        <Card><CardBody>
          <h2 className="font-semibold text-slate-900 mb-4">Personal information</h2>
          <div className="grid md:grid-cols-2 gap-4">
            <div><Label>Full name</Label><Input value={p.full_name||''} onChange={e=>set('full_name',e.target.value)} /></div>
            <div><Label>Phone</Label><Input value={p.phone||''} onChange={e=>set('phone',e.target.value)} /></div>
            <div><Label>City</Label><Input value={p.city||''} onChange={e=>set('city',e.target.value)} /></div>
            <div><Label>Age (optional)</Label><Input type="number" value={p.age||''} onChange={e=>set('age',e.target.value?Number(e.target.value):null)} /></div>
            <div className="md:col-span-2"><Label>Bio</Label><Textarea rows={3} value={p.bio||''} onChange={e=>set('bio',e.target.value)} placeholder="Tell NGOs about yourself and what motivates you to volunteer." /></div>
          </div>
        </CardBody></Card>
        <Card><CardBody>
          <h2 className="font-semibold text-slate-900 mb-1">Skills</h2><p className="text-sm text-slate-500 mb-4">Select all that apply. These are used for AI matching.</p>
          <div className="flex flex-wrap gap-2 mb-3">{ALL_SKILLS.map(s=>(<button key={s} onClick={()=>toggleArr('skills',s)} className={`px-3 py-1.5 rounded-full text-sm border ${(p.skills||[]).includes(s)?'bg-emerald-700 text-white border-emerald-700':'bg-white text-slate-700 border-slate-300 hover:border-emerald-400'}`}>{s}</button>))}</div>
          <div className="flex gap-2"><Input placeholder="Add custom skill" value={newSkill} onChange={e=>setNewSkill(e.target.value)} /><Button variant="outline" onClick={()=>{ if(newSkill.trim()){ toggleArr('skills', newSkill.trim()); setNewSkill(''); } }}>Add</Button></div>
          {(p.skills||[]).length>0 && <div className="mt-3 text-sm text-slate-600">Selected: {(p.skills||[]).join(', ')}</div>}
        </CardBody></Card>
        <Card><CardBody>
          <h2 className="font-semibold text-slate-900 mb-1">Interests</h2><p className="text-sm text-slate-500 mb-4">Choose causes you care about.</p>
          <div className="flex flex-wrap gap-2">{ALL_INTERESTS.map(i=>(<button key={i} onClick={()=>toggleArr('interests',i)} className={`px-3 py-1.5 rounded-full text-sm border ${(p.interests||[]).includes(i)?'bg-indigo-600 text-white border-indigo-600':'bg-white text-slate-700 border-slate-300 hover:border-indigo-400'}`}>{i}</button>))}</div>
        </CardBody></Card>
      </div>
      <div className="space-y-6">
        <Card><CardBody>
          <h2 className="font-semibold text-slate-900 mb-4">Preferences</h2>
          <div className="space-y-4">
            <div><Label>Experience level</Label><Select value={p.experience_level||''} onChange={e=>set('experience_level',e.target.value)}><option value="">Select</option><option>Beginner</option><option>Intermediate</option><option>Experienced</option></Select></div>
            <div><Label>Preferred work mode</Label><Select value={p.preferred_work_mode||''} onChange={e=>set('preferred_work_mode',e.target.value)}><option value="">Select</option><option value="onsite">On-site</option><option value="remote">Remote</option><option value="hybrid">Hybrid</option></Select></div>
            <div><Label>Availability type</Label><Select value={p.availability_type||''} onChange={e=>set('availability_type',e.target.value)}><option value="">Select</option><option value="recurring">Recurring</option><option value="one-time">One-time</option></Select></div>
            <div><Label>Hours per week</Label><Input type="number" value={p.preferred_hours_per_week||''} onChange={e=>set('preferred_hours_per_week',e.target.value?Number(e.target.value):null)} /></div>
          </div>
        </CardBody></Card>
        <Card><CardBody>
          <h2 className="font-semibold text-slate-900 mb-1">Availability</h2><p className="text-sm text-slate-500 mb-4">Select the days you're available.</p>
          <div className="flex flex-wrap gap-2">{DAYS.map(d=>{ const active=(p.availability||[]).some((a:any)=>a.day_of_week===d); return <button key={d} onClick={()=>toggleDay(d)} className={`px-3 py-1.5 rounded-lg text-sm border ${active?'bg-emerald-700 text-white border-emerald-700':'bg-white text-slate-700 border-slate-300'}`}>{d.slice(0,3)}</button>; })}</div>
        </CardBody></Card>
        <Card><CardBody>
          <div className="text-sm text-slate-600 mb-2">Profile completion</div>
          <div className="text-3xl font-bold text-slate-900 mb-2">{p.profile_completion||0}%</div>
          <div className="h-2 bg-slate-100 rounded-full"><div className="h-2 bg-emerald-600 rounded-full" style={{width:`${p.profile_completion||0}%`}}/></div>
        </CardBody></Card>
      </div>
    </div>
  </div>;
}
