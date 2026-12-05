// Admin term workspace: course/year/section filters, inline student editing and withdrawal, the section students page
// (pages, search, status filter, selection across
// pages, withdraw with a reason) and bulk assignment of several subjects to one teacher.
// SELF-PROVISIONING: creates its own school year, section and students, so run it ONLY against a disposable database with the
// development accounts (`python -m app.cli seed-demo`). Refuses unless ADMIN_LISTS_E2E_DISPOSABLE=1.
import {launch,newPage,sessionFor,axe} from './lib.mjs';
if(process.env.ADMIN_LISTS_E2E_DISPOSABLE!=='1'){console.log('Refusing: set ADMIN_LISTS_E2E_DISPOSABLE=1 to confirm this database is disposable.');process.exit(2)}
const results=[];
function check(label,ok,detail=''){results.push(ok);console.log(`${ok?'PASS':'FAIL'} ${label}${detail?' - '+detail:''}`)}
const call=(page,method,path,body)=>page.evaluate(async([method,path,body])=>{
  const s=await (await fetch('/api/auth/session',{credentials:'same-origin'})).json();
  const r=await fetch('/api'+path,{method,credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRF-Token':s.csrf},body:body===undefined?undefined:JSON.stringify(body)});
  let data=null;try{data=await r.json()}catch{data=null}return {status:r.status,data}},[method,path,body]);

const browser=await launch();
try{
  const A=await sessionFor(browser,'admin@example.com');
  const p=await newPage(browser,{state:A,width:1280,height:1000});await p.goto('/admin');await p.waitForLoadState('networkidle');
  const year=(await call(p,'POST','/school-years',{label:'2026-2027',start_date:'2026-06-01',end_date:'2027-04-30',terms:[{name:'First Semester',sequence:1,start_date:'2026-06-01',end_date:'2026-12-31'},{name:'Second Semester',sequence:2,start_date:'2027-01-01',end_date:'2027-04-30'}]})).data;
  const term=year.terms[0];
  await call(p,'POST',`/terms/${term.id}/schedule`);await call(p,'POST',`/terms/${term.id}/activate`);
  const college=(await call(p,'POST','/colleges',{code:'BSE',name:'College of Business and Entrepreneurship'})).data;
  await call(p,'POST',`/terms/${term.id}/sections/bulk`,{college_id:college.id,year_level:1,count:1});
  for(let i=1;i<=27;i++)await call(p,'POST','/accounts',{email:`list${i}@example.com`,display_name:`List Student ${String(i).padStart(2,'0')}`,role:'student',student_number:`L-${i}`});
  const codes=['LST 101','LST 102','LST 201','LST 202'];
  for(const [i,code] of codes.entries())await call(p,'POST','/subjects',{code,title:`List ${code}`,units:'3',year_level:i>=2?2:1,semester:i===3?2:1,college_id:college.id});

  // ---- student management by year, section and course
  await p.goto(`/admin/terms/${term.id}`);await p.waitForLoadState('networkidle');
  const courseFilterOptions=await p.getByLabel('Filter by course').locator('option').allInnerTexts();
  check('Student management Course filter selects colleges/programs, not subjects',
    await p.getByRole('heading',{name:'Student management'}).count()===1&&
    await p.getByLabel('Filter by course').count()===1&&
    courseFilterOptions.some(option=>option.includes('College of Business and Entrepreneurship'))&&
    !courseFilterOptions.some(option=>option.startsWith('LST '))&&
    await p.getByRole('button',{name:'1st year',exact:true}).count()===1&&
    await p.getByLabel('Filter by section').count()===1);
  await p.getByLabel('Filter by section').selectOption({index:0});
  await p.getByRole('link',{name:'Manage roster'}).click();
  await p.waitForURL(/\/sections\/.+\/students$/);  await p.getByRole('heading',{name:'BSE 1A: students'}).waitFor();
  check('Manage students opens its own page with a way back to the term',await p.getByRole('link',{name:/First Semester/}).count()===1);
  await p.getByRole('button',{name:'Add students'}).click();await p.locator('tbody tr').first().waitFor();
  check('Add students lists the people who can be added, 25 to a page',await p.locator('tbody tr').count()===25&&(await p.locator('nav.pager').innerText()).includes('of 30'));
  await p.getByLabel('Rows').selectOption('10');await p.waitForTimeout(500);
  check('the page size can be changed',await p.locator('tbody tr').count()===10);
  await p.getByLabel('Select every student on this page').check();
  await p.getByRole('button',{name:/Next/}).click();await p.waitForTimeout(500);
  await p.getByLabel('Select every student on this page').check();
  check('a selection carries across pages',(await p.locator('.list-tools .primary').innerText())==='Add 20 selected');
  await p.getByLabel('Search',{exact:true}).fill('Student 2');await p.waitForTimeout(700);
  const hits=await p.locator('tbody tr').count();
  check('search narrows the list on the server',hits>0&&hits<10,String(hits));
  check('and the selection is kept while searching',(await p.locator('.list-tools .primary').innerText())==='Add 20 selected');
  await p.getByLabel('Search',{exact:true}).fill('');await p.waitForTimeout(500);
  await p.getByRole('button',{name:'Invited',exact:true}).click();await p.waitForTimeout(500);
  check('the account filter works (27 invited accounts, the 3 demo students are already active)',(await p.locator('nav.pager [role=status]').innerText()).includes('of 27'));
  check('axe finds no violations on the add list',(await axe(p)).length===0);
  await p.locator('.list-tools .primary').click();await p.locator('.toast').waitFor();
  check('Add selected adds them all and says so',(await p.locator('.toast').innerText()).includes('20 students added'));
  await p.getByRole('button',{name:'In this section'}).click();await p.waitForTimeout(600);
  check('they now appear in the section list',(await p.locator('nav.pager [role=status]').innerText()).includes('of 20'));
  await p.getByRole('link',{name:/First Semester/}).click();await p.waitForURL(`/admin/terms/${term.id}`);
  await p.locator('table:has(caption:text("Students in BSE 1A")) tbody tr').first().waitFor();
  check('the year-level view shows student number, name, email and account status',
    await p.locator('table:has(caption:text("Students in BSE 1A")) tbody tr').count()===20&&
    (await p.locator('table:has(caption:text("Students in BSE 1A")) thead').innerText()).includes('Status'));
  const rosterTable=p.locator('table:has(caption:text("Students in BSE 1A"))');
  await rosterTable.getByRole('button',{name:'Sort by ID number ascending'}).click();
  check('the roster ID-number header sorts ascending and exposes its state',
    await rosterTable.locator('thead th').nth(1).getAttribute('aria-sort')==='ascending');
  await rosterTable.getByRole('button',{name:'Sort by ID number descending'}).click();
  check('the roster ID-number header toggles to descending',
    await rosterTable.locator('thead th').nth(1).getAttribute('aria-sort')==='descending');
  const rowHeights=await rosterTable.locator('tbody tr').evaluateAll(rows=>
    rows.map(row=>Math.round(row.getBoundingClientRect().height)));
  check('roster body rows render at a consistent height',new Set(rowHeights).size===1,rowHeights.join(', '));
  check('pending section invitations have a bulk invite action',
    await p.getByRole('button',{name:/Invite all 20 students awaiting invitation/}).isEnabled());
  const editedRow=p.getByRole('row').filter({hasText:'List Student 04'});
  await editedRow.getByRole('button',{name:'Edit'}).click();
  await editedRow.getByLabel('Name for List Student 04').fill('Updated List Student 04');
  await editedRow.getByLabel('ID number for List Student 04').fill('L-EDIT-04');
  await editedRow.getByRole('button',{name:'Save'}).click();await p.waitForTimeout(500);
  check('student information can be edited directly in its roster row',
    await p.getByRole('row').filter({hasText:'Updated List Student 04'}).innerText().then(t=>t.includes('L-EDIT-04')));
  await p.getByRole('link',{name:'Manage roster'}).click();await p.waitForURL(/\/sections\/.+\/students$/);
  await p.getByRole('button',{name:'In this section'}).waitFor();
  await p.getByLabel('Search',{exact:true}).fill('List Student 05');await p.waitForTimeout(600);
  await p.locator('tbody tr').first().getByRole('button',{name:'Withdraw'}).click();
  const wd=p.locator('dialog');
  check('withdrawing needs a reason of at least three characters',await wd.getByRole('button',{name:'Withdraw student'}).isDisabled());
  await wd.getByLabel(/Reason/).fill('ab');
  check('two characters are not enough',await wd.getByRole('button',{name:'Withdraw student'}).isDisabled());
  await wd.getByLabel(/Reason/).fill('Dropped the course');await wd.getByRole('button',{name:'Withdraw student'}).click();await p.locator('.toast').waitFor();
  await p.getByLabel('Search',{exact:true}).fill('');await p.getByRole('button',{name:'Withdrawn',exact:true}).click();await p.waitForTimeout(600);
  check('the Withdrawn filter shows the withdrawn student',await p.locator('tbody tr').count()===1);
  check('the withdrawal reason is in the audit history',JSON.stringify((await call(p,'GET','/audit?page_size=100')).data).includes('Dropped the course'));

  // ---- bulk assignment
  await call(p,'POST',`/terms/${term.id}/sections`,{name:'2A',year_level:2});
  await p.goto(`/admin/terms/${term.id}`);await p.waitForLoadState('networkidle');
  await p.getByRole('button',{name:'Assign subjects'}).click();
  const d=p.locator('dialog');
  await d.getByLabel('College / Program').selectOption(college.id);
  check('subjects stay locked until a faculty member is chosen',await d.locator('.bulk-assignment-add').isDisabled());
  await d.getByLabel('Faculty member').selectOption({label:'Demo faculty 1'});
  await d.getByRole('button',{name:/Add another subject/}).click();
  await d.getByLabel('Filter subjects').fill('LST');
  check('bulk assignment defaults to subjects in the term semester',await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 202'}).count()===0);
  await d.getByLabel('Filter subjects by year level').selectOption('1');
  check('year-level filtering limits subjects to the selected prospectus year',
    await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 101'}).count()===1&&
    await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 201'}).count()===0);
  await d.getByLabel('Filter subjects by year level').selectOption('all');
  await d.getByLabel('Filter subjects by semester').selectOption('all');
  check('all semesters can be shown for intentional off-semester assignments',await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 202'}).count()===1);
  await d.getByLabel('Filter subjects by semester').selectOption('current');
  await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 101'}).getByRole('button',{name:'Add',exact:true}).click();
  await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 201'}).getByRole('button',{name:'Add',exact:true}).click();
  const yearOneSections=d.getByRole('group',{name:'Sections for LST 101'});
  const yearTwoSections=d.getByRole('group',{name:'Sections for LST 201'});
  check('each subject shows only sections from its year level',await yearOneSections.locator('label').count()===1&&(await yearOneSections.innerText()).includes('1A')&&await yearTwoSections.locator('label').count()===1&&(await yearTwoSections.innerText()).includes('2A'));
  check('matching year-level sections start ticked',await yearOneSections.locator('input:checked').count()===1&&await yearTwoSections.locator('input:checked').count()===1);
  await yearTwoSections.locator('input').uncheck();
  check('every selected subject needs a section before Assign is enabled',await d.locator('.actions .primary').isDisabled());
  await yearTwoSections.locator('input').check();
  check('the summary retains the selected subject count without the verbose assignment total',
    (await d.locator('.bulk-assignment-summary').innerText()).includes('2 subjects selected')&&
    !(await d.locator('.bulk-assignment-summary').innerText()).includes('section assignments across'));
  await d.locator('.actions .primary').click();await p.locator('.toast').waitFor();
  const offerings=(await call(p,'GET',`/terms/${term.id}/offerings`)).data.map(o=>`${o.subject.code}:${o.sections.map(s=>s.name)}`).sort();
  check('both subjects were assigned with their year-level sections in one go',offerings.join(' ')==='LST 101:BSE 1A LST 201:2A',offerings.join(' '));
  await p.getByRole('button',{name:'Students',exact:true}).click();
  await p.getByRole('button',{name:'Add section',exact:true}).click();
  const addSection=p.locator('dialog');
  await addSection.getByLabel('Course').selectOption(college.id);
  check('Manage Sections locks year level to the selected year',
    await addSection.getByLabel('Year Level').isDisabled()&&
    await addSection.getByLabel('Year Level').inputValue()==='1');
  check('Manage Sections starts with an empty list for sections added in this dialog',
    await addSection.getByRole('heading',{name:'Manage Sections'}).count()===1&&
    await addSection.getByRole('heading',{name:'Existing Sections'}).count()===0&&
    await addSection.getByText('0 sections',{exact:true}).count()===1&&
    await addSection.locator('.section-name-list').count()===0);
  await addSection.getByRole('button',{name:'Add section to list'}).click();
  await addSection.getByRole('button',{name:'Add section to list'}).click();
  const addedSections=addSection.locator('.section-name-list li');
  check('the list contains only sections added in this dialog',
    await addedSections.count()===2&&
    (await addSection.locator('.section-name-list').innerText()).includes('BSE 1B')&&
    (await addSection.locator('.section-name-list').innerText()).includes('BSE 1C')&&
    !(await addSection.locator('.section-name-list').innerText()).includes('BSE 1A')&&
    await addSection.getByText('2 sections',{exact:true}).count()===1);
  check('only the last added section has a remove control',
    await addedSections.first().locator('button').count()===0&&
    await addedSections.last().getByRole('button',{name:'Remove section BSE 1C'}).count()===1);
  await addSection.getByRole('button',{name:'Remove section BSE 1C'}).click();
  check('removing the last listed section immediately restores its name in the input',
    await addSection.locator('#new-section-name').inputValue()==='BSE 1C'&&
    await addSection.getByText('1 section',{exact:true}).count()===1);
  await addSection.getByRole('button',{name:'Save Sections'}).click();await p.waitForTimeout(500);
  const createdOffering=(await call(p,'GET',`/terms/${term.id}/offerings`)).data.find(o=>o.subject.code==='LST 101');
  check('new sections are not assigned to subject offerings',!createdOffering.sections.some(s=>s.name==='BSE 1B'));
  await p.getByLabel('Filter by course').selectOption(college.id);
  const sectionFilter=p.getByLabel('Filter by section');
  const sectionOptions=await sectionFilter.locator('option').allInnerTexts();
  check('the section filter follows the selected college/program',sectionOptions.some(s=>s.startsWith('BSE 1A'))&&sectionOptions.some(s=>s.startsWith('BSE 1B')));
  const newSectionOption=await sectionFilter.locator('option').filter({hasText:'BSE 1B'}).getAttribute('value');
  await sectionFilter.selectOption(newSectionOption);
  await p.waitForTimeout(500);
  check('the college and section filters scope the roster table',await p.getByText('This section belongs to the selected college/program but has no students yet.').count()===1);
  await p.getByLabel('Filter by course').selectOption('');
  const sectionAOption=await sectionFilter.locator('option').filter({hasText:'BSE 1A'}).getAttribute('value');
  await sectionFilter.selectOption(sectionAOption);
  await p.getByRole('button',{name:'Offerings',exact:true}).click();
  await p.getByRole('button',{name:'Assign subjects'}).click();await d.getByLabel('College / Program').selectOption(college.id);await d.getByLabel('Faculty member').selectOption({label:'Demo faculty 2'});
  await d.getByRole('button',{name:/Add another subject/}).click();await d.getByLabel('Filter subjects').fill('LST 102');
  await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 102'}).getByRole('button',{name:'Add',exact:true}).click();
  await d.locator('.actions .primary').click();await p.locator('.toast').waitFor();
  const teacherFilter=p.getByRole('combobox',{name:'Filter offerings by teacher'});
  check('the offerings list provides a teacher filter when several teachers are assigned',await teacherFilter.count()===1&&await teacherFilter.locator('option').count()===3);
  await teacherFilter.selectOption({label:'Demo faculty 1'});
  check('filtering by teacher shows only that teacher’s assigned subjects',await p.locator('.offerings-table tbody').innerText().then(t=>t.includes('LST 101')&&t.includes('LST 201')&&!t.includes('LST 102')));
  await teacherFilter.selectOption({label:'Demo faculty 2'});
  check('the teacher filter switches the offerings to the selected teacher',await p.locator('.offerings-table tbody').innerText().then(t=>t.includes('LST 102')&&!t.includes('LST 101')));
  await teacherFilter.selectOption('');
  await p.getByRole('button',{name:'Students',exact:true}).click();
  const courseFilter=p.getByLabel('Filter students by course');
  const courseOptions=await courseFilter.locator('option').allInnerTexts();
  check('the student course filter lists only courses assigned to the selected section',
    courseOptions.length===3&&courseOptions.some(option=>option.startsWith('LST 101'))&&
    courseOptions.some(option=>option.startsWith('LST 102'))&&!courseOptions.some(option=>option.startsWith('LST 201')));
  await p.getByRole('button',{name:'Offerings',exact:true}).click();
  await p.getByRole('button',{name:'Assign subjects'}).click();await d.getByLabel('College / Program').selectOption(college.id);await d.getByLabel('Faculty member').selectOption({label:'Demo faculty 1'});
  await d.getByRole('button',{name:/Add another subject/}).click();await d.getByLabel('Filter subjects').fill('LST 101');
  check('a subject the faculty member already has is marked assigned and cannot be added',
    await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 101'}).getByRole('button',{name:'Already assigned'}).isDisabled());
  check('axe finds no violations on the bulk dialog',(await axe(p)).length===0);
  await d.getByRole('button',{name:/Close subject list/}).click();
  await d.getByRole('button',{name:'Cancel'}).click();
  await p.getByRole('button',{name:'Assign subjects'}).click();await d.getByLabel('College / Program').selectOption(college.id);await d.getByLabel('Faculty member').selectOption({label:'Demo faculty 2'});
  await d.getByRole('button',{name:/Add another subject/}).click();await d.getByLabel('Filter subjects').fill('LST 101');
  await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 101'}).getByRole('button',{name:'Add',exact:true}).click();
  const partialAssignment=d.locator('.bulk-assignment-card').filter({hasText:'LST 101'});
  check('a section already assigned to another teacher is disabled',
    await partialAssignment.getByRole('checkbox',{name:/BSE 1A already assigned to Demo faculty 1/}).isDisabled()&&
    await partialAssignment.getByRole('checkbox',{name:'BSE 1B'}).isEnabled());
  await d.getByRole('button',{name:/Close subject list/}).click();
  await d.getByRole('button',{name:'Cancel'}).click();
  await p.getByRole('button',{name:'Edit assignment for LST 101'}).first().click();
  const editAssignment=p.getByRole('dialog');
  check('editing an offering opens the subject-fixed assignment dialog',
    await editAssignment.getByRole('heading',{name:'Edit Subject Assignment'}).count()===1&&
    await editAssignment.locator('.bulk-assignment-card h3').innerText()==='LST 101'&&
    await editAssignment.getByLabel('College / Program').getAttribute('readonly')!==null&&
    await editAssignment.getByLabel('Faculty member (read-only)').isDisabled());
  await editAssignment.getByRole('button',{name:'Cancel'}).click();
  await p.getByRole('button',{name:'View roster for LST 101'}).first().click();
  const rosterDialog=p.getByRole('dialog');
  check('each assignment has one roster modal with its section filter',
    await rosterDialog.getByRole('combobox',{name:'Filter students by section'}).count()===1&&
    await rosterDialog.getByRole('heading',{name:'LST 101 roster'}).count()===1);
  await rosterDialog.getByRole('button',{name:'Close dialog'}).click();
  await p.getByRole('button',{name:'Add section to LST 101'}).first().click();
  const addSections=p.getByRole('dialog');
  await addSections.getByRole('checkbox',{name:'BSE 1B'}).check();
  await addSections.getByRole('button',{name:'Add selected sections'}).click();
  await addSections.waitFor({state:'detached'});
  const updatedSections=(await call(p,'GET',`/terms/${term.id}/offerings`)).data.find(o=>o.subject.code==='LST 101').sections.map(s=>s.name);
  check('adding a section preserves existing assignment sections and adds the selected section',
    updatedSections.includes('BSE 1A')&&updatedSections.includes('BSE 1B'));
  await p.getByRole('button',{name:'Assign subjects'}).click();await d.getByLabel('College / Program').selectOption(college.id);await d.getByLabel('Faculty member').selectOption({label:'Demo faculty 2'});
  await d.getByRole('button',{name:/Add another subject/}).click();await d.getByLabel('Filter subjects').fill('LST 101');
  check('a subject with every program section assigned is disabled in the subject chooser',
    await d.locator('.bulk-assignment-subject-list li').filter({hasText:'LST 101'}).getByRole('button',{name:'All sections assigned'}).isDisabled());
  await d.getByRole('button',{name:/Close subject list/}).click();await d.getByRole('button',{name:'Cancel'}).click();

  // ---- create one new student directly in the selected section
  await p.goto(`/admin/terms/${term.id}`);await p.waitForLoadState('networkidle');
  await p.getByRole('button',{name:'1st year',exact:true}).click();
  await p.getByRole('button',{name:/BSE 1A/}).click();
  await p.getByRole('button',{name:'Add student',exact:true}).click();
  const addStudent=p.getByRole('dialog');
  check('Add student opens a form for a single student with required account fields',
    await addStudent.getByRole('heading',{name:'Add student to BSE 1A'}).count()===1&&
    await addStudent.getByLabel('First name').isVisible()&&
    await addStudent.getByLabel('Last name').isVisible()&&
    await addStudent.getByLabel('Email').isVisible()&&
    await addStudent.getByLabel('Student number').isVisible());
  check('axe finds no violations on the add-student dialog',(await axe(p)).length===0);
  await addStudent.getByLabel('First name').fill('Single');
  await addStudent.getByLabel('Last name').fill('Student');
  await addStudent.getByLabel('Email').fill('list1@example.com');
  await addStudent.getByLabel('Student number').fill('L-DUPLICATE-EMAIL');
  await addStudent.getByRole('button',{name:'Add student',exact:true}).click();
  await addStudent.getByText('An account already uses this email.',{exact:true}).waitFor();
  check('duplicate student email is reported beside the email field',
    await addStudent.getByLabel('Email').getAttribute('aria-invalid')==='true');
  await addStudent.getByLabel('Email').fill('single.student@example.com');
  await addStudent.getByLabel('Student number').fill('L-1');
  await addStudent.getByRole('button',{name:'Add student',exact:true}).click();
  await addStudent.getByText('An account already uses this student number.',{exact:true}).waitFor();
  check('duplicate student number is reported beside its field',
    await addStudent.getByLabel('Student number').getAttribute('aria-invalid')==='true');
  await addStudent.getByLabel('Student number').fill('L-SINGLE');
  await addStudent.getByRole('button',{name:'Add student',exact:true}).click();
  await addStudent.waitFor({state:'detached'});await p.locator('.toast').waitFor();
  await p.getByRole('button',{name:'Add student',exact:true}).click();
  const duplicateStudentName=p.getByRole('dialog');
  await duplicateStudentName.getByLabel('First name').fill('Single');
  await duplicateStudentName.getByLabel('Last name').fill('Student');
  await duplicateStudentName.getByLabel('Email').fill('single.student.duplicate@example.com');
  await duplicateStudentName.getByLabel('Student number').fill('L-SINGLE-DUPLICATE');
  await duplicateStudentName.getByRole('button',{name:'Add student',exact:true}).click();
  await duplicateStudentName.getByText('A student with the full name STUDENT, SINGLE already exists.',{exact:true}).waitFor();
  check('duplicate student full name appears in the dialog heading',
    (await duplicateStudentName.getByRole('heading').innerText()).includes('duplicate full name: Single Student'));
  await duplicateStudentName.getByRole('button',{name:'Cancel'}).click();
  await duplicateStudentName.waitFor({state:'detached'});
  const sectionA=(await call(p,'GET',`/terms/${term.id}/sections`)).data.find(s=>s.name==='BSE 1A');
  const singleRoster=(await call(p,'GET',`/sections/${sectionA.id}/roster?page=1&page_size=100&status=active`)).data;
  check('single student is enrolled and invitation email is queued',
    singleRoster.items.some(student=>student.student_number==='L-SINGLE'&&student.account_status==='invited')&&
    (await p.locator('.toast').innerText()).includes('invitation email is queued'));

  // ---- the teacher invitation form reports duplicate account emails on the field
  await p.goto('/admin/offerings');await p.waitForLoadState('networkidle');
  await p.getByRole('button',{name:'Add teacher',exact:true}).click();
  const addTeacher=p.getByRole('dialog');
  await addTeacher.getByLabel('First name').fill('Duplicate');
  await addTeacher.getByLabel('Last name').fill('Teacher');
  await addTeacher.getByLabel('Email').fill('list1@example.com');
  await addTeacher.getByLabel('College / program').selectOption(college.id);
  await addTeacher.getByRole('button',{name:'Add teacher',exact:true}).click();
  await addTeacher.getByText('An account already uses this email.',{exact:true}).waitFor();
  check('duplicate teacher email is reported beside the email field',
    await addTeacher.getByLabel('Email').getAttribute('aria-invalid')==='true');
  await addTeacher.getByLabel('Email').fill('duplicate.teacher.name@example.com');
  const existingTeacher=(await call(p,'GET','/accounts?role=faculty&page_size=100')).data.find(account=>account.first_name&&account.last_name);
  await addTeacher.getByLabel('First name').fill(existingTeacher.first_name);
  await addTeacher.getByLabel('Middle name').fill(existingTeacher.middle_name||'');
  await addTeacher.getByLabel('Last name').fill(existingTeacher.last_name);
  await addTeacher.getByLabel('Generational suffix (optional)').fill(existingTeacher.suffix||'');
  await addTeacher.getByRole('button',{name:'Add teacher',exact:true}).click();
  await addTeacher.getByText(`A teacher with the full name ${existingTeacher.display_name} already exists.`,{exact:true}).waitFor();
  const enteredTeacherName=[existingTeacher.first_name,existingTeacher.middle_name,existingTeacher.last_name,existingTeacher.suffix].filter(Boolean).join(' ');
  check('duplicate teacher full name appears in the dialog heading',
    (await addTeacher.getByRole('heading').innerText()).includes(`duplicate full name: ${enteredTeacherName}`));
  await addTeacher.getByRole('button',{name:'Cancel'}).click();
  await addTeacher.waitFor({state:'detached'});
  const facultyTable=p.locator('.teacher-account-table');
  await facultyTable.getByRole('button',{name:'Sort by Teacher descending'}).click();
  check('the faculty Teacher header sorts and announces its direction',
    await facultyTable.locator('thead th').nth(1).getAttribute('aria-sort')==='descending');
  await facultyTable.getByRole('button',{name:'Sort by Email ascending'}).click();
  check('the faculty Email header is sortable',
    await facultyTable.locator('thead th').nth(2).getAttribute('aria-sort')==='ascending');
  check('faculty sort buttons fill their header cells',
    await facultyTable.locator('thead th').nth(1).evaluate(cell=>{
      const cellRect=cell.getBoundingClientRect();
      const buttonRect=cell.querySelector('button').getBoundingClientRect();
      return Math.abs(cellRect.width-buttonRect.width)<2&&Math.abs(cellRect.height-buttonRect.height)<2;
    }));
  await p.getByLabel('Select every teacher on this page').check();
  const facultyRowHeights=await facultyTable.locator('tbody tr').evaluateAll(rows=>
    rows.map(row=>Math.round(row.getBoundingClientRect().height)));
  check('faculty selection exposes confirmed bulk actions and consistent row heights',
    await facultyTable.locator('tbody input[type=checkbox]:checked').count()===await facultyTable.locator('tbody tr').count()&&
    await p.getByRole('button',{name:'Clear selection'}).count()===1&&
    facultyRowHeights.length>0&&new Set(facultyRowHeights).size===1&&facultyRowHeights[0]===44);
  await p.getByRole('button',{name:'Clear selection'}).click();

  // ---- teacher import actions reflect only newly importable accounts
  await p.goto('/admin/offerings');await p.waitForLoadState('networkidle');
  const existingFaculty=(await call(p,'GET','/accounts?role=faculty&page_size=100')).data;
  check('the disposable seed has two faculty accounts for import validation',existingFaculty.length>=2);
  const csv=Buffer.from(`email,first_name,last_name\n${existingFaculty[0].email},Existing,Faculty\nteacher-preview-new@example.com,Preview,New\n`);
  await p.getByRole('button',{name:'Import teachers',exact:true}).click();
  const teacherImport=p.getByRole('dialog');
  await teacherImport.getByLabel('Teacher list').setInputFiles({name:'teachers.csv',mimeType:'text/csv',buffer:csv});
  await teacherImport.getByRole('heading',{name:'Preview'}).waitFor();
  await teacherImport.getByLabel('College / program for new teachers').selectOption(college.id);
  await teacherImport.getByRole('button',{name:'Save changes & recheck'}).click();
  const importNewTeacher=teacherImport.getByRole('button',{name:'Import 1 new teacher',exact:true});
  check('teacher import count uses new rows rather than all preview rows',
    await importNewTeacher.isEnabled());
  await teacherImport.getByLabel('Email for row 3').fill(existingFaculty[1].email);
  await teacherImport.getByRole('button',{name:'Save changes & recheck'}).click();
  const noNewTeachers=teacherImport.getByRole('button',{name:'No new teachers to import',exact:true});
  await noNewTeachers.waitFor();
  check('teacher import is disabled when no new rows remain',await noNewTeachers.isDisabled());
}catch(e){console.log('SCRIPT ERROR:',e.message);results.push(false)}
await browser.close();
console.log(`${results.filter(Boolean).length}/${results.length} checks passed`);
process.exit(results.every(Boolean)?0:1);
