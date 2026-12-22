import { useState } from 'react';
import api from '../../api/client';
import { Card, CardBody, PageTitle, Button, Textarea } from '../../components/ui';
import { Send, Bot, User } from 'lucide-react';

export default function Assistant(){
  const [messages,setMessages]=useState<any[]>([{role:'assistant', text:"Hi! I'm VolunteerMate AI. I can help you find opportunities, improve your profile, or draft application messages. What would you like to do?"}]);
  const [input,setInput]=useState(''); const [loading,setLoading]=useState(false);
  const send=async()=>{ if(!input.trim()) return; const msg=input; setInput(''); setMessages(m=>[...m,{role:'user',text:msg}]); setLoading(true);
    try{ const {data}=await api.post('/ai/chat',{message:msg, context:{page:'assistant'}}); setMessages(m=>[...m,{role:'assistant',text:data.reply, provider:data.provider}]); }
    catch{ setMessages(m=>[...m,{role:'assistant',text:'Sorry, I could not respond right now.'}]); } finally{ setLoading(false); } };
  return <div>
    <PageTitle title="VolunteerMate AI" subtitle="Your assistant for finding opportunities and making an impact." />
    <Card className="max-w-3xl"><CardBody>
      <div className="space-y-4 min-h-[320px] max-h-[55vh] overflow-auto mb-4 pr-1">
        {messages.map((m,i)=>(<div key={i} className={`flex gap-3 ${m.role==='user'?'justify-end':''}`}>
          {m.role==='assistant' && <div className="w-8 h-8 rounded-full bg-emerald-100 text-emerald-700 flex items-center justify-center shrink-0"><Bot size={16}/></div>}
          <div className={`max-w-[80%] rounded-2xl px-4 py-2.5 text-sm whitespace-pre-line ${m.role==='user'?'bg-emerald-700 text-white':'bg-slate-100 text-slate-800'}`}>{m.text}{m.provider && <div className="text-[10px] mt-1 opacity-60">via {m.provider}</div>}</div>
          {m.role==='user' && <div className="w-8 h-8 rounded-full bg-slate-200 text-slate-700 flex items-center justify-center shrink-0"><User size={16}/></div>}
        </div>))}
        {loading && <div className="text-sm text-slate-400">VolunteerMate is thinking...</div>}
      </div>
      <div className="flex gap-2">
        <Textarea rows={2} value={input} onChange={e=>setInput(e.target.value)} placeholder="Ask for opportunity recommendations, profile tips, or help drafting a message..." onKeyDown={e=>{ if(e.key==='Enter' && !e.shiftKey){ e.preventDefault(); send(); } }} />
        <Button onClick={send} disabled={loading} className="self-end"><Send size={16}/></Button>
      </div>
    </CardBody></Card>
  </div>;
}
