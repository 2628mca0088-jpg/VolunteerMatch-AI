import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Button, Input, Label, Select, Modal, Empty } from '../../components/ui';

export default function NgoCalendar(){
  const [items,setItems]=useState<any[]>([]); const [opps,setOpps]=useState<any[]>([]); const [open,setOpen]=useState(false);
  const [form,setForm]=useState<any>({opportunity_id:'',title:'',description:'',event_date:'',start_time:'09:00',end_time:'12:00',location:''});
  const load=()=>api.get('/calendar/events').then(r=>setItems(r.data));
  useEffect(()=>{ load(); api.get('/ngos/opportunities').then(r=>setOpps(r.data)); },[]);
  const set=(k:string,v:any)=>setForm((f:any)=>({...f,[k]:v}));
  const create=async()=>{ await api.post('/calendar/events',{...form, opportunity_id:Number(form.opportunity_id)}); setOpen(false); load(); };
  return <div>
    <PageTitle title="Calendar & Events" subtitle="Schedule events for your opportunities." action={<Button onClick={()=>setOpen(true)}>New event</Button>} />
    <Card><CardBody>
      {items.length===0? <Empty title="No events scheduled" subtitle="Create events to coordinate volunteer schedules." /> :
      <div className="space-y-3">{items.map((e:any)=>(<div key={e.id} className="p-4 border border-slate-200 rounded-lg flex justify-between gap-4"><div>
        <div className="font-medium text-slate-900">{e.title}</div>
        <div className="text-sm text-slate-500">{e.opportunity_title} · {e.location||'No location'}</div>
        <div className="text-sm text-slate-600 mt-1">{e.event_date} · {e.start_time} - {e.end_time}</div>
      </div><div className="text-sm text-slate-500">{e.assigned_count} assigned</div></div>))}</div>}
    </CardBody></Card>
    <Modal open={open} onClose={()=>setOpen(false)} title="Create event">
      <div className="space-y-3">
        <div><Label>Opportunity</Label><Select value={form.opportunity_id} onChange={e=>set('opportunity_id',e.target.value)}><option value="">Select opportunity</option>{opps.map((o:any)=><option key={o.id} value={o.id}>{o.title}</option>)}</Select></div>
        <div><Label>Title</Label><Input value={form.title} onChange={e=>set('title',e.target.value)} /></div>
        <div><Label>Date</Label><Input type="date" value={form.event_date} onChange={e=>set('event_date',e.target.value)} /></div>
        <div className="grid grid-cols-2 gap-3"><div><Label>Start time</Label><Input type="time" value={form.start_time} onChange={e=>set('start_time',e.target.value)} /></div><div><Label>End time</Label><Input type="time" value={form.end_time} onChange={e=>set('end_time',e.target.value)} /></div></div>
        <div><Label>Location</Label><Input value={form.location} onChange={e=>set('location',e.target.value)} /></div>
        <div className="flex justify-end gap-2"><Button variant="outline" onClick={()=>setOpen(false)}>Cancel</Button><Button onClick={create} disabled={!form.opportunity_id||!form.title||!form.event_date}>Create</Button></div>
      </div>
    </Modal>
  </div>;
}
