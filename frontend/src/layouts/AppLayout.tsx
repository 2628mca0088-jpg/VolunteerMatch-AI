import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Home, User, Search, FileText, Calendar, CheckSquare, Building2, LogOut, Bell, MessageSquare, Users } from 'lucide-react';
import { useEffect, useState } from 'react';
import api from '../api/client';

export default function AppLayout(){
  const {user, logout} = useAuth();
  const nav = useNavigate();
  const [unread, setUnread] = useState(0);
  useEffect(()=>{ api.get('/notifications/unread-count').then(r=>setUnread(r.data.count)).catch(()=>{}); },[]);
  const link = (to:string, icon:any, label:string) => (
    <NavLink to={to} className={({isActive})=>`flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium ${isActive?'bg-emerald-50 text-emerald-800':'text-slate-600 hover:bg-slate-100'}`}>{icon}<span>{label}</span></NavLink>
  );
  return <div className="min-h-screen bg-[#f7faf8] flex">
    <aside className="w-64 bg-white border-r border-slate-200 hidden md:flex flex-col">
      <div className="px-5 py-5 border-b border-slate-100">
        <div className="flex items-center gap-2"><div className="w-9 h-9 rounded-lg bg-emerald-700 text-white flex items-center justify-center font-bold">V</div><div><div className="font-bold text-slate-900 leading-tight">VolunteerMatch</div><div className="text-xs text-emerald-700 font-medium">AI</div></div></div>
      </div>
      <nav className="p-3 flex-1 space-y-1">
        {user?.role==='volunteer' && <>
          {link('/volunteer/dashboard', <Home size={18}/>, 'Dashboard')}
          {link('/volunteer/profile', <User size={18}/>, 'My Profile')}
          {link('/volunteer/opportunities', <Search size={18}/>, 'Opportunities')}
          {link('/volunteer/applications', <FileText size={18}/>, 'My Applications')}
          {link('/volunteer/tasks', <CheckSquare size={18}/>, 'My Tasks')}
          {link('/volunteer/calendar', <Calendar size={18}/>, 'Calendar')}
          {link('/volunteer/assistant', <MessageSquare size={18}/>, 'AI Assistant')}
        </>}
        {user?.role==='ngo' && <>
          {link('/ngo/dashboard', <Home size={18}/>, 'Dashboard')}
          {link('/ngo/opportunities', <Building2 size={18}/>, 'Opportunities')}
          {link('/ngo/applications', <FileText size={18}/>, 'Applications')}
          {link('/ngo/tasks', <CheckSquare size={18}/>, 'Tasks')}
          {link('/ngo/calendar', <Calendar size={18}/>, 'Calendar')}
          {link('/ngo/assistant', <MessageSquare size={18}/>, 'AI Assistant')}
        </>}
        {user?.role==='admin' && <>
          {link('/admin/dashboard', <Home size={18}/>, 'Dashboard')}
          {link('/admin/users', <Users size={18}/>, 'Users')}
          {link('/admin/opportunities', <Building2 size={18}/>, 'Opportunities')}
        </>}
      </nav>
      <div className="p-3 border-t border-slate-100">
        <div className="px-3 py-2 mb-2">
          <div className="text-sm font-medium text-slate-900 truncate">{user?.full_name}</div>
          <div className="text-xs text-slate-500 capitalize">{user?.role}</div>
        </div>
        <button onClick={logout} className="flex items-center gap-3 px-3 py-2 rounded-lg text-sm text-slate-600 hover:bg-slate-100 w-full"><LogOut size={18}/> Logout</button>
      </div>
    </aside>
    <div className="flex-1 min-w-0">
      <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-4 md:px-6 sticky top-0 z-10">
        <div className="md:hidden flex items-center gap-2 font-bold text-slate-900"><span className="w-8 h-8 rounded-lg bg-emerald-700 text-white flex items-center justify-center">V</span> VolunteerMatch</div>
        <div className="hidden md:block text-sm text-slate-500">Community impact, intelligently matched.</div>
        <div className="flex items-center gap-3">
          <button onClick={()=>nav(user?.role==='volunteer'?'/volunteer/notifications':user?.role==='ngo'?'/ngo/notifications':'/admin/dashboard')} className="relative p-2 text-slate-500 hover:bg-slate-100 rounded-lg">
            <Bell size={20}/>
            {unread>0 && <span className="absolute -top-0.5 -right-0.5 bg-red-500 text-white text-[10px] rounded-full px-1.5 min-w-[18px] text-center">{unread}</span>}
          </button>
          <div className="w-9 h-9 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center font-semibold text-sm">{user?.full_name?.charAt(0)}</div>
        </div>
      </header>
      <main className="p-4 md:p-6 max-w-7xl mx-auto"><Outlet/></main>
    </div>
  </div>;
}
