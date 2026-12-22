import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Badge, ScorePill, Button, Textarea, Modal } from '../../components/ui';
import { MapPin, Calendar, Clock, Users, Building2 } from 'lucide-react';

export default function OpportunityDetail(){
  const {id}=useParams();
  const [o,setO]=useState<any>(null); const [msg,setMsg]=useState(''); const [open,setOpen]=useState(false); const [applyMsg,setApplyMsg]=useState(''); const [loading,setLoading]=useState(false);
  const load=()=>api.get(`/opportunities/${id}`).then(r=>setO(r.data));
  useEffect(()=>{ load(); },[id]);
  if(!o) return <div>Loading...</div>;
  const apply=async()=>{ setLoading(true); try{ await api.post(`/opportunities/${id}/apply`,{message:applyMsg}); setOpen(false); setMsg('Application submitted!'); load(); }catch(e:any){ setMsg(e?.response?.data?.detail||'Could not apply'); }finally{setLoading(false);} };
  const save=async()=>{ await api.post(`/opportunities/${id}/save`); load(); };
  return <div>
    <PageTitle title={o.title} subtitle={`${o.ngo_name} ? ${o.cause_category}`} action={<div className="flex gap-2"><Button variant="outline" onClick={save}>{o.is_saved?'Saved':'Save'}</Button>{!o.my_application_status && <Button onClick={()=>setOpen(true)}>Apply now</Button>}</div>} />
    {msg && <div className="mb-4 p-3 rounded-lg bg-emerald-50 text-emerald-800 text-sm">{msg}</div>}
    <div className="grid lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2 space-y-6">
        <Card><CardBody>
          <h2 className="font-semibold mb-3">About this opportunity</h2>
          <p className="text-slate-700 whitespace-pre-line">{o.description}</p>
          {o.responsibilities && <><h3 className="font-semibold mt-5 mb-2">Responsibilities</h3><p className="text-slate-700 whitespace-pre-line">{o.responsibilities}</p></>}
        </CardBody></Card>
        <Card><CardBody>
          <h2 className="font-semibold mb-3">Skills</h2>
          <div className="mb-3"><div className="text-sm text-slate-500 mb-2">Required</div><div className="flex flex-wrap gap-2">{(o.required_skills||[]).map((s:string)=><Badge key={s} color="green">{s}</Badge>)}{(!o.required_skills||o.required_skills.length===0)&&<span className="text-sm text-slate-400">None specified</span>}</div></div>
          <div><div className="text-sm text-slate-500 mb-2">Preferred</div><div className="flex flex-wrap gap-2">{(o.preferred_skills||[]).map((s:string)=><Badge key={s} color="slate">{s}</Badge>)}{(!o.preferred_skills||o.preferred_skills.length===0)&&<span className="text-sm text-slate-400">None specified</span>}</div></div>
        </CardBody></Card>
      </div>
      <div className="space-y-6">
        <Card><CardBody>
          <h2 className="font-semibold mb-4">Your match</h2>
          <div className="mb-3"><ScorePill score={o.match_score} /></div>
          {o.match_breakdown && <div className="space-y-2 text-sm">
            {Object.entries(o.match_breakdown).filter(([k])=>k!=='weights').map(([k,v]:any)=>(<div key={k}><div className="flex justify-between mb-1"><span className="capitalize text-slate-600">{k}</span><span className="font-medium">{v}%</span></div><div className="h-1.5 bg-slate-100 rounded-full"><div className="h-1.5 bg-emerald-600 rounded-full" style={{width:`${v}%`}}/></div></div>))}
          </div>}
          {o.match_explanation && <p className="text-sm text-slate-600 mt-4 border-t border-slate-100 pt-3">{o.match_explanation}</p>}
        </CardBody></Card>
        <Card><CardBody className="space-y-3 text-sm">
          <h2 className="font-semibold text-base mb-2">Details</h2>
          <div className="flex gap-2 text-slate-600"><Building2 size={16} className="mt-0.5"/><span><span className="text-slate-500">Organization:</span> {o.ngo_name}</span></div>
          <div className="flex gap-2 text-slate-600"><MapPin size={16} className="mt-0.5"/><span>{o.location || o.city || 'Not specified'} ({o.work_mode})</span></div>
          <div className="flex gap-2 text-slate-600"><Calendar size={16} className="mt-0.5"/><span>{o.start_date || 'TBD'} {o.end_date && o.end_date!==o.start_date?`to ${o.end_date}`:''}</span></div>
          <div className="flex gap-2 text-slate-600"><Clock size={16} className="mt-0.5"/><span>{o.duration_label || 'Flexible'}</span></div>
          <div className="flex gap-2 text-slate-600"><Users size={16} className="mt-0.5"/><span>{o.accepted_count}/{o.volunteers_required} volunteers accepted</span></div>
          {o.experience_required && <div className="text-slate-600"><span className="text-slate-500">Experience:</span> {o.experience_required}</div>}
          {o.my_application_status && <div className="pt-2"><Badge color={o.my_application_status==='accepted'?'green':o.my_application_status==='rejected'?'red':'amber'}>Application: {o.my_application_status}</Badge></div>}
        </CardBody></Card>
      </div>
    </div>
    <Modal open={open} onClose={()=>setOpen(false)} title="Apply for this opportunity">
      <p className="text-sm text-slate-600 mb-4">Share a short message with the NGO about why you're a good fit (optional).</p>
      <Textarea rows={4} value={applyMsg} onChange={e=>setApplyMsg(e.target.value)} placeholder="Hi, I'd love to contribute because..." />
      <div className="flex justify-end gap-2 mt-4"><Button variant="outline" onClick={()=>setOpen(false)}>Cancel</Button><Button onClick={apply} disabled={loading}>{loading?'Submitting...':'Submit application'}</Button></div>
    </Modal>
  </div>;
}
