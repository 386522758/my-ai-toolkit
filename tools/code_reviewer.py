#!/usr/bin/env python3
"""
Code Reviewer - AI-assisted code review and suggestions
"""

import argparse
import ast
import json
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import hashlib


class CodeReviewer:
    def __init__(self):
        self.issues: List[Dict[str, Any]] = []
        self.suggestions: List[Dict[str, Any]] = []
    
    def analyze_python(self, file_path: str) -> Dict[str, Any]:
        """Analyze Python code for common issues."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse AST
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            return {'error': f'Syntax error: {e}'}
        
        analysis = {
            'file': str(file_path),
            'language': 'python',
            'lines': len(content.split('\n')),
            'issues': [],
            'suggestions': []
        }
        
        # Check for common issues
        self._check_line_length(content, analysis)
        self._check_imports(content, analysis)
        self._check_naming(tree, analysis)
        self._check_complexity(tree, analysis)
        
        self.issues.extend(analysis['issues'])
        self.suggestions.extend(analysis['suggestions'])
        
        return analysis
    
    def _check_line_length(self, content: str, analysis: Dict) -> None:
        """Check for long lines."""
        for i, line in enumerate(content.split('\n'), 1):
            if len(line) > 120:
                analysis['issues'].append({
                    'line': i,
                    'severity': 'warning',
                    'message': f'Line exceeds 120 characters ({len(line)} chars)'
                })
    
    def _check_imports(self, content: str, analysis: Dict) -> None:
        """Check import organization."""
        lines = content.split('\n')
        import_lines = [(i, line) for i, line in enumerate(lines) 
                       if line.strip().startswith(('import ', 'from '))]
        
        # Check for wildcard imports
        for i, line in import_lines:
            if '*' in line:
                analysis['issues'].append({
                    'line': i + 1,
                    'severity': 'warning',
                    'message': 'Wildcard import detected'
                })
    
    def _check_naming(self, tree: ast.AST, analysis: Dict) -> None:
        """Check naming conventions."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Check function naming
                if not re.match(r'^[a-z_][a-z0-9_]*$', node.name):
                    analysis['suggestions'].append({
                        'line': node.lineno,
                        'type': 'naming',
                        'message': f'Function "{node.name}" should use snake_case'
                    })
            
            elif isinstance(node, ast.ClassDef):
                # Check class naming
                if not re.match(r'^[A-Z][a-zA-Z0-9]*$', node.name):
                    analysis['suggestions'].append({
                        'line': node.lineno,
                        'type': 'naming',
                        'message': f'Class "{node.name}" should use PascalCase'
                    })
    
    def _check_complexity(self, tree: ast.AST, analysis: Dict) -> None:
        """Check code complexity."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Count nested structures
                complexity = 0
                for child in ast.walk(node):
                    if isinstance(child, (ast.If, ast.For, ast.While, ast.With)):
                        complexity += 1
                
                if complexity > 5:
                    analysis['suggestions'].append({
                        'line': node.lineno,
                        'type': 'complexity',
                        'message': f'Function "{node.name}" has high complexity ({complexity})'
                    })
    
    def generate_report(self) -> str:
        """Generate review report."""
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_issues': len(self.issues),
            'total_suggestions': len(self.suggestions),
            'issues': self.issues[:20],  # Top 20 issues
            'suggestions': self.suggestions[:20]
        }
        
        return json.dumps(report, indent=2)
    
    def export_report(self, output_path: str) -> None:
        """Export report to file."""
        report = self.generate_report()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ Review report exported to {output_path}")


def main():
    parser = argparse.ArgumentParser(description='Code Reviewer')
    parser.add_argument('--path', '-p', required=True, help='File or directory to review')
    parser.add_argument('--language', '-l', choices=['python', 'javascript', 'auto'], 
                       default='auto', help='Programming language')
    parser.add_argument('--output', '-o', default='review_report.json', help='Output file')
    parser.add_argument('--severity', choices=['all', 'errors', 'warnings'], 
                       default='all', help='Filter by severity')
    
    args = parser.parse_args()
    
    reviewer = CodeReviewer()
    
    try:
        target_path = Path(args.path)
        
        if target_path.is_file():
            if args.language == 'python' or (args.language == 'auto' and target_path.suffix == '.py'):
                analysis = reviewer.analyze_python(args.path)
                print(f"📝 Reviewed: {target_path.name}")
            else:
                print(f"❌ Unsupported file type: {target_path.suffix}")
                return 1
        
        elif target_path.is_dir():
            # Review all Python files
            python_files = list(target_path.glob('**/*.py'))
            print(f"📁 Found {len(python_files)} Python files")
            
            for py_file in python_files:
                reviewer.analyze_python(str(py_file))
        
        else:
            print(f"❌ Path not found: {args.path}")
            return 1
        
        print(f"\n📊 Review Summary:")
        print(f"   Issues: {len(reviewer.issues)}")
        print(f"   Suggestions: {len(reviewer.suggestions)}")
        
        reviewer.export_report(args.output)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
