import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, StatCard, Button, ScorePill } from '../../components/ui';
import { Clock, FileText, Award, Sparkles, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function VolunteerDashboard(){
  const [stats,setStats]=useState<any>(null);
  const [recs,setRecs]=useState<any[]>([]);
  useEffect(()=>{ api.get('/volunteers/me/dashboard').then(r=>setStats(r.data)); api.get('/matching/recommendations?limit=3').then(r=>setRecs(r.data)); },[]);
  if(!stats) return <div className="text-slate-500">Loading dashboard...</div>;
  return <div>
    <PageTitle title={`Welcome back, ${stats.welcome_name} ??`} subtitle="Here's your volunteering impact at a glance." action={<Link to="/volunteer/opportunities"><Button>Find opportunities <ArrowRight size={16}/></Button></Link>} />
    <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      <StatCard label="Profile completion" value={`${stats.profile_completion}%`} icon={<Sparkles size={20}/>} sub={stats.profile_completion<100?'Complete your profile for better matches':''} />
      <StatCard label="Pending applications" value={stats.pending_applications} icon={<FileText size={20}/>} />
      <StatCard label="Hours volunteered" value={stats.total_hours} icon={<Clock size={20}/>} />
      <StatCard label="Badges earned" value={stats.badges_earned} icon={<Award size={20}/>} />
    </div>
    <div className="grid lg:grid-cols-3 gap-6">
      <Card className="lg:col-span-2"><CardBody>
        <div className="flex items-center justify-between mb-4"><h2 className="font-semibold text-slate-900">Recommended for you</h2><Link to="/volunteer/opportunities" className="text-sm text-emerald-700 hover:underline">View all</Link></div>
        <div className="space-y-4">
          {recs.map((r:any)=>(<Link to={`/volunteer/opportunities/${r.opportunity_id}`} key={r.opportunity_id} className="block p-4 rounded-lg border border-slate-200 hover:border-emerald-300 hover:bg-emerald-50/30 transition">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="font-medium text-slate-900">{r.title}</div>
                <div className="text-sm text-slate-500">{r.ngo_name} ? {r.city || 'Location flexible'} ? {r.cause_category}</div>
              </div>
              <ScorePill score={r.match_score} />
            </div>
            <p className="text-sm text-slate-600 mt-2 line-clamp-2">{r.explanation}</p>
          </Link>))}
          {recs.length===0 && <div className="text-slate-500 text-sm">No recommendations yet. Complete your profile to get personalized matches.</div>}
        </div>
      </CardBody></Card>
      <Card><CardBody>
        <h2 className="font-semibold text-slate-900 mb-4">Your progress</h2>
        <div className="space-y-4">
          <div><div className="flex justify-between text-sm mb-1"><span className="text-slate-600">Profile completion</span><span className="font-medium">{stats.profile_completion}%</span></div><div className="h-2 bg-slate-100 rounded-full"><div className="h-2 bg-emerald-600 rounded-full" style={{width:`${stats.profile_completion}%`}}/></div></div>
          <div className="pt-2 border-t border-slate-100 space-y-3 text-sm">
            <div className="flex justify-between"><span className="text-slate-600">Accepted applications</span><span className="font-medium text-slate-900">{stats.accepted_applications}</span></div>
            <div className="flex justify-between"><span className="text-slate-600">Completed activities</span><span className="font-medium text-slate-900">{stats.completed_activities}</span></div>
            <div className="flex justify-between"><span className="text-slate-600">Active tasks</span><span className="font-medium text-slate-900">{stats.active_tasks}</span></div>
          </div>
          <Link to="/volunteer/profile" className="block"><Button variant="outline" className="w-full">Update profile</Button></Link>
        </div>
      </CardBody></Card>
    </div>
  </div>;
}
