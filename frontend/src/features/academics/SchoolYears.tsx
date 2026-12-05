import {useState,type FormEvent} from 'react';
import {Link} from 'react-router-dom';
import {useQuery} from '@tanstack/react-query';
import {ApiError,api,post,send,errorText} from '../../app/api';
import {queryClient} from '../../app/providers';
import {Dialog} from '../../components/Dialog';
import type {SchoolYear,Term} from './types';

export function SchoolYears(){
  const years=useQuery({queryKey:['school-years'],queryFn:()=>api<SchoolYear[]>('/school-years')});
  const [creating,setCreating]=useState(false);
  const [editingTerm,setEditingTerm]=useState<Term|null>(null);
  const [editingYear,setEditingYear]=useState<SchoolYear|null>(null);
  const [deactivating,setDeactivating]=useState<Term|null>(null);
  const [activatingTerm,setActivatingTerm]=useState<string|null>(null);
  const [message,setMessage]=useState('');
  const termCount=years.data?.reduce((count,year)=>count+year.terms.length,0)??0;
  const activeTermCount=years.data?.reduce((count,year)=>
    count+year.terms.filter(term=>term.status==='active').length,0)??0;

  async function deactivate(term:Term,password:string){
    try{
      await post(`/terms/${term.id}/close`,{password});
      setMessage(`${term.name} deactivated.`);
      queryClient.invalidateQueries({queryKey:['school-years']});
      return null;
    }catch(e){return errorText(e)}
  }
  async function activate(term:Term){
    setActivatingTerm(term.id);
    setMessage('');
    try{
      await post(`/terms/${term.id}/activate`,{});
      setMessage(`${term.name} activated.`);
      queryClient.invalidateQueries({queryKey:['school-years']});
    }catch(e){
      setMessage(`Could not activate ${term.name}: ${errorText(e)}`);
    }finally{setActivatingTerm(null)}
  }
  return <>
    <div className="settings-page-heading">
      <div className="settings-page-mark" aria-hidden="true">⚙</div>
      <div><p className="eyebrow">Administration</p><h1>Settings</h1>
        <p className="muted">Configure the academic year and the structure used across LearnSync.</p></div>
    </div>
    <div className="settings-layout">
      <div className="settings-main">
        <section className="settings-section-heading">
          <div><p className="eyebrow">School year</p><h2>School years and semesters</h2>
            <p className="muted">Create yearly calendars, prepare semesters, and control when academic records can be changed.</p></div>
          <button className="primary" onClick={()=>{setMessage('');setCreating(true)}}>＋ New school year</button>
        </section>
        {message&&<p role="status" className="settings-message">{message}</p>}
        {years.isPending?<section className="panel settings-empty">Loading school-year settings…</section>
          :years.error?<section className="panel settings-empty"><p role="alert">{years.error.message}</p></section>
          :<>
            <section className="settings-overview" aria-label="Academic calendar overview">
              <article><span className="settings-overview-icon" aria-hidden="true">▦</span><div><strong>{years.data.length}</strong><span>School years</span></div></article>
              <article><span className="settings-overview-icon" aria-hidden="true">◷</span><div><strong>{termCount}</strong><span>Semesters</span></div></article>
              <article><span className="settings-overview-icon" aria-hidden="true">●</span><div><strong>{activeTermCount}</strong><span>Active semesters</span></div></article>
            </section>
            {years.data.length===0?<section className="settings-empty panel">
              <span className="settings-empty-icon" aria-hidden="true">▦</span>
              <h3>No school years configured</h3>
              <p className="muted">Create a school year to set its dates and prepare the first two semesters.</p>
              <button className="primary" onClick={()=>{setMessage('');setCreating(true)}}>Create school year</button>
            </section>:<div className="settings-years">
              {years.data.map(year=>{
                const activeCount=year.terms.filter(term=>term.status==='active').length;
                const draftYear=year.terms.length===2&&year.terms.every(term=>term.status==='draft');
                return <section className="settings-year-card" key={year.id}>
                  <header className="settings-year-header">
                    <span className="settings-year-icon" aria-hidden="true">▦</span>
                    <div className="settings-year-title"><p className="eyebrow">SCHOOL YEAR</p><h3>{year.label}</h3>
                      <p className="muted">{year.start_date} <span aria-hidden="true">→</span> {year.end_date}</p></div>
                    {draftYear&&<span className="badge draft">Draft year</span>}
                    <span className="settings-year-summary">{activeCount} of {year.terms.length} semesters active</span>
                    {draftYear&&<button type="button" onClick={()=>setEditingYear(year)}>Edit draft year</button>}
                    {draftYear&&<Link className="button" to={`/admin/subjects?school_year_id=${encodeURIComponent(year.id)}`}>Edit prospectus</Link>}
                  </header>
                  <div className="settings-terms">{year.terms.map(term=>{
                    const editable=term.status==='draft'||term.status==='scheduled'||term.status==='active';
                    return <article className={`settings-term-card${editable?' editable':''}`} key={term.id}>
                    {editable&&<button type="button" className="settings-term-card-trigger"
                      aria-label={`Edit ${term.name} information`}
                      onClick={()=>setEditingTerm(term)}/>}
                    <div className="settings-term-top">
                      <div><p className="eyebrow">SEMESTER {term.sequence}</p><h4>{term.name}</h4>
                        <p className="settings-term-dates">{term.start_date}<span aria-hidden="true">→</span>{term.end_date}</p></div>
                      <span className={`badge ${term.status}`}>{statusLabel(term.status)}</span>
                    </div>
                    <div className="settings-term-links">
                      <Link to="/admin/students">Student management</Link>
                      <Link to="/admin/offerings">Faculty Management</Link>
                    </div>
                    {(term.status==='draft'||term.status==='scheduled'||term.status==='active')&&
                      <div className="settings-term-actions">
                        {(term.status==='draft'||term.status==='scheduled')&&
                          <button type="button" className="primary" disabled={activatingTerm===term.id}
                            onClick={()=>activate(term)}>
                            {activatingTerm===term.id?'Activating…':'Activate semester'}
                          </button>}
                        {term.status==='active'&&
                          <button type="button" className="danger" onClick={()=>setDeactivating(term)}>Deactivate semester</button>}
                      </div>}
                  </article>;
                  })}</div>
                </section>;
              })}
            </div>}
            <p className="settings-calendar-help"><strong>About semester status</strong>
              <span>New school years and their semesters start as drafts. Edit the year and semester details before activation. Activate a semester when ready; only one can be active at a time. Active semesters close automatically after their end date.</span></p>
          </>}
      </div>
    </div>
    {creating&&<NewYear onClose={()=>setCreating(false)} onDone={()=>{setCreating(false);setMessage('School year created.');queryClient.invalidateQueries({queryKey:['school-years']})}}/>}
    {editingYear&&<EditYear year={editingYear} onClose={()=>setEditingYear(null)} onDone={()=>{setEditingYear(null);setMessage('Draft school-year information updated.');queryClient.invalidateQueries({queryKey:['school-years']})}}/>}
    {editingTerm&&<EditTerm term={editingTerm} onClose={()=>setEditingTerm(null)} onDone={()=>{setEditingTerm(null);setMessage('Semester information updated.');queryClient.invalidateQueries({queryKey:['school-years']})}}/>}
    {deactivating&&<DeactivateTerm term={deactivating} onClose={()=>setDeactivating(null)}
      onSubmit={password=>deactivate(deactivating,password)}/>}
  </>;
}

function DeactivateTerm({term,onClose,onSubmit}:{term:Term;onClose:()=>void;onSubmit:(password:string)=>Promise<string|null>}){
  const [password,setPassword]=useState('');
  const [error,setError]=useState('');
  const [saving,setSaving]=useState(false);

  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    setSaving(true);
    setError('');
    try{
      const result=await onSubmit(password);
      if(result)setError(result);
      else onClose();
    }finally{setSaving(false)}
  }

  return <Dialog title={`Deactivate ${term.name}`} onClose={()=>saving?false:onClose()}>
    <form onSubmit={submit}>
      <p>This immediately prevents academic changes in the semester. Administrators activate semesters manually; active semesters close automatically after their end date.</p>
      <label>Administrator password<input type="password" autoComplete="current-password" value={password}
        onChange={event=>setPassword(event.target.value)} required autoFocus/></label>
      {error&&<p role="alert">{error}</p>}
      <div className="actions"><button type="button" onClick={onClose} disabled={saving}>Cancel</button><button className="danger" type="submit" disabled={saving}>{saving?'Deactivating…':'Deactivate semester'}</button></div>
    </form>
  </Dialog>;
}

function EditYear({year,onClose,onDone}:{year:SchoolYear;onClose:()=>void;onDone:()=>void}){
  const [startYear,setStartYear]=useState(Number(year.label.slice(0,4)));
  const [terms,setTerms]=useState<TermDraft[]>(()=>year.terms.map(term=>({
    name:term.name,sequence:term.sequence,start_date:term.start_date,end_date:term.end_date,
  })));
  const [error,setError]=useState('');
  const [saving,setSaving]=useState(false);
  const patchTerm=(index:number,change:Partial<TermDraft>)=>
    setTerms(current=>current.map((term,i)=>i===index?{...term,...change}:term));

  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    const form=new FormData(event.currentTarget);
    setSaving(true);
    setError('');
    try{
      await send('PATCH',`/school-years/${year.id}`,{
        label:`${startYear}-${startYear+1}`,
        start_date:form.get('start_date'),
        end_date:form.get('end_date'),
        terms,
      });
      onDone();
    }catch(e){setError(errorText(e))}
    finally{setSaving(false)}
  }

  return <Dialog title={`Edit draft school year ${year.label}`} onClose={()=>saving?false:onClose()}>
    <form onSubmit={submit}>
      <label>Starting year<input type="number" min={2000} max={9998} step={1} value={startYear}
        onChange={event=>setStartYear(Number(event.target.value)||2000)}/></label>
      <p className="muted">School year: {startYear}–{startYear+1}</p>
      <div className="grid-2">
        <label>Starts<input name="start_date" type="date" required defaultValue={year.start_date}/></label>
        <label>Ends<input name="end_date" type="date" required defaultValue={year.end_date}/></label>
      </div>
      {terms.map((term,index)=><fieldset key={term.sequence}>
        <legend>Semester {term.sequence}</legend>
        <label>Semester name<input required maxLength={60} value={term.name}
          onChange={event=>patchTerm(index,{name:event.target.value})}/></label>
        <div className="grid-2">
          <label>Starts<input type="date" required value={term.start_date}
            onChange={event=>patchTerm(index,{start_date:event.target.value})}/></label>
          <label>Ends<input type="date" required value={term.end_date}
            onChange={event=>patchTerm(index,{end_date:event.target.value})}/></label>
        </div>
      </fieldset>)}
      <p className="muted">Both semesters must stay within the school-year dates and keep their sequence.</p>
      {error&&<p role="alert">{error}</p>}
      <div className="actions">
        <button type="button" onClick={onClose} disabled={saving}>Cancel</button>
        <button className="primary" disabled={saving}>{saving?'Saving…':'Save school year'}</button>
      </div>
    </form>
  </Dialog>;
}

function EditTerm({term,onClose,onDone}:{term:Term;onClose:()=>void;onDone:()=>void}){
  const [error,setError]=useState('');
  const [saving,setSaving]=useState(false);

  async function submit(event:FormEvent<HTMLFormElement>){
    event.preventDefault();
    const form=new FormData(event.currentTarget);
    setSaving(true);
    setError('');
    try{
      await send('PATCH',`/terms/${term.id}`,{
        name:String(form.get('name')??'').trim(),
        start_date:form.get('start_date'),
        end_date:form.get('end_date'),
      });
      onDone();
    }catch(e){setError(errorText(e))}
    finally{setSaving(false)}
  }

  return <Dialog title={`Edit ${term.name}`} onClose={()=>saving?false:onClose()}>
    <form onSubmit={submit}>
      <label>Semester name<input name="name" required maxLength={60} defaultValue={term.name}/></label>
      <div className="grid-2">
        <label>Starts<input name="start_date" type="date" required defaultValue={term.start_date}/></label>
        <label>Ends<input name="end_date" type="date" required defaultValue={term.end_date}/></label>
      </div>
      {error&&<p role="alert">{error}</p>}
      <div className="actions">
        <button type="button" onClick={onClose} disabled={saving}>Cancel</button>
        <button className="primary" disabled={saving}>{saving?'Saving…':'Save semester'}</button>
      </div>
    </form>
  </Dialog>;
}

interface TermDraft{name:string;sequence:number;start_date:string;end_date:string}
const statusLabel=(status:Term['status'])=>({draft:'Draft',scheduled:'Scheduled',active:'Active',inactive:'Inactive / closed',archived:'Archived'}[status]);
const semesterName=(n:number)=>['1st','2nd','3rd','4th','5th','6th'][n-1]??`${n}th`;
const blankTerms:TermDraft[]=[
  {name:`${semesterName(1)} semester`,sequence:1,start_date:'',end_date:''},
  {name:`${semesterName(2)} semester`,sequence:2,start_date:'',end_date:''},
];

const day=(ms:number)=>new Date(ms).toISOString().slice(0,10);
// ponytail: splits the year at its midpoint; the admin adjusts to the real calendar
function splitYear(start:string,end:string,draft:TermDraft[]){
  const a=Date.parse(start),z=Date.parse(end);if(!(a<z))return draft;
  const mid=a+Math.floor((z-a)/2/864e5)*864e5;
  return draft.map((t,i)=>({...t,start_date:t.start_date||(i?day(mid+864e5):start),end_date:t.end_date||(i?end:day(mid))}));
}

function NewYear({onClose,onDone}:{onClose:()=>void;onDone:()=>void}){
  const [draft,setDraft]=useState(blankTerms);
  const [startYear,setStartYear]=useState(()=>new Date().getFullYear()+1);
  const [error,setError]=useState('');
  const patch=(i:number,change:Partial<TermDraft>)=>setDraft(current=>current.map((term,j)=>j===i?{...term,...change}:term));
  const yearDates=(e:React.ChangeEvent<HTMLInputElement>)=>{
    const form=e.currentTarget.form;
    if(!form)return;
    const values=new FormData(form);
    const start=String(values.get('start_date')??'');
    const end=String(values.get('end_date')??'');
    if(start)setStartYear(Number(start.slice(0,4)));
    setDraft(current=>splitYear(start,end,current));
  };
  async function submit(e:FormEvent<HTMLFormElement>){
    e.preventDefault();const form=new FormData(e.currentTarget);
    try{
      await post('/school-years',{label:`${startYear}-${startYear+1}`,start_date:form.get('start_date'),end_date:form.get('end_date'),
        terms:draft});
      onDone();
    }catch(err){
      const fields=err instanceof ApiError?Object.entries(err.fields).map(([field,text])=>field?`${field}: ${text}`:text).join(' '):'';
      setError(fields||errorText(err));
    }
  }
  return <Dialog title="New school year" onClose={onClose}>
    <form onSubmit={submit}>
      <label>Starting year<input type="number" min={2000} max={9998} step={1} value={startYear}
        onChange={e=>setStartYear(Number(e.target.value)||2000)}/></label>
      <p className="muted">School year: {startYear}–{startYear+1}</p>
      <div className="grid-2"><label>Starts<input name="start_date" type="date" required onChange={yearDates}/></label><label>Ends<input name="end_date" type="date" required onChange={yearDates}/></label></div>
      {draft.map((term,index)=><fieldset key={index}><legend>{term.name}</legend>
        <div className="grid-2">
          <label>Starts<input type="date" required value={term.start_date} onChange={e=>patch(index,{start_date:e.target.value})}/></label>
          <label>Ends<input type="date" required value={term.end_date} onChange={e=>patch(index,{end_date:e.target.value})}/></label>
        </div>
      </fieldset>)}
      <p className="muted">The semesters may have a gap between them. The gap may be used for enrollment and term preparation.</p>
      {error&&<p role="alert">{error}</p>}
      <div className="actions"><button type="button" onClick={onClose}>Cancel</button><button className="primary">Create school year</button></div>
    </form>
  </Dialog>;
}
