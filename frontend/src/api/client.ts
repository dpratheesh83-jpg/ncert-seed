import type { Answer, Exam, Language, Subject } from '../types';
const base = '/api/v1';
export async function fetchTopics(exam: Exam, subject: Subject, language: Language): Promise<string[]> {
  const q = new URLSearchParams({ exam, subject, language });
  const response = await fetch(`${base}/topics?${q}`);
  if (!response.ok) throw new Error('Could not load topics. Is the API running?');
  return (await response.json()).topics;
}
export async function ask(exam: Exam, subject: Subject, language: Language, question: string): Promise<Answer> {
  const response = await fetch(`${base}/answers`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ exam, subject, language, question }) });
  if (!response.ok) throw new Error((await response.json()).detail || 'The question could not be answered.');
  return response.json();
}
