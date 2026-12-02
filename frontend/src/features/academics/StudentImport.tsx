import {useState,type FormEvent} from 'react';
import {Link,useParams} from 'react-router-dom';
import {api,post,upload,errorText} from '../../app/api';
import {queryClient} from '../../app/providers';
import {Dialog} from '../../components/Dialog';
import type {ImportRow,StudentPreview} from './types';

type StudentImportResult={created:number;existing:number;skipped:number;email_scheduled:number;already_committed:boolean};

export function StudentImport({termId:providedTermId,sectionId,sectionName,onClose,onDone}:{termId?:string;sectionId?:string;sectionName?:string;onClose?:()=>void;onDone?:()=>void}){
  const {termId:routeTermId}=useParams();
  const termId=providedTermId??routeTermId;
  const [preview,setPreview]=useState<StudentPreview|null>(null);
  const [result,setResult]=useState<StudentImportResult|null>(null);
  const [error,setError]=useState('');
  const [busy,setBusy]=useState(false);
  const newCount=preview?preview.summary.new:0;

  function showCompletion(completed:StudentImportResult){
    setResult(completed);setPreview(null);
    queryClient.invalidateQueries({queryKey:['sections',termId]});queryClient.invalidateQueries({queryKey:['offerings',termId]});
    queryClient.invalidateQueries({queryKey:['section-roster']});
    queryClient.invalidateQueries({queryKey:['accounts']});
    onDone?.();
  }

  async function submit(e:FormEvent<HTMLFormElement>){
    e.preventDefault();setBusy(true);setError('');setResult(null);
    const form=new FormData(e.currentTarget);
    if(termId)form.set('term_id',termId);
    if(sectionId)form.set('section_id',sectionId);
    try{setPreview(await upload<StudentPreview>('/student-imports',form))}
    catch(err){setError(errorText(err));setPreview(null)}finally{setBusy(false)}
  }
  async function commit(){
    if(!preview)return;
    const selectedPreview=preview;
    setBusy(true);setError('');
    try{
      showCompletion(await post<StudentImportResult>(`/student-imports/${selectedPreview.id}/commit`,{}));
    }catch(err){
      let latest:StudentPreview;
      try{latest=await api<StudentPreview>(`/student-imports/${selectedPreview.id}`)}
      catch(statusError){
        setError(`${errorText(err)} Import status could not be checked: ${errorText(statusError)}`);
        return;
      }
      if(latest.status==='committed'){
        showCompletion({
          created:selectedPreview.summary.new,
          existing:selectedPreview.summary.existing,
          skipped:selectedPreview.summary.errors,
          email_scheduled:0,
          already_committed:true,
        });
      }else setError(errorText(err));
    }finally{setBusy(false)}
  }
  const content=<>
    {!sectionId&&<p className="muted" title="Upload a CSV or Excel file with student_number and email, plus either display_name or firstName, Middle Initial and lastName. Split names are displayed as Last Name, First Name and optional Middle Initial. Excel imports read each worksheet with student columns; CSV imports read the file as one table. You may also include section (an existing section name in this term). Review the result before anything is created.">CSV/XLSX: student number, email, and name.</p>}
    {!preview&&!result&&<section className="panel"><form onSubmit={submit}>
      <label>Student list<input name="file" type="file" required accept=".csv,.xlsx" disabled={busy}/></label>
      <button className="primary" disabled={busy}>{busy?'Checking…':'Preview import'}</button>
    </form></section>}
    {!termId&&<p className="muted">Students can be imported without assigning them to a term section.</p>}
    {error&&<p role="alert">{error}</p>}
    {result&&<section className="panel" role="status"><h2>{result.already_committed?'Import already complete':'Import complete'}</h2>
      <p>{result.created} student{result.created===1?'':'s'} created, {result.existing} already existed, {result.skipped} error row{result.skipped===1?'':'s'} skipped.</p>
      {onClose&&<button type="button" className="primary" onClick={onClose}>Done</button>}</section>}
    {preview&&<>
      <section className="panel">
        <h2>{sectionName?`Preview for ${sectionName}`:'Preview'}</h2>
        <p>{preview.summary.new} new · {preview.summary.existing} existing · <span className={preview.summary.errors?'error':''}>{preview.summary.errors} with errors</span></p>
        {preview.summary.errors>0&&preview.summary.new>0&&<p className="warn" role="status">New rows can be imported; rows with errors will be skipped.</p>}
        <ImportRowsTable label="New rows to import" rows={preview.rows.filter(r=>r.status==='new')}/>
        {preview.summary.existing>0&&<details className="import-row-details">
          <summary>Already existing ({preview.summary.existing})</summary>
          <ImportRowsTable label="Already existing students" rows={preview.rows.filter(r=>r.status==='existing')}/>
        </details>}
        {preview.summary.errors>0&&<section className="import-error-rows" aria-labelledby="student-import-errors">
          <h3 id="student-import-errors">Rows with errors ({preview.summary.errors})</h3>
          <ImportRowsTable label="Rows with errors" rows={preview.rows.filter(r=>r.status==='error')}/>
        </section>}
      </section>
      <div className="actions student-import-actions"><button className="primary" disabled={busy||newCount===0} onClick={commit}>{busy?'Importing students…':newCount===0?'No new rows to import':`Import ${newCount} new student${newCount===1?'':'s'}${preview.summary.errors?`, skip ${preview.summary.errors} error row${preview.summary.errors===1?'':'s'}`:''}`}</button></div>
    </>}
  </>;
  if(onClose)return <Dialog title={sectionName?`Import students into ${sectionName}`:'Import students'} onClose={()=>busy?false:onClose()} className="import-dialog">{content}</Dialog>;
  return <><p className="back"><Link to="/admin/students">← Student management</Link></p><h1>Import students</h1>{content}</>;
}

function ImportRowsTable({label,rows}:{label:string;rows:ImportRow[]}){
  return <div className="table-wrap" tabIndex={0} role="region" aria-label={label}>
    {rows.length===0?<p>No new rows to import.</p>:<table><thead><tr><th>Row</th><th>Student no.</th><th>Name</th><th>Email</th><th>Section</th><th>Result</th></tr></thead>
      <tbody>{rows.map(r=><tr key={r.row} className={r.status==='error'?'row-error':''}>
        <td>{r.source_sheet ? `${r.source_sheet}, row ${r.source_row}` : r.row}</td><td>{r.student_number}</td><td>{r.display_name}</td><td>{r.email}</td><td>{r.section||'—'}</td>
        <td>{r.status==='error'?r.errors.map(m=><div className="error" key={m}>{m}</div>):r.status}</td></tr>)}</tbody></table>}
  </div>;
}
