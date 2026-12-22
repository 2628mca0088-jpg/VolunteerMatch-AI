import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Button, Input, Label, Textarea, Select, Badge, Modal, Empty } from '../../components/ui';

const empty = {title:'',description:'',cause_category:'Education',required_skills:'',preferred_skills:'',volunteers_required:1,start_date:'',end_date:'',start_time:'',end_time:'',location:'',city:'',work_mode:'onsite',experience_required:'Beginner',responsibilities:'',application_deadline:'',duration_label:'',is_published:true};
export default function NgoOpportunities(){
  const [items,setItems]=useState<any[]>([]); const [open,setOpen]=useState(false); const [form,setForm]=useState<any>(empty); const [editing,setEditing]=useState<any>(null); const [err,setErr]=useState('');
  const load=()=>api.get('/ngos/opportunities').then(r=>setItems(r.data));
  useEffect(()=>{ load(); },[]);
  const set=(k:string,v:any)=>setForm((f:any)=>({...f,[k]:v}));
  const openNew=()=>{ setEditing(null); setForm(empty); setOpen(true); setErr(''); };
  const openEdit=(o:any)=>{ setEditing(o); setForm({...o, required_skills:Array.isArray(o.required_skills)?o.required_skills.join(', '):(o.required_skills||''), preferred_skills:Array.isArray(o.preferred_skills)?o.preferred_skills.join(', '):(o.preferred_skills||'')}); setOpen(true); };
  const save=async()=>{ setErr(''); const payload={...form, volunteers_required:Number(form.volunteers_required)||1, required_skills: String(form.required_skills||'').split(',').map((s:string)=>s.trim()).filter(Boolean), preferred_skills:String(form.preferred_skills||'').split(',').map((s:string)=>s.trim()).filter(Boolean), start_date:form.start_date||null, end_date:form.end_date||null, start_time:form.start_time||null, end_time:form.end_time||null, application_deadline:form.application_deadline||null}; try{ if(editing) await api.put(`/opportunities/${editing.id}`, payload); else await api.post('/opportunities', payload); setOpen(false); load(); }catch(e:any){ setErr(e?.response?.data?.detail||'Save failed'); } };
  const del=async(id:number)=>{ if(!confirm('Delete this opportunity?')) return; await api.delete(`/opportunities/${id}`); load(); };
  return <div>
    <PageTitle title="Opportunities" subtitle="Create and manage your volunteer opportunities." action={<Button onClick={openNew}>New opportunity</Button>} />
    <Card><CardBody>
      {items.length===0? <Empty title="No opportunities yet" subtitle="Create your first opportunity to start receiving volunteers." /> :
      <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-slate-500 border-b border-slate-200"><th className="py-3 pr-4">Title</th><th className="py-3 pr-4">Cause</th><th className="py-3 pr-4">Date</th><th className="py-3 pr-4">Applicants</th><th className="py-3 pr-4">Status</th><th className="py-3">Actions</th></tr></thead><tbody>
        {items.map((o:any)=>(<tr key={o.id} className="border-b border-slate-100 last:border-0"><td className="py-3 pr-4 font-medium text-slate-900">{o.title}<div className="text-xs text-slate-500">{o.city} · {o.work_mode}</div></td><td className="py-3 pr-4">{o.cause_category}</td><td className="py-3 pr-4 text-slate-600">{o.start_date||'TBD'}</td><td className="py-3 pr-4">{o.accepted_count}/{o.volunteers_required} accepted <span className="text-slate-400">({o.applications_count} applied)</span></td><td className="py-3 pr-4"><Badge color={o.is_published?'green':'slate'}>{o.is_published?'Published':'Draft'}</Badge></td><td className="py-3 flex gap-2"><Button variant="outline" className="px-2 py-1 text-xs" onClick={()=>openEdit(o)}>Edit</Button><Button variant="ghost" className="px-2 py-1 text-xs text-red-600" onClick={()=>del(o.id)}>Delete</Button></td></tr>))}
      </tbody></table></div>}
    </CardBody></Card>

    <Modal open={open} onClose={()=>setOpen(false)} title={editing?'Edit opportunity':'Create opportunity'}>
      {err && <div className="mb-3 p-2 rounded bg-red-50 text-red-700 text-sm">{err}</div>}
      <div className="space-y-3 max-h-[65vh] overflow-auto pr-1">
        <div><Label>Title</Label><Input value={form.title} onChange={e=>set('title',e.target.value)} /></div>
        <div><Label>Description</Label><Textarea rows={4} value={form.description} onChange={e=>set('description',e.target.value)} /></div>
        <div className="grid grid-cols-2 gap-3">
          <div><Label>Cause</Label><Select value={form.cause_category} onChange={e=>set('cause_category',e.target.value)}>{['Education','Environment','Healthcare','Animal Welfare','Women Empowerment','Community Development','Disaster Relief','Child Welfare'].map(c=><option key={c}>{c}</option>)}</Select></div>
          <div><Label>Volunteers needed</Label><Input type="number" value={form.volunteers_required} onChange={e=>set('volunteers_required',e.target.value)} /></div>
          <div><Label>Work mode</Label><Select value={form.work_mode} onChange={e=>set('work_mode',e.target.value)}><option value="onsite">On-site</option><option value="remote">Remote</option><option value="hybrid">Hybrid</option></Select></div>
          <div><Label>Experience required</Label><Select value={form.experience_required} onChange={e=>set('experience_required',e.target.value)}><option>Beginner</option><option>Intermediate</option><option>Experienced</option></Select></div>
          <div><Label>City</Label><Input value={form.city||''} onChange={e=>set('city',e.target.value)} /></div>
          <div><Label>Location</Label><Input value={form.location||''} onChange={e=>set('location',e.target.value)} /></div>
          <div><Label>Start date</Label><Input type="date" value={form.start_date||''} onChange={e=>set('start_date',e.target.value)} /></div>
          <div><Label>End date</Label><Input type="date" value={form.end_date||''} onChange={e=>set('end_date',e.target.value)} /></div>
        </div>
        <div><Label>Required skills (comma separated)</Label><Input value={form.required_skills||''} onChange={e=>set('required_skills',e.target.value)} placeholder="Teaching, Communication" /></div>
        <div><Label>Preferred skills (comma separated)</Label><Input value={form.preferred_skills||''} onChange={e=>set('preferred_skills',e.target.value)} /></div>
        <div><Label>Responsibilities</Label><Textarea rows={3} value={form.responsibilities||''} onChange={e=>set('responsibilities',e.target.value)} /></div>
        <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={!!form.is_published} onChange={e=>set('is_published',e.target.checked)} /> Published</label>
      </div>
      <div className="flex justify-end gap-2 mt-4"><Button variant="outline" onClick={()=>setOpen(false)}>Cancel</Button><Button onClick={save}>Save</Button></div>
    </Modal>
  </div>;
}
