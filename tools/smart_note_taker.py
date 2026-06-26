#!/usr/bin/env python3
"""
Smart Note Taker - AI-powered note organization and summarization
"""

import argparse
import json
from pathlib import Path
from typing import List, Dict
from datetime import datetime
import hashlib


class SmartNoteTaker:
    def __init__(self):
        self.notes: List[Dict] = []
    
    def load_notes(self, file_path: str) -> None:
        """Load notes from a text file."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Split by double newlines to separate notes
        raw_notes = content.split('\n\n')
        
        for i, note in enumerate(raw_notes):
            if note.strip():
                self.notes.append({
                    'id': hashlib.md5(note.encode()).hexdigest()[:8],
                    'content': note.strip(),
                    'created_at': datetime.now().isoformat(),
                    'category': self._categorize(note)
                })
    
    def _categorize(self, content: str) -> str:
        """Simple keyword-based categorization."""
        content_lower = content.lower()
        
        categories = {
            'todo': ['todo', 'task', 'need to', 'must', 'should'],
            'idea': ['idea', 'think', 'maybe', 'could', 'what if'],
            'meeting': ['meeting', 'discussed', 'agreed', 'action items'],
            'learning': ['learned', 'discovered', 'found out', 'key point']
        }
        
        for category, keywords in categories.items():
            if any(keyword in content_lower for keyword in keywords):
                return category
        
        return 'general'
    
    def summarize(self) -> str:
        """Generate a summary of all notes."""
        if not self.notes:
            return "No notes to summarize."
        
        summary = {
            'total_notes': len(self.notes),
            'categories': {},
            'created_at': datetime.now().isoformat()
        }
        
        for note in self.notes:
            cat = note['category']
            if cat not in summary['categories']:
                summary['categories'][cat] = 0
            summary['categories'][cat] += 1
        
        return json.dumps(summary, indent=2)
    
    def export_markdown(self, output_path: str) -> None:
        """Export notes as formatted Markdown."""
        content = f"# Notes Summary\n\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # Group by category
        categorized = {}
        for note in self.notes:
            cat = note['category']
            if cat not in categorized:
                categorized[cat] = []
            categorized[cat].append(note)
        
        for category, notes in categorized.items():
            content += f"## {category.title()}\n\n"
            for note in notes:
                content += f"- {note['content'][:200]}...\n\n"
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Exported {len(self.notes)} notes to {output_path}")


def main():
    parser = argparse.ArgumentParser(description='Smart Note Taker')
    parser.add_argument('--input', '-i', required=True, help='Input text file')
    parser.add_argument('--output', '-o', default='summary.md', help='Output markdown file')
    parser.add_argument('--format', choices=['json', 'markdown'], default='markdown')
    
    args = parser.parse_args()
    
    note_taker = SmartNoteTaker()
    
    try:
        note_taker.load_notes(args.input)
        print(f"📝 Loaded {len(note_taker.notes)} notes")
        
        if args.format == 'json':
            print(note_taker.summarize())
        else:
            note_taker.export_markdown(args.output)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
