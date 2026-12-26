import { useState, type FormEvent } from 'react';
import { uploadChunks } from '../api/client';
export function AdminUpload({ language, onUploaded }: { language: 'en' | 'ta'; onUploaded: () => void }) {
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  const ta = language === 'ta';
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setMessage('');
    const formElement = event.currentTarget;
    const form = new FormData(formElement);
    try {
      const parsed = JSON.parse(String(form.get('chunks')));
      if (!Array.isArray(parsed)) throw new Error('Input must be a JSON array');
      const result = await uploadChunks(parsed);
      setMessage(ta ? `${result.created} துண்டுகள் சேர்க்கப்பட்டன` : `Added ${result.created} chunks.`);
      formElement.reset();
      onUploaded();
    } catch (e) { setMessage(e instanceof Error ? e.message : 'Upload failed'); }
    finally { setBusy(false); }
  }
  return <section className="admin-card"><div className="section-title">04 <span>{ta ? 'உள்ளடக்க நிர்வாகம்' : 'ADMIN · ADD CONTENT'}</span></div>
    <form onSubmit={submit}><label htmlFor="chunks-json">{ta ? 'JSON துண்டுகள்' : 'Chunk JSON array'}</label><textarea id="chunks-json" name="chunks" required rows={6} placeholder={'[{"chunk_id":"...","collection":"neet_physics_ta","topic":"...","content":"..."}]'}/><button className="primary-button" disabled={busy}>{ta ? 'துண்டுகளைச் சேர்' : 'Add chunks'}</button></form>{message && <p role="status" className="upload-message">{message}</p>}
  </section>;
}
