import React from 'react';
import { clsx } from 'clsx';

export function Card({className, children}:{className?:string; children:React.ReactNode}){
  return <div className={clsx('bg-white rounded-xl border border-slate-200 shadow-sm', className)}>{children}</div>;
}
export function CardBody({className, children}:{className?:string; children:React.ReactNode}){
  return <div className={clsx('p-5', className)}>{children}</div>;
}
export function Button({className, variant='primary', ...props}: React.ButtonHTMLAttributes<HTMLButtonElement> & {variant?:'primary'|'secondary'|'outline'|'danger'|'ghost'}){
  const styles: any = {
    primary:'bg-emerald-700 hover:bg-emerald-800 text-white',
    secondary:'bg-indigo-600 hover:bg-indigo-700 text-white',
    outline:'border border-slate-300 text-slate-700 hover:bg-slate-50',
    danger:'bg-red-600 hover:bg-red-700 text-white',
    ghost:'text-slate-600 hover:bg-slate-100'
  };
  return <button {...props} className={clsx('inline-flex items-center justify-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition disabled:opacity-60 disabled:cursor-not-allowed', styles[variant], className)} />;
}
export function Input(props: React.InputHTMLAttributes<HTMLInputElement>){
  return <input {...props} className={clsx('w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500', props.className)} />;
}
export function Textarea(props: React.TextareaHTMLAttributes<HTMLTextAreaElement>){
  return <textarea {...props} className={clsx('w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500', props.className)} />;
}
export function Select(props: React.SelectHTMLAttributes<HTMLSelectElement>){
  return <select {...props} className={clsx('w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500 bg-white', props.className)} />;
}
export function Badge({children, color='slate'}:{children:React.ReactNode; color?:'slate'|'green'|'amber'|'red'|'blue'|'indigo'}){
  const m:any={slate:'bg-slate-100 text-slate-700',green:'bg-emerald-100 text-emerald-800',amber:'bg-amber-100 text-amber-800',red:'bg-red-100 text-red-700',blue:'bg-blue-100 text-blue-700',indigo:'bg-indigo-100 text-indigo-700'};
  return <span className={clsx('inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium', m[color])}>{children}</span>;
}
export function Label({children}:{children:React.ReactNode}){ return <label className="block text-sm font-medium text-slate-700 mb-1">{children}</label>; }
export function PageTitle({title, subtitle, action}:{title:string; subtitle?:string; action?:React.ReactNode}){
  return <div className="flex items-start justify-between gap-4 mb-6"><div><h1 className="text-2xl font-bold text-slate-900">{title}</h1>{subtitle && <p className="text-slate-500 mt-1">{subtitle}</p>}</div>{action}</div>;
}
export function StatCard({label,value,icon,sub}:{label:string; value:React.ReactNode; icon?:React.ReactNode; sub?:string}){
  return <Card><CardBody className="flex items-start gap-4"><div className="p-2 rounded-lg bg-emerald-50 text-emerald-700">{icon}</div><div><div className="text-2xl font-bold text-slate-900">{value}</div><div className="text-sm text-slate-500">{label}</div>{sub && <div className="text-xs text-slate-400 mt-1">{sub}</div>}</div></CardBody></Card>;
}
export function Empty({title, subtitle}:{title:string; subtitle?:string}){
  return <div className="text-center py-12"><div className="text-slate-400 text-lg font-medium">{title}</div>{subtitle && <p className="text-slate-500 mt-1 text-sm">{subtitle}</p>}</div>;
}
export function Modal({open, onClose, title, children}:{open:boolean; onClose:()=>void; title:string; children:React.ReactNode}){
  if(!open) return null;
  return <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40" onClick={onClose}>
    <div className="bg-white rounded-xl shadow-xl w-full max-w-lg max-h-[90vh] overflow-auto" onClick={e=>e.stopPropagation()}>
      <div className="flex items-center justify-between px-5 py-4 border-b border-slate-200"><h3 className="font-semibold text-slate-900">{title}</h3><button onClick={onClose} className="text-slate-400 hover:text-slate-700 text-xl">&times;</button></div>
      <div className="p-5">{children}</div>
    </div>
  </div>;
}
export function ScorePill({score}:{score?:number|null}){
  if(score==null) return <Badge color="slate">No score</Badge>;
  const color = score>=75?'green':score>=50?'amber':'red';
  return <span className={clsx('inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold', color==='green'?'bg-emerald-100 text-emerald-800':color==='amber'?'bg-amber-100 text-amber-800':'bg-red-100 text-red-700')}>{score}% match</span>;
}
