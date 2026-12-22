import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Button, Empty } from '../../components/ui';

export default function Notifications(){
  const [items,setItems]=useState<any[]>([]);
  const load=()=>api.get('/notifications').then(r=>setItems(r.data));
  useEffect(()=>{ load(); },[]);
  const markAll=async()=>{ await api.post('/notifications/read-all'); load(); };
  const markOne=async(id:number)=>{ await api.post(`/notifications/${id}/read`); load(); };
  return <div>
    <PageTitle title="Notifications" subtitle="Stay up to date with your volunteering activity." action={<Button variant="outline" onClick={markAll}>Mark all as read</Button>} />
    <Card><CardBody>
      {items.length===0? <Empty title="No notifications" subtitle="You're all caught up." /> :
      <div className="divide-y divide-slate-100">{items.map((n:any)=>(<div key={n.id} className={`py-3 flex items-start justify-between gap-4 ${n.is_read?'opacity-70':''}`}>
        <div><div className="flex items-center gap-2"><span className={`w-2 h-2 rounded-full ${n.is_read?'bg-slate-300':'bg-emerald-500'}`}></span><span className="font-medium text-slate-900">{n.title}</span></div><p className="text-sm text-slate-600 mt-1 ml-4">{n.message}</p><div className="text-xs text-slate-400 mt-1 ml-4">{new Date(n.created_at).toLocaleString()}</div></div>
        {!n.is_read && <button onClick={()=>markOne(n.id)} className="text-xs text-emerald-700 hover:underline shrink-0">Mark read</button>}
      </div>))}</div>}
    </CardBody></Card>
  </div>;
}
