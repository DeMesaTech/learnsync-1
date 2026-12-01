import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react';
import { Link, useNavigate, useOutletContext, useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api, post, send, upload, errorText } from '../../app/api';
import { queryClient, useAuth } from '../../app/providers';
import { Dialog } from '../../components/Dialog';
import type { OfferingSummary } from '../academics/types';
import {
  DraftNotices,
  SaveIndicator,
  draftKey,
  useAutosave,
  useFlushOnLeave,
} from './autosave';
import { OutlineView } from './OutlineView';
import { ChaptersStep, GradingStep } from './SyllabusSections';
import {
  emptyChapter,
  attendanceCategoryKeyForPolicy,
  type GradingPolicy,
  type Outline,
  type SyllabusDraftContent,
  type SyllabusRev,
  type SyllabusState,
} from './types';

const STEPS = [
  ['outline', 'Outline'],
  ['grading', 'Grading'],
  ['plan', 'Assessments'],
  ['schedule', 'Schedule'],
  ['review', 'Review'],
] as const;
type Step = (typeof STEPS)[number][0];
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];

/** The usual setup, offered as a SUGGESTION: it only takes effect once the teacher ticks the confirmation. */
const USUAL_POLICY: GradingPolicy = {
  categories: [
    { key: 'attendance', label: 'Attendance', weight: 10 },
    { key: 'quiz', label: 'Quizzes', weight: 25 },
    { key: 'activity', label: 'Activities', weight: 20 },
    { key: 'exam', label: 'Examinations', weight: 45 },
  ],
  online_quiz_categories: [],
  activity_categories: [],
  periods: [
    { key: 'midterm', label: 'Midterm', share: 50 },
    { key: 'finals', label: 'Finals', share: 50 },
  ],
  transmutation: 'raw',
  passing: 75,
  late_attendance_fraction: 0.5,
  attendance_max_points: 1,
  attendance_late_points: 0.5,
  attendance_excused_points: 1,
};
const STARTER_CHAPTERS = ['Chapter 1', 'Chapter 2', 'Chapter 3', 'Chapter 4'];

const KINDS = [
  ['online_quiz', 'Quizzes', 'Quiz', 'quiz'],
  ['activity', 'Activities', 'Activity', 'activity'],
  ['exam', 'Examinations', 'Examination', 'exam'],
] as const;
type Counts = Record<string, { midterm: number; finals: number }>;
const EMPTY_COUNTS: Counts = {
  online_quiz: { midterm: 0, finals: 0 },
  activity: { midterm: 0, finals: 0 },
  exam: { midterm: 0, finals: 0 },
};
const PERIODS = [
  ['midterm', 'Midterm'],
  ['finals', 'Finals'],
] as const;
const MAX_PLANNED = 30;

interface PlanItem {
  kind: string;
  title: string;
  category_key: string | null;
  period: 'midterm' | 'finals';
}

export function buildPlan(counts: Counts, policy: GradingPolicy | null): PlanItem[] {
  const allCategories=policy?.categories.map((category)=>category.key)??[];
  const categoryFor=(kind:string,preferred:string)=>{
    const field=kind==='online_quiz'?'online_quiz_categories':kind==='activity'?'activity_categories':null;
    const allowed=field?policy?.[field]??allCategories:allCategories;
    return allowed.includes(preferred)?preferred:allowed.length===1?allowed[0]:null;
  };
  const out: PlanItem[] = [];
  for (const [kind, , label, key] of KINDS) {
    let n = 0;
    for (const [period, name] of PERIODS) {
      const count = counts[kind]?.[period] ?? 0;
      for (let i = 0; i < count; i++) {
        n++;
        const title =
          kind === 'exam'
            ? count === 1
              ? `${name === 'Finals' ? 'Final' : name} examination`
              : `${name} examination ${i + 1}`
            : `${label} ${n}`;
        out.push({ kind, title, category_key: categoryFor(kind,key), period });
      }
    }
  }
  return out;
}

export function SubjectSetup() {
  const { offering } = useOutletContext<{ offering: OfferingSummary }>();
  const [searchParams] = useSearchParams();
  const initialStep: Step = searchParams.get('step') === 'grading' ? 'grading' : 'outline';
  const url = `/teach/offerings/${offering.id}/syllabus`;
  const query = useQuery({
    queryKey: ['syllabus', offering.id],
    queryFn: () => api<SyllabusState>(url),
  });
  const [message, setMessage] = useState('');
  const [warnings, setWarnings] = useState<string[]>([]);
  const [finished, setFinished] = useState<number | null>(null); // lives here: once published the draft is gone and this component re-renders
  const refresh = useCallback(() =>
    Promise.all(
      ['syllabus', 'assessments', 'items', 'offering', 'my-offerings'].map((k) =>
        queryClient.invalidateQueries({ queryKey: [k] }),
      ),
    ), []);
  if (offering.term_status !== 'active') {
    return (
      <section className="panel">
        <h2>This term is closed</h2>
        <p>Teaching setup is available only while the semester is active.</p>
      </section>
    );
  }
  if (query.isPending || (initialStep === 'grading' && query.isFetching && !query.data?.draft)) return <p>Loading…</p>;
  if (query.error) return <p role="alert">{query.error.message}</p>;
  const { published, draft } = query.data;
  if (finished !== null) {
    return <Done offering={offering} planned={finished} onClose={() => setFinished(null)} />;
  }
  if (draft) {
    return (
      <Flow
        key={draft.id}
        offering={offering}
        draft={draft}
        published={published}
        initialStep={initialStep}
        warnings={warnings}
        onChanged={refresh}
        onFinished={setFinished}
      />
    );
  }
  return (
    <Start
      offering={offering}
      published={published}
      autoStart={initialStep === 'grading'}
      message={message}
      setMessage={setMessage}
      setWarnings={setWarnings}
      onChanged={refresh}
    />
  );
}

function Start({
  offering,
  published,
  autoStart,
  message,
  setMessage,
  setWarnings,
  onChanged,
}: {
  offering: OfferingSummary;
  published: SyllabusRev | null;
  autoStart: boolean;
  message: string;
  setMessage: (m: string) => void;
  setWarnings: (w: string[]) => void;
  onChanged: () => Promise<unknown>;
}) {
  const url = `/teach/offerings/${offering.id}/syllabus`;
  const mine = useQuery({
    queryKey: ['my-offerings'],
    queryFn: () => api<OfferingSummary[]>('/me/offerings'),
  });
  const earlier = (mine.data ?? []).filter((o) => o.id !== offering.id);
  const [source, setSource] = useState('');
  const [busy, setBusy] = useState(false);
  const autoStartRequested = useRef(false);

  const run = useCallback(async (work: () => Promise<unknown>) => {
    setBusy(true);
    setMessage('');
    try {
      await work();
      await onChanged();
    } catch (e) {
      setMessage(errorText(e));
    } finally {
      setBusy(false);
    }
  }, [onChanged, setMessage]);

  const blank = useCallback(() => run(() => post(`${url}/draft`, {})), [run, url]);
  useEffect(() => {
    if (!autoStart || autoStartRequested.current) return;
    autoStartRequested.current = true;
    void blank();
  }, [autoStart, blank]);
  const copy = () =>
    run(async () => {
      const r = await post<{ items: number; assessments: number; skipped_files: number }>(
        `/teach/offerings/${offering.id}/copy-from/${source}`,
        {},
      );
      if (r.skipped_files) {
        setWarnings([
          `${r.skipped_files} file${r.skipped_files === 1 ? ' was' : 's were'} not copied because the original could not be found.`,
        ]);
      }
    });
  const importFile = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    void run(async () => {
      const r = await upload<{ warnings: string[] }>(`${url}/import`, form);
      setWarnings(r.warnings);
    });
  };

  return (
    <>
      <div className="page-heading">
        <div>
          <p className="eyebrow">Set up this subject</p>
          <p className="muted">Build the outline, grading, assessments, and class days. Students see changes after you publish.</p>
        </div>
      </div>
      {message && <p role="alert">{message}</p>}
      {published && (
        <section className="panel">
          <h3>This subject already has a published syllabus</h3>
          <p className="muted">Students keep seeing the published version until you publish again.</p>
          <button className="primary" disabled={busy} onClick={blank}>
            Continue with the guide
          </button>
        </section>
      )}
      {!published && (
        <div className="cards">
          <section className="panel">
            <h3>Copy a previous subject</h3>
            <p className="muted">Copies outline and course materials as drafts, never students, dates, scores, or attempts.</p>
            {mine.isPending ? (
              <p>Loading…</p>
            ) : earlier.length === 0 ? (
              <p className="muted">You have no other subject to copy from.</p>
            ) : (
              <>
                <label>
                  Subject
                  <select value={source} onChange={(e) => setSource(e.target.value)}>
                    <option value="">Choose one…</option>
                    {earlier.map((o) => (
                      <option key={o.id} value={o.id}>
                        {o.subject.code} · {o.subject.title} · {o.term}
                      </option>
                    ))}
                  </select>
                </label>
                <button className="primary" disabled={!source || busy} onClick={copy}>
                  Copy into this subject
                </button>
              </>
            )}
          </section>
          <section className="panel">
            <h3>Import a syllabus file</h3>
            <p className="muted">
              A DOCX or PDF. The outline is read from it and you check the result.
            </p>
            <form onSubmit={importFile}>
              <label>
                Syllabus file
                <input name="file" type="file" required accept=".docx,.pdf" />
              </label>
              <button disabled={busy}>Import</button>
            </form>
          </section>
          <section className="panel">
            <h3>Start from scratch</h3>
            <p className="muted">
              A blank outline with the course name already filled in. A starter outline is
              offered in the next step.
            </p>
            <button className="primary" disabled={busy} onClick={blank}>
              Start
            </button>
          </section>
        </div>
      )}
    </>
  );
}

function Done({offering,planned,onClose}:{offering:OfferingSummary;planned:number;onClose:()=>void}){
  return <Dialog title="Your subject is set up" onClose={onClose} confirmOnClose={false}>
    <p>The syllabus is published. {planned>0?`${planned} planned assessment${planned===1?'':'s'} wait${planned===1?'s':''} as drafts: students cannot see them until you finish and assign them.`:'Add lessons and assessments whenever you are ready.'}</p>
    <div className="actions"><Link className="button primary" to={`/faculty/offerings/${offering.id}/classwork`}>Finish the planned assessments</Link>
      <Link className="button" to={`/faculty/offerings/${offering.id}/classwork`}>Add lessons and materials</Link>
      <Link className="button" to={`/faculty/offerings/${offering.id}/attendance`}>Take attendance</Link></div></Dialog>;
}

function Flow({offering,draft,published,initialStep,warnings,onChanged,onFinished}:{offering:OfferingSummary;draft:SyllabusRev;published:SyllabusRev|null;initialStep:Step;warnings:string[];onChanged:()=>Promise<unknown>;onFinished:(planned:number)=>void}){
  const {session}=useAuth();const navigate=useNavigate();
  const url=`/teach/offerings/${offering.id}/syllabus`;
  const auto=useAutosave<SyllabusDraftContent>({storageKey:draftKey(session?.user?.id,offering.id,'syllabus'),counter:draft.counter,
    initial:{outline:draft.outline,grading_policy:draft.grading_policy},
    save:(v,counter)=>send<{counter:number}>('PUT',`${url}/draft`,{expected_counter:counter,outline:v.outline,grading_policy:v.grading_policy})});
  useFlushOnLeave(auto.status,auto.flush);
  const {outline,grading_policy}=auto.value;
  const [step,setStep]=useState<Step>(initialStep);
  const [message,setMessage]=useState('');
  const [confirmed,setConfirmed]=useState(false);
  const [counts,setCounts]=useState<Counts>({online_quiz:{midterm:2,finals:2},activity:{midterm:1,finals:1},exam:{midterm:1,finals:1}});
  const [planned,setPlanned]=useState(0);
  const [days,setDays]=useState(offering.meeting_days??0);
  const [templateIntro,setTemplateIntro]=useState(false);
  const existing=useQuery({queryKey:['assessments',offering.id],queryFn:()=>api<{id:string}[]>(`/teach/offerings/${offering.id}/assessments`)});
  const set=(next:Partial<SyllabusDraftContent>)=>auto.setValue({outline,grading_policy,...next});
  const index=STEPS.findIndex(s=>s[0]===step);
  const plan=buildPlan(counts,grading_policy);

  async function saveDays(){if(days!==(offering.meeting_days??0)){await send('PUT',`/teach/offerings/${offering.id}/schedule`,{meeting_days:days});await queryClient.invalidateQueries({queryKey:['offering']})}}
  async function go(next:Step){
    setMessage('');
    if(step==='schedule'){try{await saveDays()}catch(e){setMessage(errorText(e));return}}
    if(!await auto.flush()){setMessage('Resolve the save problem above first.');return}
    setStep(next);
  }
  async function createDrafts(){
    setMessage('');
    if(plan.length===0||plan.length>MAX_PLANNED){setMessage(plan.length===0?'Choose at least one item to plan.':`Plan at most ${MAX_PLANNED} items at a time.`);return}
    try{const r=await post<{ids:string[]}>(`/teach/offerings/${offering.id}/assessments/plan`,{plan_key:crypto.randomUUID(),items:plan});
      setPlanned(r.ids.length);await queryClient.invalidateQueries({queryKey:['assessments']})}
    catch(e){setMessage(errorText(e))}
  }
  async function publish(){
    setMessage('');
    try{await saveDays()}catch(e){setMessage(errorText(e));return}
    if(!await auto.flush()){setMessage('Resolve the save problem above before publishing.');return}
    try{await post(`${url}/draft/publish`,{expected_counter:auto.counter()});auto.discardRecovered();onFinished(planned);await onChanged()}
    catch(e){setMessage(errorText(e))}
  }
  async function reload(){const s=await api<SyllabusState>(url);if(!s.draft)throw new Error('The draft no longer exists.');return {value:{outline:s.draft.outline,grading_policy:s.draft.grading_policy},counter:s.draft.counter}}
  const starter=()=>set({outline:{...outline,chapters:[
    ...(templateIntro?[{...emptyChapter(),title:`Introduction to ${offering.subject.title}`,is_intro:true}]:[]),
    ...STARTER_CHAPTERS.map(title=>({...emptyChapter(),title})),
  ]}});
  const topics=outline.chapters.reduce((n,c)=>n+c.topics.length,0);
  const total=(grading_policy?.categories??[]).reduce((a,c)=>a+Number(c.weight||0),0);
  const attendanceCategoryKey=grading_policy?attendanceCategoryKeyForPolicy(grading_policy):null;
  const attendanceCategoryNeedsRebalance=!!grading_policy&&grading_policy.categories.some(category=>
    category.key==='attendance'&&category.weight>0&&attendanceCategoryKey!=='attendance');
  const invalidAttendanceCategory=!!grading_policy&&attendanceCategoryKey!==null
    &&!grading_policy.categories.some(category=>category.key===attendanceCategoryKey);
  const policyOk=!grading_policy||((grading_policy.categories.length===0||Math.abs(total-100)<=0.01)
    &&!attendanceCategoryNeedsRebalance&&!invalidAttendanceCategory);
  const nextBlocked=step==='grading'&&!!grading_policy&&grading_policy.categories.length>0&&(!confirmed||!policyOk);

  return <>
    <div className="page-heading"><div><p className="eyebrow">Set up this subject</p>
      <p className="muted">Step {index+1} of {STEPS.length}. Everything is saved as you go, and nothing reaches students until you publish.</p></div>
      <SaveIndicator status={auto.status} message={auto.message} storageFailed={auto.storageFailed} onRetry={auto.retry}/></div>
    {warnings.map(w=><p className="warn" role="status" key={w}>{w}</p>)}
    <DraftNotices auto={auto} reload={reload} onError={setMessage}/>
    <nav aria-label="Setup steps"><ol className="stepper">{STEPS.map(([id,label],i)=><li key={id} className={i<index?'done':i===index?'current':''}>
      <button type="button" aria-current={id===step?'step':undefined} onClick={()=>void go(id)}><span className="n" aria-hidden="true">{i<index?'✓':i+1}</span> {label}</button></li>)}</ol></nav>

    {step==='outline'&&<>
      {outline.chapters.length===0&&<section className="panel"><h3>Start with a starter outline?</h3><p className="muted">Four chapters that you can rename and fill in. You can also add your own below.</p>
        <label className="inline"><input type="checkbox" checked={templateIntro} onChange={event=>setTemplateIntro(event.target.checked)}/> Include a subject introduction chapter</label>
        <button className="primary" onClick={starter}>Use the starter outline</button></section>}
      <ChaptersStep outline={outline} onChange={(o:Outline)=>set({outline:o})}/></>}

    {step==='grading'&&<>
      {(!grading_policy||grading_policy.categories.length===0)&&<section className="panel"><h3>The usual setup</h3>
        <p className="muted" title="Attendance 10%, Quizzes 25%, Activities 20%, Examinations 45%; Midterm and Finals 50/50; passing 75. This is only a suggestion: nothing is final until you confirm it below.">Suggested weights only; confirm before publishing.</p>
        <button className="primary" onClick={()=>{set({grading_policy:USUAL_POLICY});setConfirmed(false)}}>Use this suggestion</button></section>}
      <GradingStep policy={grading_policy} onChange={(p:GradingPolicy|null)=>{set({grading_policy:p});setConfirmed(false)}}/>
      {grading_policy&&grading_policy.categories.length>0&&<section className="panel">
        <div className={`policy-confirmation${policyOk?' ready':''}`}>
          <label className="inline"><input type="checkbox" checked={confirmed} disabled={!policyOk} aria-describedby="grading-confirmation-note" onChange={e=>setConfirmed(e.target.checked)}/>
            <span>I have checked these weights and confirm them for this subject.</span></label>
          <p id="grading-confirmation-note">{policyOk?'This confirmation is required before publishing.':'Set category weights to 100% to enable confirmation.'}</p>
        </div>
        <p className="muted">LearnSync never guesses percentages: the policy takes effect when you publish.</p></section>}</>}

    {step==='plan'&&<section className="panel"><h3>Plan your assessments <span className="optional-label">Optional</span></h3>
      <p className="muted">Set draft counts by period; fill in assessment details later.</p>
      {plan.some(item=>item.category_key===null)&&<p className="warn" role="status">Some planned drafts have no grading category selected. Assign one in each assessment editor before grading.</p>}
      {!grading_policy&&<p className="warn" role="status">No grading policy yet, so the drafts will have no category. Set grading up in the previous step for better results.</p>}
      {(existing.data?.length??0)>0&&<p className="muted" role="status">This subject already has {existing.data!.length} assessment{existing.data!.length===1?'':'s'}. New drafts are added to them.</p>}
      <div className="actions"><button type="button" disabled={plan.length===0} onClick={()=>setCounts(EMPTY_COUNTS)}>Clear counts</button></div>
      <div className="table-wrap"><table><thead><tr><th>Type</th>{PERIODS.map(([,n])=><th key={n}>{n}</th>)}</tr></thead>
        <tbody>{KINDS.map(([kind,label])=><tr key={kind}><td>{label}</td>{PERIODS.map(([period,n])=><td key={period}>
          <label className="sr-only" htmlFor={`${kind}-${period}`}>{label}, {n}</label>
          <input id={`${kind}-${period}`} type="number" min={0} max={10} value={counts[kind][period]} onChange={e=>setCounts({...counts,[kind]:{...counts[kind],[period]:Math.max(0,Math.min(10,Number(e.target.value)||0))}})}/></td>)}</tr>)}</tbody></table></div>
      <p role="status" className={plan.length>MAX_PLANNED?'error':'muted'}>{plan.length===0?'Nothing planned yet.':`${plan.length} draft${plan.length===1?'':'s'} will be created: ${plan.slice(0,4).map(p=>p.title).join(', ')}${plan.length>4?', …':''}`}</p>
      {planned>0&&<p role="status"><strong>✓ {planned} draft{planned===1?'':'s'} created.</strong> Planning again would add more.</p>}
      {planned===0&&<button className="primary" disabled={plan.length===0||plan.length>MAX_PLANNED} onClick={createDrafts}>Create {plan.length} draft{plan.length===1?'':'s'}</button>}</section>}

    {step==='schedule'&&<section className="panel"><h3>When does the class meet? <span className="optional-label">Optional</span></h3>
      <p className="muted">The attendance register will show these days. You can add or change dates later. Skip this if the schedule varies.</p>
      <fieldset><legend>Class days</legend><div className="chips">{DAYS.map((d,i)=><label className="inline" key={d}><input type="checkbox" checked={(days&(1<<i))!==0} onChange={e=>setDays(e.target.checked?days|(1<<i):days&~(1<<i))}/> {d}</label>)}</div></fieldset></section>}

    {step==='review'&&<>
      <section className="panel"><h3>Review</h3><ul className="rows">
        <li><strong>Outline</strong><span className="muted">{outline.chapters.filter(c=>c.title.trim()).length} chapter{outline.chapters.length===1?'':'s'}, {topics} topic{topics===1?'':'s'}</span></li>
        <li><strong>Grading</strong><span className="muted">{grading_policy&&grading_policy.categories.length>0
          ?`${grading_policy.categories.map(c=>`${c.label} ${c.weight}%`).join(' · ')} · Attendance: ${grading_policy.categories.find(category=>category.key===attendanceCategoryKey)?.label??'not included'}`
          :'No grading policy yet. Grades cannot be calculated until you add one.'}</span></li>
        <li><strong>Planned assessments</strong><span className="muted">{planned>0?`${planned} created in this guide`:'None created in this guide'}{(existing.data?.length??0)>0?` (${existing.data!.length} in the subject)`:''}</span></li>
        <li><strong>Class days</strong><span className="muted">{days===0?'Not set':DAYS.filter((_,i)=>(days&(1<<i))!==0).join(', ')}</span></li></ul></section>
      <OutlineView outline={outline} policy={grading_policy}/>
      <section className="panel"><h3>Publish the syllabus</h3><p className="muted">Students will see the outline and grading policy{published?' as a new version':''}. Planned assessments stay hidden until you finish and assign each one.</p>
        {grading_policy&&grading_policy.categories.length>0&&!confirmed&&<p className="warn" role="status">Confirm your grading weights in the Grading step before publishing.</p>}
        <button className="primary" disabled={!!grading_policy&&grading_policy.categories.length>0&&!confirmed} onClick={publish}>Publish and finish</button></section></>}

    {message&&<p role="alert">{message}</p>}
    <div className="actions"><button disabled={index===0} onClick={()=>void go(STEPS[index-1][0])}>Back</button>
      {index<STEPS.length-1&&<button className="primary" disabled={nextBlocked} onClick={()=>void go(STEPS[index+1][0])}>Next</button>}
      <button onClick={async()=>{if(await auto.flush())navigate(`/faculty/offerings/${offering.id}`)}}>Save and exit</button>
      {nextBlocked&&<button type="button" className="linklike" onClick={()=>void go(STEPS[index+1][0])}>Skip for now</button>}</div>
  </>;
}
