import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Button, Input, Label, Textarea, Select, Badge, Modal, Empty } from '../../components/ui';

export default function NgoTasks(){
  const [items,setItems]=useState<any[]>([]); const [open,setOpen]=useState(false); const [vols,setVols]=useState<any[]>([]); const [opps,setOpps]=useState<any[]>([]);
  const [form,setForm]=useState<any>({title:'',description:'',priority:'medium',due_date:'',volunteer_id:'',opportunity_id:''});
  const load=()=>api.get('/tasks').then(r=>setItems(r.data));
  useEffect(()=>{ load(); api.get('/ngos/volunteers').then(r=>setVols(r.data)); api.get('/ngos/opportunities').then(r=>setOpps(r.data)); },[]);
  const set=(k:string,v:any)=>setForm((f:any)=>({...f,[k]:v}));
  const create=async()=>{ await api.post('/tasks',{...form, volunteer_id: form.volunteer_id?Number(form.volunteer_id):null, opportunity_id: form.opportunity_id?Number(form.opportunity_id):null, due_date: form.due_date||null}); setOpen(false); setForm({title:'',description:'',priority:'medium',due_date:'',volunteer_id:'',opportunity_id:''}); load(); };
  const color=(s:string)=> s==='completed'?'green':s==='overdue'?'red':s==='in_progress'?'blue':'amber';
  return <div>
    <PageTitle title="Tasks" subtitle="Assign and track tasks for volunteers." action={<Button onClick={()=>setOpen(true)}>Create task</Button>} />
    <Card><CardBody>
      {items.length===0? <Empty title="No tasks yet" subtitle="Create tasks to coordinate volunteer work." /> :
      <div className="space-y-3">{items.map((t:any)=>(<div key={t.id} className="p-4 border border-slate-200 rounded-lg flex justify-between gap-4"><div>
        <div className="font-medium text-slate-900">{t.title}</div>
        <div className="text-sm text-slate-500">{t.volunteer_name||'Unassigned'} {t.opportunity_title?`? ${t.opportunity_title}`:''}</div>
        {t.description && <p className="text-sm text-slate-600 mt-1">{t.description}</p>}
        <div className="flex gap-2 mt-2 items-center"><Badge color={color(t.status) as any}>{t.status.replace('_',' ')}</Badge><span className="text-xs text-slate-500">Priority: {t.priority}</span>{t.due_date && <span className="text-xs text-slate-500">Due {t.due_date}</span>}</div>
      </div></div>))}</div>}
    </CardBody></Card>
    <Modal open={open} onClose={()=>setOpen(false)} title="Create task">
      <div className="space-y-3">
        <div><Label>Title</Label><Input value={form.title} onChange={e=>set('title',e.target.value)} /></div>
        <div><Label>Description</Label><Textarea rows={3} value={form.description} onChange={e=>set('description',e.target.value)} /></div>
        <div className="grid grid-cols-2 gap-3">
          <div><Label>Priority</Label><Select value={form.priority} onChange={e=>set('priority',e.target.value)}><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option></Select></div>
          <div><Label>Due date</Label><Input type="date" value={form.due_date} onChange={e=>set('due_date',e.target.value)} /></div>
        </div>
        <div><Label>Assign to volunteer</Label><Select value={form.volunteer_id} onChange={e=>set('volunteer_id',e.target.value)}><option value="">Unassigned</option>{vols.map((v:any)=><option key={v.volunteer_id} value={v.volunteer_id}>{v.name} ({v.email})</option>)}</Select></div>
        <div><Label>Related opportunity</Label><Select value={form.opportunity_id} onChange={e=>set('opportunity_id',e.target.value)}><option value="">None</option>{opps.map((o:any)=><option key={o.id} value={o.id}>{o.title}</option>)}</Select></div>
        <div className="flex justify-end gap-2"><Button variant="outline" onClick={()=>setOpen(false)}>Cancel</Button><Button onClick={create} disabled={!form.title}>Create</Button></div>
      </div>
    </Modal>
  </div>;
}
