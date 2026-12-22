import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Badge, Button, Select, Empty, Modal, Textarea } from '../../components/ui';

export default function VolunteerTasks(){
  const [items,setItems]=useState<any[]>([]); const [editing,setEditing]=useState<any>(null); const [status,setStatus]=useState(''); const [notes,setNotes]=useState('');
  const load=()=>api.get('/tasks').then(r=>setItems(r.data));
  useEffect(()=>{ load(); },[]);
  const open=(t:any)=>{ setEditing(t); setStatus(t.status); setNotes(t.completion_notes||''); };
  const save=async()=>{ await api.put(`/tasks/${editing.id}`,{status, completion_notes:notes}); setEditing(null); load(); };
  const color=(s:string)=> s==='completed'?'green':s==='overdue'?'red':s==='in_progress'?'blue':'amber';
  return <div>
    <PageTitle title="My Tasks" subtitle="Track and update tasks assigned to you." />
    <Card><CardBody>
      {items.length===0? <Empty title="No tasks assigned" subtitle="Tasks assigned by NGOs will appear here." /> :
      <div className="space-y-3">{items.map((t:any)=>(<div key={t.id} className="p-4 border border-slate-200 rounded-lg flex items-start justify-between gap-4">
        <div>
          <div className="font-medium text-slate-900">{t.title}</div>
          <div className="text-sm text-slate-500 mt-0.5">{t.opportunity_title ? `${t.opportunity_title} ? ` : ''}{t.ngo_name || ''}</div>
          {t.description && <p className="text-sm text-slate-600 mt-2">{t.description}</p>}
          <div className="flex gap-2 mt-2 items-center"><Badge color={color(t.status) as any}>{t.status.replace('_',' ')}</Badge><span className="text-xs text-slate-500">Priority: {t.priority}</span>{t.due_date && <span className="text-xs text-slate-500">Due: {t.due_date}</span>}</div>
        </div>
        <Button variant="outline" onClick={()=>open(t)}>Update</Button>
      </div>))}</div>}
    </CardBody></Card>
    <Modal open={!!editing} onClose={()=>setEditing(null)} title="Update task">
      <div className="space-y-4">
        <div><label className="block text-sm font-medium text-slate-700 mb-1">Status</label><Select value={status} onChange={e=>setStatus(e.target.value)}><option value="pending">Pending</option><option value="in_progress">In progress</option><option value="completed">Completed</option></Select></div>
        <div><label className="block text-sm font-medium text-slate-700 mb-1">Completion notes</label><Textarea rows={3} value={notes} onChange={e=>setNotes(e.target.value)} /></div>
        <div className="flex justify-end gap-2"><Button variant="outline" onClick={()=>setEditing(null)}>Cancel</Button><Button onClick={save}>Save</Button></div>
      </div>
    </Modal>
  </div>;
}
