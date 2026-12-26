export type Exam = 'NEET' | 'JEE';
export type Subject = 'Physics' | 'Chemistry' | 'Biology' | 'Mathematics';
export type Language = 'en' | 'ta';
export type Source = { chunk_id: string; topic: string; content: string; score: number };
export type Answer = { answer: string; grounded: boolean; topic: string | null; sources: Source[] };
