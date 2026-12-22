import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import AppLayout from './layouts/AppLayout';
import LoginPage from './pages/auth/LoginPage';
import RegisterPage from './pages/auth/RegisterPage';
import VDash from './pages/volunteer/Dashboard';
import VProfile from './pages/volunteer/Profile';
import VOpps from './pages/volunteer/Opportunities';
import VOppDetail from './pages/volunteer/OpportunityDetail';
import VApps from './pages/volunteer/Applications';
import VTasks from './pages/volunteer/Tasks';
import VCal from './pages/volunteer/Calendar';
import VAssist from './pages/volunteer/Assistant';
import NDash from './pages/ngo/Dashboard';
import NOpps from './pages/ngo/Opportunities';
import NApps from './pages/ngo/Applications';
import NTasks from './pages/ngo/Tasks';
import NCal from './pages/ngo/Calendar';
import ADash from './pages/admin/Dashboard';
import AUsers from './pages/admin/Users';
import AOpps from './pages/admin/Opportunities';
import Notifications from './pages/shared/Notifications';

function HomeRedirect(){
  const {user, loading} = useAuth();
  if(loading) return <div className="min-h-screen flex items-center justify-center text-slate-500">Loading...</div>;
  if(!user) return <Navigate to="/login" replace />;
  if(user.role==='admin') return <Navigate to="/admin/dashboard" replace />;
  if(user.role==='ngo') return <Navigate to="/ngo/dashboard" replace />;
  return <Navigate to="/volunteer/dashboard" replace />;
}

export default function App(){
  return <AuthProvider>
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage/>} />
        <Route path="/register" element={<RegisterPage/>} />
        <Route path="/" element={<HomeRedirect/>} />

        <Route element={<ProtectedRoute roles={["volunteer"]}><AppLayout/></ProtectedRoute>}>
          <Route path="/volunteer/dashboard" element={<VDash/>} />
          <Route path="/volunteer/profile" element={<VProfile/>} />
          <Route path="/volunteer/opportunities" element={<VOpps/>} />
          <Route path="/volunteer/opportunities/:id" element={<VOppDetail/>} />
          <Route path="/volunteer/applications" element={<VApps/>} />
          <Route path="/volunteer/tasks" element={<VTasks/>} />
          <Route path="/volunteer/calendar" element={<VCal/>} />
          <Route path="/volunteer/assistant" element={<VAssist/>} />
          <Route path="/volunteer/notifications" element={<Notifications/>} />
        </Route>

        <Route element={<ProtectedRoute roles={["ngo"]}><AppLayout/></ProtectedRoute>}>
          <Route path="/ngo/dashboard" element={<NDash/>} />
          <Route path="/ngo/opportunities" element={<NOpps/>} />
          <Route path="/ngo/applications" element={<NApps/>} />
          <Route path="/ngo/tasks" element={<NTasks/>} />
          <Route path="/ngo/calendar" element={<NCal/>} />
          <Route path="/ngo/assistant" element={<VAssist/>} />
          <Route path="/ngo/notifications" element={<Notifications/>} />
        </Route>

        <Route element={<ProtectedRoute roles={["admin"]}><AppLayout/></ProtectedRoute>}>
          <Route path="/admin/dashboard" element={<ADash/>} />
          <Route path="/admin/users" element={<AUsers/>} />
          <Route path="/admin/opportunities" element={<AOpps/>} />
        </Route>

        <Route path="*" element={<HomeRedirect/>} />
      </Routes>
    </BrowserRouter>
  </AuthProvider>;
}
