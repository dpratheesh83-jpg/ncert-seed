type Progress = { questions_asked: number; grounded_answers: number; topics: { topic: string; count: number }[]; recent: { exam: string; subject: string; topic: string | null; created_at: string }[] };
export function ProgressPanel({ progress, language }: { progress: Progress | null; language: 'en' | 'ta' }) {
  const ta = language === 'ta';
  return <section className="progress-card"><div className="section-title">03 <span>{ta ? 'உங்கள் முன்னேற்றம்' : 'YOUR PROGRESS'}</span></div>
    {progress ? <><div className="progress-stats"><div><strong>{progress.questions_asked}</strong><small>{ta ? 'கேள்விகள்' : 'QUESTIONS'}</small></div><div><strong>{progress.grounded_answers}</strong><small>{ta ? 'ஆதாரப் பதில்கள்' : 'GROUNDED'}</small></div></div>
      {progress.topics.length > 0 ? <ul className="progress-topics">{progress.topics.slice(0, 5).map(item => <li key={item.topic}>{item.topic}<span>{item.count}</span></li>)}</ul> : <p className="muted">{ta ? 'கேள்விகள் கேட்டதும் உங்கள் முன்னேற்றம் இங்கே தோன்றும்.' : 'Ask questions to begin tracking your study activity.'}</p>}</>
      : <p className="muted">{ta ? 'முன்னேற்றத்தை ஏற்ற முடியவில்லை.' : 'Progress is temporarily unavailable.'}</p>}
  </section>;
}
