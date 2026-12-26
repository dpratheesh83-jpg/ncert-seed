import type { Exam, Subject } from '../types';
const subjects: Record<Exam, Subject[]> = { NEET: ['Physics', 'Chemistry', 'Biology'], JEE: ['Physics', 'Chemistry', 'Mathematics'] };
export function ExamSubjectPicker({ exam, subject, onExam, onSubject, language }: { exam: Exam; subject: Subject; onExam: (v: Exam) => void; onSubject: (v: Subject) => void; language: 'en' | 'ta' }) {
  const tamil = language === 'ta';
  const subjectNames: Partial<Record<Subject, string>> = { Physics: 'இயற்பியல்', Chemistry: 'வேதியியல்', Biology: 'உயிரியல்', Mathematics: 'கணிதம்' };
  function chooseExam(value: Exam) { onExam(value); onSubject(subjects[value][0]); }
  return <div className="card picker"><div className="section-title">01 <span>{tamil ? 'படிப்புப் பிரிவைத் தேர்ந்தெடு' : 'CHOOSE YOUR TRACK'}</span></div><label>{tamil ? 'தேர்வு' : 'EXAM'}</label><div className="segmented">{(['NEET','JEE'] as Exam[]).map(x=><button key={x} className={exam===x?'selected':''} onClick={()=>chooseExam(x)}>{x}</button>)}</div><label htmlFor="subject">{tamil ? 'பாடம்' : 'SUBJECT'}</label><select id="subject" value={subject} onChange={e=>onSubject(e.target.value as Subject)}>{subjects[exam].map(x=><option key={x} value={x}>{tamil ? subjectNames[x] : x}</option>)}</select></div>;
}
