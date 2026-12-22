import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Badge, Empty } from '../../components/ui';

export default function AdminOpportunities(){
  const [items,setItems]=useState<any[]>([]);
  useEffect(()=>{ api.get('/admin/opportunities').then(r=>setItems(r.data)); },[]);
  return <div>
    <PageTitle title="Opportunities" subtitle="All opportunities across the platform." />
    <Card><CardBody>
      {items.length===0? <Empty title="No opportunities" /> :
      <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-slate-500 border-b border-slate-200"><th className="py-3 pr-3">Title</th><th className="py-3 pr-3">NGO</th><th className="py-3 pr-3">Cause</th><th className="py-3 pr-3">City</th><th className="py-3 pr-3">Applications</th><th className="py-3">Status</th></tr></thead><tbody>
        {items.map((o:any)=>(<tr key={o.id} className="border-b border-slate-100 last:border-0"><td className="py-3 pr-3 font-medium text-slate-900">{o.title}</td><td className="py-3 pr-3 text-slate-600">{o.ngo_name}</td><td className="py-3 pr-3">{o.cause_category}</td><td className="py-3 pr-3 text-slate-600">{o.city||'—'}</td><td className="py-3 pr-3">{o.applications_count}</td><td className="py-3"><Badge color={o.is_published?'green':'slate'}>{o.is_published?'Published':'Draft'}</Badge></td></tr>))}
      </tbody></table></div>}
    </CardBody></Card>
  </div>;
}
