import { useState, type FormEvent } from 'react';
import { authenticate } from '../api/client';

type User = { id: string; email: string; is_admin: boolean };
export function AccountPanel({ onAuthenticated, onClose, language }: { onAuthenticated: (token: string, user: User) => void; onClose: () => void; language: 'en' | 'ta' }) {
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const ta = language === 'ta';
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError('');
    const form = new FormData(event.currentTarget);
    try {
      const result = await authenticate(mode, String(form.get('email')), String(form.get('password')));
      onAuthenticated(result.access_token, result.user);
    } catch (e) { setError(e instanceof Error ? e.message : 'Authentication failed'); }
    finally { setBusy(false); }
  }
  return <div className="account-overlay" role="presentation" onMouseDown={e => { if (e.target === e.currentTarget) onClose(); }}><section className="account-card" role="dialog" aria-modal="true" aria-labelledby="account-title">
    <button className="close-button" onClick={onClose} aria-label={ta ? 'மூடு' : 'Close'}>×</button>
    <div className="eyebrow">VINAVAL AI · ACCOUNT</div><h2 id="account-title">{mode === 'login' ? (ta ? 'மீண்டும் வருக' : 'Welcome back') : (ta ? 'கணக்கை உருவாக்கு' : 'Create your account')}</h2>
    <form onSubmit={submit}><label>{ta ? 'மின்னஞ்சல்' : 'Email'}<input name="email" type="email" autoComplete="email" required maxLength={254}/></label><label>{ta ? 'கடவுச்சொல்' : 'Password'}<input name="password" type="password" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} minLength={10} maxLength={128} required/></label>
      {error && <p className="form-error" role="alert">{error}</p>}<button className="primary-button" disabled={busy}>{busy ? '…' : mode === 'login' ? (ta ? 'உள்நுழை' : 'Sign in') : (ta ? 'பதிவு செய்' : 'Create account')}</button></form>
    <p className="account-switch">{mode === 'login' ? (ta ? 'கணக்கு இல்லையா?' : "Don't have an account?") : (ta ? 'ஏற்கனவே கணக்கு உள்ளதா?' : 'Already have an account?')} <button onClick={() => { setMode(mode === 'login' ? 'register' : 'login'); setError(''); }}>{mode === 'login' ? (ta ? 'பதிவு' : 'Register') : (ta ? 'உள்நுழை' : 'Sign in')}</button></p>
    <small>{ta ? 'கடவுச்சொல் குறைந்தது 10 எழுத்துகள் இருக்க வேண்டும்.' : 'Passwords must be at least 10 characters.'}</small>
  </section></div>;
}
