import { useEffect, useState } from 'react';
import api from '../../api/client';
import { PageTitle, StatCard, Card, CardBody, Button } from '../../components/ui';
import { Building2, Users, FileText, Clock } from 'lucide-react';
import { Link } from 'react-router-dom';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

export default function NgoDashboard(){
  const [s,setS]=useState<any>(null); const [analytics,setAnalytics]=useState<any>(null);
  useEffect(()=>{ api.get('/ngos/dashboard').then(r=>setS(r.data)); api.get('/analytics/ngo').then(r=>setAnalytics(r.data)); },[]);
  if(!s) return <div>Loading...</div>;
  return <div>
    <PageTitle title={s.organization_name} subtitle="Manage opportunities, applicants, and volunteer impact." action={<Link to="/ngo/opportunities"><Button>Create opportunity</Button></Link>} />
    {s.verification_status!=='verified' && <div className="mb-4 p-3 rounded-lg bg-amber-50 text-amber-800 text-sm">Your organization verification status: <b>{s.verification_status}</b>. Some features may be limited until verified by an admin.</div>}
    <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      <StatCard label="Opportunities" value={s.total_opportunities} icon={<Building2 size={20}/>} sub={`${s.published_opportunities} published`} />
      <StatCard label="Pending applications" value={s.pending_applications} icon={<FileText size={20}/>} />
      <StatCard label="Active volunteers" value={s.active_volunteers} icon={<Users size={20}/>} />
      <StatCard label="Volunteer hours" value={s.total_volunteer_hours} icon={<Clock size={20}/>} />
    </div>
    <div className="grid lg:grid-cols-3 gap-6">
      <Card className="lg:col-span-2"><CardBody>
        <h2 className="font-semibold text-slate-900 mb-4">Applications by month</h2>
        <div className="h-64">
          {analytics?.applications_by_month?.length? <ResponsiveContainer width="100%" height="100%"><BarChart data={analytics.applications_by_month}><CartesianGrid strokeDasharray="3 3" vertical={false}/><XAxis dataKey="month" tick={{fontSize:12}}/><YAxis allowDecimals={false} tick={{fontSize:12}}/><Tooltip/><Bar dataKey="count" fill="#059669" radius={[4,4,0,0]} /></BarChart></ResponsiveContainer>
          : <div className="h-full flex items-center justify-center text-slate-400 text-sm">No application data yet.</div>}
        </div>
      </CardBody></Card>
      <Card><CardBody>
        <h2 className="font-semibold text-slate-900 mb-4">Summary</h2>
        <div className="space-y-3 text-sm">
          <div className="flex justify-between"><span className="text-slate-600">Total applications</span><span className="font-medium">{s.total_applications}</span></div>
          <div className="flex justify-between"><span className="text-slate-600">Accepted</span><span className="font-medium">{s.accepted_applications}</span></div>
          <div className="flex justify-between"><span className="text-slate-600">Events</span><span className="font-medium">{s.total_events}</span></div>
          <div className="flex justify-between"><span className="text-slate-600">Completed activities</span><span className="font-medium">{s.completed_activities}</span></div>
        </div>
        <div className="mt-5 space-y-2">
          <Link to="/ngo/applications" className="block"><Button variant="outline" className="w-full">Review applications</Button></Link>
          <Link to="/ngo/opportunities" className="block"><Button variant="ghost" className="w-full">Manage opportunities</Button></Link>
        </div>
      </CardBody></Card>
    </div>
  </div>;
}
