import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { ExamSubjectPicker } from '../ExamSubjectPicker';
import { TopicBrowser } from '../TopicBrowser';
import { Chat } from '../Chat';

describe('exam and subject picker', () => {
  it('selecting JEE updates the exam and defaults to its first subject', () => {
    const onExam = vi.fn();
    const onSubject = vi.fn();
    render(<ExamSubjectPicker exam="NEET" subject="Biology" onExam={onExam} onSubject={onSubject} language="en" />);
    fireEvent.click(screen.getByRole('button', { name: 'JEE' }));
    expect(onExam).toHaveBeenCalledWith('JEE');
    expect(onSubject).toHaveBeenCalledWith('Physics');
  });

  it('shows translated subject labels in Tamil while keeping canonical values', () => {
    render(<ExamSubjectPicker exam="NEET" subject="Physics" onExam={vi.fn()} onSubject={vi.fn()} language="ta" />);
    expect((screen.getByRole('option', { name: 'இயற்பியல்' }) as HTMLOptionElement).value).toBe('Physics');
  });
});

describe('topic browser', () => {
  it('forwards a selected topic to the parent', () => {
    const onPick = vi.fn();
    render(<TopicBrowser topics={['இயக்கம்']} onPick={onPick} language="ta" />);
    fireEvent.click(screen.getByRole('button', { name: /இயக்கம்/ }));
    expect(onPick).toHaveBeenCalledWith('இயக்கம்');
  });
});

describe('chat source display', () => {
  it('shows grounded status and supporting chunk content', () => {
    render(<Chat language="en" loading={false} onSubmit={vi.fn()} history={[{
      question: 'What is displacement?',
      result: {
        answer: 'Displacement is a vector.', grounded: true, topic: 'Motion',
        sources: [{ chunk_id: 'p1', topic: 'Motion', content: 'Displacement is a vector.', score: 0.8 }],
      },
    }]} />);
    expect(screen.getByText('STUDY NOTE · Motion')).toBeTruthy();
    fireEvent.click(screen.getByText('View source · p1'));
    expect(screen.getAllByText('Displacement is a vector.')).toHaveLength(2);
  });
});
