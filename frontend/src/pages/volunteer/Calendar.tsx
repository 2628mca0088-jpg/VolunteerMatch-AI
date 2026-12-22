import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Badge, Empty } from '../../components/ui';

export default function VolunteerCalendar(){
  const [items,setItems]=useState<any[]>([]);
  useEffect(()=>{ api.get('/calendar/events').then(r=>setItems(r.data)); },[]);
  const grouped = items.reduce((acc:any,e:any)=>{ (acc[e.event_date]=acc[e.event_date]||[]).push(e); return acc; },{});
  const dates = Object.keys(grouped).sort();
  return <div>
    <PageTitle title="My Calendar" subtitle="Upcoming events and assigned schedules." />
    {items.length===0? <Card><CardBody><Empty title="No upcoming events" subtitle="When an NGO assigns you to an event, it will appear here." /></CardBody></Card> :
    <div className="space-y-4">{dates.map(d=>(<Card key={d}><CardBody>
      <div className="font-semibold text-slate-900 mb-3">{new Date(d+'T00:00:00').toLocaleDateString(undefined,{weekday:'long', year:'numeric', month:'long', day:'numeric'})}</div>
      <div className="space-y-3">{grouped[d].map((e:any)=>(<div key={e.id} className="flex items-start justify-between p-3 bg-slate-50 rounded-lg">
        <div>
          <div className="font-medium text-slate-900">{e.title}</div>
          <div className="text-sm text-slate-500">{e.opportunity_title} {e.location?`? ${e.location}`:''}</div>
          <div className="text-sm text-slate-600 mt-1">{e.start_time} - {e.end_time}</div>
        </div>
        <Badge color="green">Assigned</Badge>
      </div>))}</div>
    </CardBody></Card>))}</div>}
  </div>;
}
