import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Badge, ScorePill, Button, Select, Empty } from '../../components/ui';

export default function NgoApplications(){
  const [items,setItems]=useState<any[]>([]); const [status,setStatus]=useState('');
  const load=()=>{ const q = status?`?status=${status}`:''; api.get('/ngos/applications'+q).then(r=>setItems(r.data)); };
  useEffect(()=>{ load(); },[status]);
  const act=async(id:number, s:string)=>{ await api.post(`/ngos/applications/${id}/status`,{status:s}); load(); };
  const color=(s:string)=> s==='accepted'?'green':s==='rejected'?'red':'amber';
  return <div>
    <PageTitle title="Applications" subtitle="Review applicants ranked by AI compatibility score." action={<div className="w-48"><Select value={status} onChange={e=>setStatus(e.target.value)}><option value="">All statuses</option><option value="pending">Pending</option><option value="accepted">Accepted</option><option value="rejected">Rejected</option></Select></div>} />
    <Card><CardBody>
      {items.length===0? <Empty title="No applications" subtitle="Applications to your opportunities will appear here." /> :
      <div className="space-y-4">{items.map((a:any)=>(<div key={a.id} className="p-4 border border-slate-200 rounded-lg">
        <div className="flex items-start justify-between gap-4 flex-wrap">
          <div>
            <div className="flex items-center gap-2 flex-wrap"><span className="font-semibold text-slate-900">{a.volunteer_name}</span><ScorePill score={a.match_score}/><Badge color={color(a.status) as any}>{a.status}</Badge></div>
            <div className="text-sm text-slate-500 mt-0.5">{a.volunteer_email} ? {a.volunteer_city||'?'} ? {a.experience_level||'Experience N/A'}</div>
            <div className="text-sm text-slate-700 mt-2"><span className="text-slate-500">Applied for:</span> <span className="font-medium">{a.opportunity_title}</span></div>
            <div className="text-sm text-slate-600 mt-2">{a.match_explanation}</div>
            {a.skills?.length>0 && <div className="flex flex-wrap gap-1.5 mt-2">{a.skills.slice(0,6).map((s:string)=><Badge key={s} color="slate">{s}</Badge>)}</div>}
            {a.message && <div className="mt-2 text-sm text-slate-600 bg-slate-50 p-2 rounded">"{a.message}"</div>}
          </div>
          <div className="flex gap-2">
            {a.status!=='accepted' && <Button className="px-3 py-1.5 text-xs" onClick={()=>act(a.id,'accepted')}>Accept</Button>}
            {a.status!=='rejected' && <Button variant="outline" className="px-3 py-1.5 text-xs" onClick={()=>act(a.id,'rejected')}>Reject</Button>}
          </div>
        </div>
      </div>))}</div>}
    </CardBody></Card>
  </div>;
}
