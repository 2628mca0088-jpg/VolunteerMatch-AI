import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Input, Select, Badge, ScorePill, Button, Empty } from '../../components/ui';
import { MapPin, Calendar, Clock, Search, Heart } from 'lucide-react';

export default function Opportunities(){
  const [items,setItems]=useState<any[]>([]); const [loading,setLoading]=useState(true);
  const [q,setQ]=useState(''); const [cause,setCause]=useState(''); const [mode,setMode]=useState(''); const [sort,setSort]=useState('match');
  const load=()=>{ setLoading(true); const p = new URLSearchParams(); if(q) p.set('q',q); if(cause) p.set('cause',cause); if(mode) p.set('work_mode',mode); if(sort) p.set('sort',sort); api.get('/opportunities?'+p.toString()).then(r=>setItems(r.data)).finally(()=>setLoading(false)); };
  useEffect(()=>{ load(); },[sort]);
  const save=async(id:number)=>{ await api.post(`/opportunities/${id}/save`); load(); };
  return <div>
    <PageTitle title="Discover opportunities" subtitle="Find volunteer roles matched to your skills, interests, and availability." />
    <Card className="mb-6"><CardBody>
      <div className="grid md:grid-cols-5 gap-3">
        <div className="md:col-span-2 relative"><Search size={16} className="absolute left-3 top-3 text-slate-400"/><Input className="pl-9" placeholder="Search by title or keyword" value={q} onChange={e=>setQ(e.target.value)} onKeyDown={e=>e.key==='Enter'&&load()} /></div>
        <Select value={cause} onChange={e=>setCause(e.target.value)}><option value="">All causes</option>{['Education','Environment','Healthcare','Animal Welfare','Women Empowerment','Community Development','Disaster Relief','Child Welfare'].map(c=><option key={c} value={c}>{c}</option>)}</Select>
        <Select value={mode} onChange={e=>setMode(e.target.value)}><option value="">Any mode</option><option value="onsite">On-site</option><option value="remote">Remote</option><option value="hybrid">Hybrid</option></Select>
        <Select value={sort} onChange={e=>setSort(e.target.value)}><option value="match">Sort: Best match</option><option value="newest">Sort: Newest</option></Select>
      </div>
      <div className="mt-3 flex gap-2"><Button onClick={load}>Search</Button><Button variant="ghost" onClick={()=>{setQ('');setCause('');setMode(''); setTimeout(load,0);}}>Clear</Button></div>
    </CardBody></Card>
    {loading? <div className="text-slate-500">Loading opportunities...</div> :
    items.length===0? <Empty title="No opportunities found" subtitle="Try adjusting your filters." /> :
    <div className="grid md:grid-cols-2 gap-4">
      {items.map((o:any)=>(<Card key={o.id} className="hover:shadow-md transition"><CardBody>
        <div className="flex items-start justify-between gap-3">
          <div>
            <Link to={`/volunteer/opportunities/${o.id}`} className="font-semibold text-slate-900 hover:text-emerald-700">{o.title}</Link>
            <div className="text-sm text-slate-500 mt-0.5">{o.ngo_name}</div>
          </div>
          <div className="flex items-center gap-2">
            <ScorePill score={o.match_score} />
            <button onClick={()=>save(o.id)} className={`p-2 rounded-lg hover:bg-slate-100 ${o.is_saved?'text-red-500':'text-slate-400'}`} title="Save"><Heart size={16} fill={o.is_saved?'currentColor':'none'}/></button>
          </div>
        </div>
        <p className="text-sm text-slate-600 mt-3 line-clamp-2">{o.description}</p>
        <div className="flex flex-wrap gap-2 mt-3 text-xs text-slate-500">
          <span className="inline-flex items-center gap-1"><MapPin size={13}/>{o.city||o.location||'Remote'}</span>
          {o.start_date && <span className="inline-flex items-center gap-1"><Calendar size={13}/>{o.start_date}</span>}
          <span className="inline-flex items-center gap-1"><Clock size={13}/>{o.work_mode}</span>
        </div>
        <div className="flex flex-wrap gap-1.5 mt-3">
          <Badge color="indigo">{o.cause_category}</Badge>
          {(o.required_skills||[]).slice(0,3).map((s:string)=><Badge key={s} color="slate">{s}</Badge>)}
        </div>
        <div className="flex items-center justify-between mt-4 pt-3 border-t border-slate-100">
          <span className="text-xs text-slate-500">{o.accepted_count}/{o.volunteers_required} volunteers ? {o.my_application_status?`Applied (${o.my_application_status})`:'Open'}</span>
          <Link to={`/volunteer/opportunities/${o.id}`}><Button variant="outline" className="px-3 py-1.5 text-xs">View details</Button></Link>
        </div>
      </CardBody></Card>))}
    </div>}
  </div>;
}
