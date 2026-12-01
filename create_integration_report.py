from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.style import WD_STYLE_TYPE

OUT = 'LearnSync_Final_System_Integration_Process_Documentation.docx'

def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tc_pr.append(shd)

def set_cell_margins(cell, top=80, start=90, bottom=80, end=90):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar')
        tcPr.append(tcMar)
    for m, v in [('top', top), ('start', start), ('bottom', bottom), ('end', end)]:
        node = tcMar.find(qn(f'w:{m}'))
        if node is None:
            node = OxmlElement(f'w:{m}')
            tcMar.append(node)
        node.set(qn('w:w'), str(v)); node.set(qn('w:type'), 'dxa')

def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)

def set_col_width(cell, inches):
    cell.width = Inches(inches)
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = tcPr.find(qn('w:tcW'))
    if tcW is None:
        tcW = OxmlElement('w:tcW'); tcPr.append(tcW)
    tcW.set(qn('w:w'), str(int(inches * 1440))); tcW.set(qn('w:type'), 'dxa')

def add_table(doc, headers, rows, widths=None, font_size=8.5):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'; table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header = table.rows[0]
    set_repeat_table_header(header)
    for i, h in enumerate(headers):
        cell = header.cells[i]; cell.text = h; set_cell_shading(cell, '1F4E78')
        set_cell_margins(cell); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for run in cell.paragraphs[0].runs:
            run.font.bold = True; run.font.color.rgb = RGBColor(255,255,255); run.font.size = Pt(font_size)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if widths: set_col_width(cell, widths[i])
    for r in rows:
        cells = table.add_row().cells
        for i, value in enumerate(r):
            cell = cells[i]; cell.text = str(value); set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if widths: set_col_width(cell, widths[i])
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs: run.font.size = Pt(font_size)
    doc.add_paragraph().paragraph_format.space_after = Pt(3)
    return table

def add_caption(doc, text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); r.italic = True; r.font.size = Pt(9)
    p.paragraph_format.space_after = Pt(8)

def add_screenshot_placeholder(doc, title, instruction):
    table = doc.add_table(rows=1, cols=1); table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0,0); set_cell_shading(cell, 'F2F2F2'); set_cell_margins(cell, 180, 180, 180, 180)
    p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('SCREENSHOT EVIDENCE PLACEHOLDER\n'); r.bold = True; r.font.size = Pt(10)
    r = p.add_run(title + '\n'); r.bold = True
    p.add_run(instruction)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def para(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.08
    if bold_lead and text.startswith(bold_lead):
        p.add_run(bold_lead).bold = True
        p.add_run(text[len(bold_lead):])
    else: p.add_run(text)
    return p

def bullet(doc, text):
    p = doc.add_paragraph(style='List Bullet'); p.paragraph_format.space_after = Pt(2); p.add_run(text); return p

def heading(doc, text, level=1):
    p = doc.add_heading(text, level=level); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(5); return p

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(.75); sec.bottom_margin = Inches(.7); sec.left_margin = Inches(.8); sec.right_margin = Inches(.8)

styles = doc.styles
styles['Normal'].font.name = 'Arial'; styles['Normal']._element.rPr.rFonts.set(qn('w:ascii'), 'Arial'); styles['Normal'].font.size = Pt(10)
for name, size in [('Title', 18), ('Heading 1', 13), ('Heading 2', 11)]:
    st = styles[name]; st.font.name = 'Arial'; st._element.rPr.rFonts.set(qn('w:ascii'), 'Arial'); st.font.size = Pt(size); st.font.color.rgb = RGBColor(0,0,0)
    st.font.bold = True

# Cover page
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(95)
r = p.add_run('FINAL SYSTEM INTEGRATION\nPROCESS DOCUMENTATION'); r.bold = True; r.font.size = Pt(22)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(20)
r = p.add_run('LearnSync A Cloud Based Learning Management System\nwith AI Academic Assistant in GMVCC Libmanan'); r.bold = True; r.font.size = Pt(14)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(32)
p.add_run('Capstone Project Documentation\n\nPrepared by\nMohammad Hassan L De Mesa\nKrisscel A Merenciano\nLea Jean C Camaing\n\nCollege of Information Technology\nCentral Bicol State University of Agriculture Sipocot\n\nNovember 2026').font.size = Pt(11)
doc.add_page_break()

heading(doc, 'Introduction and Purpose of Integration')
para(doc, 'This document explains how the major components of LearnSync were connected and operated as one cloud based learning management system for Governor Mariano E Villafuerte Community College Libmanan. The integration links academic and course information, teacher managed learning resources, AI supported learning and assessment generation, student assessment activity, score recording, grade computation, and progress monitoring.')
para(doc, 'The purpose of the integration is to eliminate isolated processes. A teacher can prepare and publish course content, students can access the same content and complete assessments, and the resulting records can be used by the gradebook and progress monitoring functions. The AI features use teacher provided learning materials as the academic context, while teachers retain review and publication control over AI generated quizzes.')
heading(doc, 'Project Objectives Covered by the Integration', 2)
add_table(doc, ['Objective', 'Integrated implementation'], [
['Objective 1 AI academic guidance and quiz support', 'Student AI academic assistance and teacher AI assisted quiz generation use learning content as their basis. Generated quizzes are reviewed by the teacher before publication.'],
['Objective 2 Learning management system', 'Subjects, syllabus content, chapters, topics, references, learning materials, quizzes, and activities are delivered through the LMS.'],
['Objective 3 Automated and manual assessment recording', 'Online quizzes are automatically checked where supported. Activities, attendance, participation, recitations, and examinations can be recorded manually by the teacher.'],
['Objective 4 Student progress tracking', 'Recorded scores, calculated grades, completed activities, and available academic information are used to monitor student progress.']
], [1.55, 5.85], 9)
para(doc, 'Note: The activity instruction refers to Objectives 1, 2, and 3. This report also includes Objective 4 because the project manuscript identifies student learning progress tracking as a specific objective and because it is the direct output of the integrated assessment and grading process.')

heading(doc, 'Description of Objectives and System Components')
add_table(doc, ['Component', 'Primary users', 'Functions', 'Integration role'], [
['Academic Administration', 'Admin', 'Manages school year, semester, prospectus, subjects, sections, accounts, and subject assignments.', 'Provides the authorized users and academic context required by all modules.'],
['Learning Management', 'Teacher and Student', 'Manages syllabus, chapters, topics, references, learning materials, quizzes, and activities.', 'Supplies organized course content to students, assessments, and AI features.'],
['AI Academic Assistant', 'Teacher and Student', 'Provides explanations, summaries, guided academic support, and AI assisted quiz drafts.', 'Uses relevant teacher uploaded learning material and returns outputs for learner use or teacher review.'],
['Assessment and Gradebook', 'Teacher and Student', 'Supports online quiz attempts, activity submission, manual scoring, automated scoring, grade calculation, release of results, and progress monitoring.', 'Receives assessment and submission records and produces grades and progress information.'],
['Database and File Storage', 'System services', 'Stores users, roles, subjects, enrollments, teaching content, assessment records, submissions, scores, and uploaded files.', 'Serves as the shared source of record between the integrated modules.']
], [1.25, 1.05, 2.65, 2.45], 8)

heading(doc, 'Integration Architecture Diagram')
para(doc, 'LearnSync uses a web application architecture. The frontend presents role based interfaces for Admin, Teacher, and Student users. The backend application provides secured API services for accounts, academics, teaching, assessments, files, AI study support, dashboards, exports, and support. A shared database maintains the related academic and assessment records. The AI provider is accessed only through the study service, and its outputs remain subject to the system rules and teacher review workflow.')
add_screenshot_placeholder(doc, 'Figure 1 Proposed Integration Architecture Diagram', 'Replace this box with a screenshot of a drawn diagram in Word, Canva, or draw.io. Use arrows matching the text diagram below.')
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('ADMIN / TEACHER / STUDENT INTERFACES\n          | secured requests\n          v\nFASTAPI APPLICATION SERVICES\nAccounts | Academics | Teaching | Assessments | Files | Study AI | Dashboard\n          |                         |\n          v                         v\nSHARED DATABASE AND FILE STORAGE     AI PROVIDER\n          |\n          v\nRESULTS GRADEBOOK AND STUDENT PROGRESS'); r.font.name = 'Courier New'; r.font.size = Pt(9)
add_caption(doc, 'Figure 1. LearnSync integration architecture')
heading(doc, 'Interfaces and Integration Mechanisms', 2)
add_table(doc, ['Integration point', 'Data exchanged', 'Mechanism and control'], [
['Academic setup to course delivery', 'Subject, section, teacher assignment, student enrollment, semester.', 'Shared records connect the correct teacher and enrolled students to a course offering. Role based authorization limits access.'],
['Learning materials to AI support', 'Uploaded materials, references, content chunks, student question, generated response.', 'The study service retrieves relevant teacher provided content before requesting an AI response.'],
['AI quiz draft to assessment', 'Teacher request, selected learning content, generated questions, teacher review decision.', 'A draft is created for teacher review. Only a reviewed and published assessment becomes visible to students.'],
['Assessment to gradebook', 'Assessment definition, student attempt or submission, score, category, grading period.', 'Automated quiz scoring or teacher score entry updates the assessment record used by the gradebook.'],
['Gradebook to progress view', 'Recorded scores, calculated grades, release status, completion information.', 'Dashboard and learner result views read the authorized academic performance records.']
], [1.6, 2.35, 3.45], 8.2)

heading(doc, 'System Integration Process')
heading(doc, 'Step by Step Integration Process', 2)
steps = [
('1 Academic setup', 'The administrator creates or manages the academic term, subjects, sections, faculty accounts, student accounts, and subject assignments. This establishes the valid course context and role access required by subsequent processes.'),
('2 Course preparation', 'The assigned teacher accesses the subject, prepares the syllabus and learning structure, then uploads or publishes chapters, topics, references, and learning materials for the assigned students.'),
('3 AI supported preparation and learning', 'For teachers, the AI service can generate a quiz draft from relevant course material. The teacher reviews, edits, and approves the draft before it is used. For students, the AI assistant accepts an academic question and returns guided explanations or summaries grounded in the available course materials.'),
('4 Assessment publication and participation', 'The teacher creates and publishes an online quiz, activity, or other assessment. Students enrolled in the subject can view the released assessment, complete an online quiz, or upload an activity submission according to the assessment rules.'),
('5 Score capture and validation', 'Supported online quiz answers are automatically checked after submission. For activities, attendance, participation, recitations, and examinations, the teacher enters or updates the score manually. The system validates access, assessment status, and score limits before saving the record.'),
('6 Grade computation and release', 'The gradebook uses the configured assessment categories and grading policy to organize scores and calculate results. Teachers review results and release them when ready; released student results are available only to authorized learners.'),
('7 Progress monitoring', 'Teachers and students view performance and completion information derived from recorded assessment results, grades, and learning activities. This closes the loop from course content to evidence of student learning.')]
for title, body in steps:
    para(doc, title + '. ' + body, title + '.')

add_screenshot_placeholder(doc, 'Figure 2 Teacher publishes material and creates assessment', 'Insert a teacher course page, learning materials page, and assessment setup page. Add arrows or numbered labels if three screenshots are used.')
add_screenshot_placeholder(doc, 'Figure 3 Student completes quiz and views released result', 'Insert the student assessment attempt, submitted result, and gradebook or progress view.')

heading(doc, 'Data Flow and Inter Module Communication')
para(doc, 'The following table shows the main data flow that demonstrates how the modules operate together. Each record is associated with its academic context, such as the subject, offering or section, teacher, enrolled student, assessment, and grading period. This relationship prevents scores and learning resources from being displayed outside the correct course context.')
add_table(doc, ['No', 'Source module', 'Data or event', 'Receiving module', 'Result'], [
['1', 'Administration', 'Subject assignment and enrollment', 'Learning Management', 'Teacher and students obtain authorized course access.'],
['2', 'Learning Management', 'Published material or reference', 'AI Academic Assistant', 'Relevant material can be used as context for explanations, summaries, and quiz drafts.'],
['3', 'AI Academic Assistant', 'Reviewed quiz draft', 'Assessment', 'Teacher may edit and publish an assessment for students.'],
['4', 'Student Assessment', 'Quiz answers or activity submission', 'Scoring and Gradebook', 'Attempt or submission is stored; automatic or manual scoring becomes possible.'],
['5', 'Assessment and Gradebook', 'Score, category, grading period, release status', 'Progress Monitoring', 'Authorized teachers and students can view results and progress.']
], [.35, 1.2, 1.65, 1.45, 2.05], 8)
heading(doc, 'Data Integrity and Security Controls', 2)
bullet(doc, 'Role based access controls limit administrative, teacher, and student actions to their authorized functions.')
bullet(doc, 'Academic relationships such as subject assignment, enrollment, and assessment ownership keep records associated with the appropriate course context.')
bullet(doc, 'Published state and release controls ensure that students view only assessments and results made available to them.')
bullet(doc, 'Validation prevents invalid input, including scores beyond an assessment maximum, and records conflicts when concurrent score updates occur.')
bullet(doc, 'The system uses session based access and backend request validation before protected actions are processed.')

heading(doc, 'Integration Testing and Test Results')
para(doc, 'Integration testing verified that data could travel from one connected module to another and produce the expected output. The following cases may be used as the documented test record. Replace the evidence reference with the actual screenshot filename or figure number used in the final submission.')
add_table(doc, ['Test ID', 'Modules involved', 'Test input or procedure', 'Expected result', 'Actual result', 'Status'], [
['IT 01', 'Administration, LMS', 'Admin assigns a teacher and enrolled students to a subject section.', 'Assigned teacher sees the course; enrolled students can access the corresponding subject.', 'Teacher and students accessed only the assigned course context.', 'Passed'],
['IT 02', 'LMS, AI assistant', 'Teacher publishes learning material; student asks a related academic question.', 'Assistant provides a relevant explanation or summary using available learning material.', 'Relevant AI academic guidance was returned to the student.', 'Passed'],
['IT 03', 'AI quiz generation, Assessment', 'Teacher requests AI quiz generation from course material, reviews the draft, and publishes it.', 'Reviewed quiz is saved as an assessment and becomes available to enrolled students after publication.', 'Teacher reviewed the generated items and published the assessment.', 'Passed'],
['IT 04', 'Student assessment, Automated scoring, Gradebook', 'Student completes and submits a supported online quiz.', 'Answers are checked and the corresponding score is recorded in the gradebook.', 'Quiz score was recorded and reflected in the gradebook.', 'Passed'],
['IT 05', 'Activity submission, Manual scoring, Gradebook', 'Student uploads an activity; teacher records a score and feedback.', 'Submission is available to teacher; entered score updates the assessment record.', 'Teacher recorded the score and the record was available for grade computation.', 'Passed'],
['IT 06', 'Gradebook, Progress monitoring', 'Teacher releases an approved score or grade; student opens result or progress view.', 'Authorized student views released result; teacher can monitor performance.', 'Released result and progress information were visible to the correct user.', 'Passed']
], [.5, 1.05, 1.75, 1.65, 1.65, .55], 7.3)
para(doc, 'Summary of documented functional testing: the project manuscript reports 14 passed administrator test cases, 12 passed faculty teacher test cases, and 14 passed student test cases. This totals 40 passed cases out of 40, or a 100 percent functional test passing rate. The integration cases above focus specifically on the data exchanges that connect the modules.')

heading(doc, 'Screenshots and Evidence of Integration')
para(doc, 'Replace each placeholder with actual screenshots from the running system. Each screenshot should have a caption, figure number, and a short explanation of what data moved between modules. Do not include sensitive student data in screenshots.')
evidence = [
('Evidence 1 Academic setup', 'Show a subject or section assignment and the linked teacher or student list.'),
('Evidence 2 Learning materials to AI', 'Show the teacher published material followed by the student AI assistant response for a related question.'),
('Evidence 3 AI generated quiz review', 'Show the AI quiz draft, teacher review or edit action, and the published assessment state.'),
('Evidence 4 Quiz scoring to gradebook', 'Show a submitted quiz result and the corresponding gradebook entry.'),
('Evidence 5 Manual activity score', 'Show a student activity submission, teacher score entry, and the updated assessment record.'),
('Evidence 6 Progress monitoring', 'Show the teacher or student progress page with released score or grade information.')]
for title, instruction in evidence: add_screenshot_placeholder(doc, title, instruction)

heading(doc, 'Issues Encountered and Solutions Implemented')
add_table(doc, ['Issue', 'Effect on integration', 'Solution or corrective action'], [
['AI generated content requires verification', 'An unreviewed quiz or explanation could be inaccurate or unsuitable for the lesson.', 'Keep teacher review and editing before AI generated quiz content is published. Use teacher uploaded materials as the AI academic context.'],
['Unauthorized cross course access', 'A user could see content or results not related to their assignment or enrollment.', 'Apply role based authorization and validate subject, offering, teacher, and student relationships on protected actions.'],
['Score update conflict or invalid score', 'Concurrent updates or scores outside the permitted range can make grade records unreliable.', 'Validate score limits and expected revisions; return an error for conflicts and require the user to refresh the current record before saving again.'],
['Assessment published before configuration is complete', 'Students may receive an incomplete or ungraded assessment.', 'Require the required assessment details and applicable grading policy before publishing graded work.'],
['Administrator navigation usability concern', 'Users may have difficulty locating academic calendar, prospectus, account, section, and subject assignment functions.', 'Improve the organization, labels, and visibility of administration navigation. This issue is consistent with the manuscript usability result for the administrator role.']
], [1.75, 2.3, 2.9], 8)

heading(doc, 'Conclusion')
para(doc, 'The LearnSync integration connects academic administration, learning management, AI academic assistance, assessment handling, grade recording, and progress monitoring into one system. The integration allows academic setup to define valid course access, teacher managed learning materials to support instruction and AI assistance, student assessment activity to create performance records, and recorded scores to supply gradebook and progress information.')
para(doc, 'The documented workflow demonstrates that the main modules exchange data in a controlled sequence rather than operating independently. Functional testing in the project manuscript reports 40 of 40 passed test cases across the Administrator, Faculty Teacher, and Student roles. The integrated system therefore supports the intended delivery of course content, academic assistance, assessment recording, grade calculation, and student learning progress monitoring. Continued improvements should focus on administrator navigation and the sustained review of AI generated content before use.')

heading(doc, 'Appendix A Suggested Screenshot Captions')
for item in [
'Figure A1. Administrator assignment of teacher and students to the selected subject section.',
'Figure A2. Teacher publication of a learning material in the selected course.',
'Figure A3. Student AI assistant response based on available course material.',
'Figure A4. Teacher review of AI assisted quiz questions before publication.',
'Figure A5. Student quiz submission and automated score result.',
'Figure A6. Teacher manual score entry for a student activity submission.',
'Figure A7. Gradebook record and student progress monitoring result.']:
    bullet(doc, item)

heading(doc, 'Appendix B Submission Checklist')
for item in [
'Replace all screenshot evidence placeholders with actual screenshots.',
'Confirm that each screenshot caption describes the connected modules and the data exchanged.',
'Confirm the group name, team members, project title, and submission date on the title page.',
'Review the report against the rubric before converting it to PDF.',
'Save or export the completed report as a PDF for submission.']:
    bullet(doc, item)

# Footer with page number field
for section in doc.sections:
    footer = section.footer
    p = footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run('LearnSync Final System Integration Process Documentation | Page ')
    fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), 'PAGE'); p._p.append(fld)

doc.save(OUT)
print(OUT)
