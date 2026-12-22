import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Badge, ScorePill, Empty } from '../../components/ui';
import { Link } from 'react-router-dom';

export default function Applications(){
  const [items,setItems]=useState<any[]>([]);
  useEffect(()=>{ api.get('/volunteers/me/applications').then(r=>setItems(r.data)); },[]);
  const color=(s:string)=> s==='accepted'?'green':s==='rejected'?'red':s==='withdrawn'?'slate':'amber';
  return <div>
    <PageTitle title="My Applications" subtitle="Track the status of your volunteer applications." />
    <Card><CardBody>
      {items.length===0? <Empty title="No applications yet" subtitle="Browse opportunities and apply to get started." /> :
      <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-slate-500 border-b border-slate-200">
        <th className="py-3 pr-4">Opportunity</th><th className="py-3 pr-4">NGO</th><th className="py-3 pr-4">Match</th><th className="py-3 pr-4">Status</th><th className="py-3 pr-4">Applied</th>
      </tr></thead><tbody>
        {items.map((a:any)=>(<tr key={a.id} className="border-b border-slate-100 last:border-0">
          <td className="py-3 pr-4"><Link to={`/volunteer/opportunities/${a.opportunity_id}`} className="font-medium text-slate-900 hover:text-emerald-700">{a.opportunity_title}</Link></td>
          <td className="py-3 pr-4 text-slate-600">{a.ngo_name}</td>
          <td className="py-3 pr-4"><ScorePill score={a.match_score}/></td>
          <td className="py-3 pr-4"><Badge color={color(a.status) as any}>{a.status}</Badge></td>
          <td className="py-3 pr-4 text-slate-500">{new Date(a.created_at).toLocaleDateString()}</td>
        </tr>))}
      </tbody></table></div>}
    </CardBody></Card>
  </div>;
}
