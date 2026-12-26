export function TopicBrowser({ topics, onPick, language }: { topics: string[]; onPick: (topic: string) => void; language: 'en' | 'ta' }) {
  const tamil = language === 'ta';
  return <div className="topics"><div className="section-title">02 <span>{tamil ? 'தலைப்புகளை ஆராய்க' : 'EXPLORE TOPICS'}</span></div>{topics.length ? <ul>{topics.map(t=><li key={t}><button onClick={()=>onPick(t)}>{t}<span>↗</span></button></li>)}</ul> : <p className="muted">{tamil ? 'இந்தப் பாடத்திற்கு தலைப்புகள் இன்னும் சேர்க்கப்படவில்லை.' : 'No topics seeded for this subject yet.'}</p>}</div>;
}
