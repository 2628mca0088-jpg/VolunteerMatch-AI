import { createContext, useContext, useEffect, useState } from 'react';
import api from '../api/client';

export type User = { id:number; email:string; full_name:string; role:'volunteer'|'ngo'|'admin'; city?:string; phone?:string; is_verified:boolean };

type AuthCtx = { user: User|null; loading:boolean; login:(email:string,password:string)=>Promise<User>; register:(p:any)=>Promise<void>; logout:()=>void; refresh:()=>Promise<void> };
const Ctx = createContext<AuthCtx>(null as any);
export const useAuth = () => useContext(Ctx);

export function AuthProvider({children}:{children:React.ReactNode}){
  const [user,setUser]=useState<User|null>(null);
  const [loading,setLoading]=useState(true);
  const refresh = async () => {
    const token = localStorage.getItem('access_token');
    if(!token){ setUser(null); setLoading(false); return; }
    try{ const {data}=await api.get('/auth/me'); setUser(data); }
    catch{ localStorage.removeItem('access_token'); setUser(null); }
    finally{ setLoading(false); }
  };
  useEffect(()=>{ refresh(); },[]);
  const login = async (email:string,password:string)=>{
    const {data}=await api.post('/auth/login',{email,password});
    localStorage.setItem('access_token', data.access_token);
    localStorage.setItem('refresh_token', data.refresh_token);
    const me = await api.get('/auth/me'); setUser(me.data); return me.data;
  };
  const register = async (p:any)=>{ await api.post('/auth/register',p); };
  const logout = ()=>{ localStorage.removeItem('access_token'); localStorage.removeItem('refresh_token'); setUser(null); window.location.href='/login'; };
  return <Ctx.Provider value={{user,loading,login,register,logout,refresh}}>{children}</Ctx.Provider>;
}
