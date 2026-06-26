#!/usr/bin/env python3
"""
Data Analyzer - Quick data analysis and visualization
"""

import argparse
import csv
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from collections import Counter
from datetime import datetime
import statistics


class DataAnalyzer:
    def __init__(self):
        self.data: List[Dict[str, Any]] = []
        self.columns: List[str] = []
    
    def load_csv(self, file_path: str) -> None:
        """Load data from CSV file."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            self.columns = reader.fieldnames or []
            self.data = list(reader)
        
        print(f"📊 Loaded {len(self.data)} rows with {len(self.columns)} columns")
    
    def load_json(self, file_path: str) -> None:
        """Load data from JSON file."""
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        if isinstance(raw_data, list):
            self.data = raw_data
        elif isinstance(raw_data, dict):
            self.data = [raw_data]
        
        if self.data:
            self.columns = list(self.data[0].keys())
        
        print(f"📊 Loaded {len(self.data)} records")
    
    def get_statistics(self, column: str) -> Dict[str, Any]:
        """Get statistics for a numeric column."""
        values = []
        for row in self.data:
            try:
                values.append(float(row[column]))
            except (ValueError, KeyError):
                continue
        
        if not values:
            return {'error': 'No numeric values found'}
        
        return {
            'count': len(values),
            'mean': statistics.mean(values),
            'median': statistics.median(values),
            'std_dev': statistics.stdev(values) if len(values) > 1 else 0,
            'min': min(values),
            'max': max(values)
        }
    
    def get_distribution(self, column: str) -> Dict[str, int]:
        """Get value distribution for a column."""
        values = [row[column] for row in self.data if column in row]
        return dict(Counter(values))
    
    def filter_data(self, column: str, operator: str, value: str) -> List[Dict]:
        """Filter data based on condition."""
        filtered = []
        
        for row in self.data:
            if column not in row:
                continue
            
            row_value = row[column]
            
            try:
                if operator == '==' and row_value == value:
                    filtered.append(row)
                elif operator == '!=' and row_value != value:
                    filtered.append(row)
                elif operator == '>' and float(row_value) > float(value):
                    filtered.append(row)
                elif operator == '<' and float(row_value) < float(value):
                    filtered.append(row)
                elif operator == '>=' and float(row_value) >= float(value):
                    filtered.append(row)
                elif operator == '<=' and float(row_value) <= float(value):
                    filtered.append(row)
                elif operator == 'contains' and value.lower() in row_value.lower():
                    filtered.append(row)
            except ValueError:
                continue
        
        return filtered
    
    def generate_report(self) -> str:
        """Generate analysis report."""
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_records': len(self.data),
            'columns': self.columns,
            'column_types': {}
        }
        
        for col in self.columns:
            values = [row[col] for row in self.data if col in row]
            numeric_count = sum(1 for v in values if self._is_numeric(v))
            
            report['column_types'][col] = {
                'total_values': len(values),
                'numeric_values': numeric_count,
                'unique_values': len(set(values))
            }
        
        return json.dumps(report, indent=2)
    
    def _is_numeric(self, value: str) -> bool:
        """Check if a string value is numeric."""
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    def export_summary(self, output_path: str) -> None:
        """Export summary to JSON file."""
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_records': len(self.data),
            'columns': self.columns
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        
        print(f"✅ Summary exported to {output_path}")


def main():
    parser = argparse.ArgumentParser(description='Data Analyzer')
    parser.add_argument('--file', '-f', required=True, help='Input file (CSV or JSON)')
    parser.add_argument('--action', '-a', choices=['stats', 'dist', 'filter', 'report'], 
                       default='report', help='Analysis action')
    parser.add_argument('--column', '-c', help='Column to analyze')
    parser.add_argument('--operator', '-o', help='Filter operator (==, !=, >, <, >=, <=, contains)')
    parser.add_argument('--value', '-v', help='Filter value')
    parser.add_argument('--output', default='summary.json', help='Output file')
    
    args = parser.parse_args()
    
    analyzer = DataAnalyzer()
    
    try:
        # Load data
        file_path = Path(args.file)
        if file_path.suffix.lower() == '.csv':
            analyzer.load_csv(args.file)
        elif file_path.suffix.lower() == '.json':
            analyzer.load_json(args.file)
        else:
            print(f"❌ Unsupported file format: {file_path.suffix}")
            return 1
        
        # Perform action
        if args.action == 'stats' and args.column:
            stats = analyzer.get_statistics(args.column)
            print(json.dumps(stats, indent=2))
        
        elif args.action == 'dist' and args.column:
            dist = analyzer.get_distribution(args.column)
            print(json.dumps(dist, indent=2))
        
        elif args.action == 'filter' and args.column and args.operator and args.value:
            filtered = analyzer.filter_data(args.column, args.operator, args.value)
            print(f"📊 Filtered: {len(filtered)} results")
            print(json.dumps(filtered[:10], indent=2))
        
        else:
            analyzer.export_summary(args.output)
            print(analyzer.generate_report())
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0


if __name__ == '__main__':
    exit(main())
