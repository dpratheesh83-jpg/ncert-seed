import { useEffect, useState, type FormEvent } from 'react';
import { ask, fetchTopics, fetchMe, fetchProgress, getToken, setToken } from './api/client';
import type { Answer, Exam, Language, Subject } from './types';
import { ExamSubjectPicker } from './components/ExamSubjectPicker';
import { TopicBrowser } from './components/TopicBrowser';
import { Chat } from './components/Chat';
import { AccountPanel } from './components/AccountPanel';
import { ProgressPanel } from './components/ProgressPanel';
import { AdminUpload } from './components/AdminUpload';

export default function App() {
  const [exam, setExam] = useState<Exam>('NEET');
  const [subject, setSubject] = useState<Subject>('Physics');
  const [language, setLanguage] = useState<Language>('en');
  const [topics, setTopics] = useState<string[]>([]);
  const [history, setHistory] = useState<{ question: string; result: Answer }[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [token, setTokenState] = useState<string | null>(() => getToken());
  const [user, setUser] = useState<{ id: string; email: string; is_admin: boolean } | null>(null);
  const [progress, setProgress] = useState<Awaited<ReturnType<typeof fetchProgress>> | null>(null);
  const [accountOpen, setAccountOpen] = useState(false);
  const [contentVersion, setContentVersion] = useState(0);
  useEffect(() => { document.documentElement.lang = language; setHistory([]); setError(''); fetchTopics(exam, subject, language).then(setTopics).catch(e => setError(e.message)); }, [exam, subject, language, contentVersion]);
  useEffect(() => {
    if (!token) { setUser(null); setProgress(null); return; }
    Promise.all([fetchMe(), fetchProgress()]).then(([me, stats]) => { setUser(me); setProgress(stats); })
      .catch(() => { setToken(null); setTokenState(null); setUser(null); });
  }, [token]);
  function onAuthenticated(newToken: string, newUser: { id: string; email: string; is_admin: boolean }) {
    setToken(newToken); setTokenState(newToken); setUser(newUser); setAccountOpen(false);
  }
  function logout() { setToken(null); setTokenState(null); setUser(null); setProgress(null); }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); const form = event.currentTarget; const data = new FormData(form); const question = String(data.get('question') || '').trim();
    if (!question || loading) return;
    setLoading(true); setError('');
    try { const result = await ask(exam, subject, language, question); setHistory(items => [...items, { question, result }]); form.reset(); if (token) fetchProgress().then(setProgress).catch(() => undefined); }
    catch (e) { setError(e instanceof Error ? e.message : 'Request failed.'); }
    finally { setLoading(false); }
  }
  return <main className="shell"><header className="topbar"><a className="brand" href="#">vinaval<span>ai</span></a><div className="top-note">NCERT-aligned study companion <i>●</i> <select aria-label="Answer language" className="language-select" value={language} onChange={e => setLanguage(e.target.value as Language)}><option value="en">ENGLISH</option><option value="ta">தமிழ்</option></select></div><div className="account-controls">{user ? <><span className="account-email">{user.email}</span><button onClick={logout}>{language === 'ta' ? 'வெளியேறு' : 'Sign out'}</button></> : <button onClick={() => setAccountOpen(true)}>{language === 'ta' ? 'உள்நுழை' : 'Sign in'}</button>}</div></header>
    <section className="intro"><div className="eyebrow">{language === 'ta' ? 'உங்கள் படிப்பு இடம் · 01' : 'YOUR STUDY SPACE · 01'}</div><h1>{language === 'ta' ? <>விடையை மட்டும் அல்ல,<br/><em>காரணத்தையும்</em> புரிந்துகொள்.</> : <>Understand the<br/><em>why</em>, not just the answer.</>}</h1><p>{language === 'ta' ? 'கேள்வி கேளுங்கள். தேர்ந்தெடுத்த பாடக்குறிப்புகளின் அடிப்படையில் பதில் பெறுங்கள்.' : "Ask a question. Get an answer rooted in your selected subject's study notes."}</p></section>
    <div className="layout"><aside className="sidebar"><ExamSubjectPicker exam={exam} subject={subject} onExam={setExam} onSubject={setSubject} language={language}/><TopicBrowser topics={topics} language={language} onPick={topic => { const input = document.querySelector<HTMLInputElement>('input[name=question]'); if(input) { input.value = language === 'ta' ? `${topic} பற்றி விளக்கவும்` : `Explain ${topic}`; input.focus(); } }}/>{user && <ProgressPanel progress={progress} language={language}/>} {user?.is_admin && <AdminUpload language={language} onUploaded={() => setContentVersion(value => value + 1)}/> }</aside>
      <section className="workspace"><div className="workspace-head"><div><div className="eyebrow">{language === 'ta' ? 'வினாவல் AI-யிடம் கேளுங்கள்' : 'ASK VINAVAL'}</div><h2>{exam} <span>/</span> {subject}</h2></div><span className="source-tag">{language === 'ta' ? 'ஆதாரத்துடன் பதில்கள்' : 'SOURCE-LED ANSWERS'}</span></div>
        {error && <div className="error">{error} — start the API with <code>uvicorn app.main:app --reload --port 8000</code></div>}
        <Chat history={history} loading={loading} language={language} onSubmit={submit}/>
      </section></div><footer>{language === 'ta' ? 'ஆர்வமுள்ள மாணவர்களுக்காக' : 'Built for curious minds'} <span>·</span> {language === 'ta' ? 'பொருந்தும் விதை உள்ளடக்கத்தின் அடிப்படையில்தான் பதில்கள்.' : 'Answers are limited to matching seed content.'}</footer>{accountOpen && <AccountPanel language={language} onClose={() => setAccountOpen(false)} onAuthenticated={onAuthenticated}/>}</main>;
}
