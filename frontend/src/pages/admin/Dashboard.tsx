import { useEffect, useState } from 'react';
import api from '../../api/client';
import { PageTitle, StatCard, Card, CardBody } from '../../components/ui';
import { Users, Building2, FileText, Heart, Clock } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, PieChart, Pie, Cell } from 'recharts';

export default function AdminDashboard(){
  const [o,setO]=useState<any>(null); const [a,setA]=useState<any>(null);
  useEffect(()=>{ api.get('/admin/overview').then(r=>setO(r.data)); api.get('/analytics/admin').then(r=>setA(r.data)); },[]);
  if(!o) return <div>Loading...</div>;
  const colors = ['#059669','#4f46e5','#0891b2','#d97706','#dc2626','#7c3aed','#0f766e','#be185d'];
  return <div>
    <PageTitle title="Admin Dashboard" subtitle="Platform overview and moderation." />
    <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
      <StatCard label="Total users" value={o.total_users} icon={<Users size={20}/>} />
      <StatCard label="Volunteers" value={o.total_volunteers} icon={<Heart size={20}/>} />
      <StatCard label="NGOs" value={o.total_ngos} icon={<Building2 size={20}/>} sub={`${o.pending_ngo_verifications} pending verification`} />
      <StatCard label="Opportunities" value={o.total_opportunities} icon={<FileText size={20}/>} />
      <StatCard label="Volunteer hours" value={a?.total_volunteer_hours ?? 0} icon={<Clock size={20}/>} />
    </div>
    <div className="grid lg:grid-cols-2 gap-6">
      <Card><CardBody>
        <h2 className="font-semibold text-slate-900 mb-4">Opportunities by cause</h2>
        <div className="h-72">{a?.popular_causes?.length? <ResponsiveContainer width="100%" height="100%"><BarChart data={a.popular_causes} layout="vertical" margin={{left:20}}><CartesianGrid strokeDasharray="3 3" horizontal={false}/><XAxis type="number" allowDecimals={false}/><YAxis type="category" dataKey="cause" width={120} tick={{fontSize:12}}/><Tooltip/><Bar dataKey="count" fill="#059669" radius={[0,4,4,0]} /></BarChart></ResponsiveContainer> : <div className="h-full flex items-center justify-center text-slate-400">No data</div>}</div>
      </CardBody></Card>
      <Card><CardBody>
        <h2 className="font-semibold text-slate-900 mb-4">Cause distribution</h2>
        <div className="h-72">{a?.popular_causes?.length? <ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={a.popular_causes} dataKey="count" nameKey="cause" outerRadius={100} label={(e:any)=>e.cause}>{a.popular_causes.map((_:any,i:number)=><Cell key={i} fill={colors[i%colors.length]} />)}</Pie><Tooltip/></PieChart></ResponsiveContainer> : <div className="h-full flex items-center justify-center text-slate-400">No data</div>}</div>
      </CardBody></Card>
    </div>
  </div>;
}
