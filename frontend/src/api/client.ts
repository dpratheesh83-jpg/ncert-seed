import type { Answer, Exam, Language, Subject } from '../types';

const base = '/api/v1';
const TOKEN_KEY = 'vinaval_access_token';
export const getToken = () => sessionStorage.getItem(TOKEN_KEY);
export const setToken = (token: string | null) => token ? sessionStorage.setItem(TOKEN_KEY, token) : sessionStorage.removeItem(TOKEN_KEY);

async function request(path: string, init: RequestInit = {}) {
  const headers = new Headers(init.headers);
  headers.set('Content-Type', 'application/json');
  const token = getToken();
  if (token) headers.set('Authorization', `Bearer ${token}`);
  const response = await fetch(`${base}${path}`, { ...init, headers });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || 'Request failed');
  return data;
}

export async function fetchTopics(exam: Exam, subject: Subject, language: Language): Promise<string[]> {
  const q = new URLSearchParams({ exam, subject, language });
  return (await request(`/topics?${q}`)).topics;
}
export async function ask(exam: Exam, subject: Subject, language: Language, question: string): Promise<Answer> {
  return request('/answers', { method: 'POST', body: JSON.stringify({ exam, subject, language, question }) });
}
export async function authenticate(mode: 'login' | 'register', email: string, password: string) {
  return request(`/auth/${mode}`, { method: 'POST', body: JSON.stringify({ email, password }) });
}
export async function fetchMe() { return request('/auth/me'); }
export async function fetchProgress() { return request('/progress'); }
export async function uploadChunks(chunks: unknown[]) {
  return request('/admin/chunks', { method: 'POST', body: JSON.stringify({ chunks }) });
}
