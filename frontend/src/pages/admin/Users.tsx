import { useEffect, useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Badge, Button, Empty } from '../../components/ui';

export default function AdminUsers(){
  const [items,setItems]=useState<any[]>([]);
  const load=()=>api.get('/admin/users').then(r=>setItems(r.data));
  useEffect(()=>{ load(); },[]);
  const toggle=async(id:number)=>{ await api.post(`/admin/users/${id}/toggle-active`); load(); };
  const verify=async(id:number, status:string)=>{ await api.post(`/admin/ngos/${id}/verify`,{status}); load(); };
  return <div>
    <PageTitle title="Users" subtitle="Manage platform users and NGO verifications." />
    <Card><CardBody>
      {items.length===0? <Empty title="No users" /> :
      <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-slate-500 border-b border-slate-200"><th className="py-3 pr-3">Name</th><th className="py-3 pr-3">Email</th><th className="py-3 pr-3">Role</th><th className="py-3 pr-3">City</th><th className="py-3 pr-3">Status</th><th className="py-3">Actions</th></tr></thead><tbody>
        {items.map((u:any)=>(<tr key={u.id} className="border-b border-slate-100 last:border-0">
          <td className="py-3 pr-3 font-medium text-slate-900">{u.full_name}{u.organization_name && <div className="text-xs text-slate-500">{u.organization_name}</div>}</td>
          <td className="py-3 pr-3 text-slate-600">{u.email}</td>
          <td className="py-3 pr-3"><Badge color={u.role==='admin'?'indigo':u.role==='ngo'?'blue':'green'}>{u.role}</Badge></td>
          <td className="py-3 pr-3 text-slate-600">{u.city||'?'}</td>
          <td className="py-3 pr-3"><div className="flex gap-1 flex-wrap"><Badge color={u.is_active?'green':'red'}>{u.is_active?'Active':'Inactive'}</Badge>{u.role==='ngo' && <Badge color={u.verification_status==='verified'?'green':u.verification_status==='rejected'?'red':'amber'}>{u.verification_status}</Badge>}</div></td>
          <td className="py-3"><div className="flex gap-2 flex-wrap">
            {u.role!=='admin' && <Button variant="outline" className="px-2 py-1 text-xs" onClick={()=>toggle(u.id)}>{u.is_active?'Deactivate':'Activate'}</Button>}
            {u.role==='ngo' && u.verification_status!=='verified' && <Button className="px-2 py-1 text-xs" onClick={()=>verify(u.id,'verified')}>Verify NGO</Button>}
            {u.role==='ngo' && u.verification_status==='pending' && <Button variant="ghost" className="px-2 py-1 text-xs text-red-600" onClick={()=>verify(u.id,'rejected')}>Reject</Button>}
          </div></td>
        </tr>))}
      </tbody></table></div>}
    </CardBody></Card>
  </div>;
}
