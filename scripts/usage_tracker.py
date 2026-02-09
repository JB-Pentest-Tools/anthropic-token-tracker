#!/usr/bin/env python3
"""
Anthropic Usage Tracker

Monitors token usage and costs across different models.
Integrates with OpenClaw session_status for real-time tracking.
"""

import json
import os
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

import requests


class AnthropicUsageTracker:
    
    # Anthropic pricing as of 2026-02-09 (per million tokens)
    MODEL_PRICING = {
        'claude-3-haiku-20240307': {'input': 0.25, 'output': 1.25},
        'claude-3-sonnet-20240229': {'input': 3.00, 'output': 15.00},
        'claude-3-opus-20240229': {'input': 15.00, 'output': 75.00},
        'claude-3-5-sonnet-20240620': {'input': 3.00, 'output': 15.00},
        'claude-3-5-sonnet-20241022': {'input': 3.00, 'output': 15.00},
        # Aliases
        'haiku': {'input': 0.25, 'output': 1.25},
        'sonnet': {'input': 3.00, 'output': 15.00},
        'opus': {'input': 15.00, 'output': 75.00},
    }
    
    def __init__(self, db_path: str = "usage.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database for usage tracking"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usage_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                session_id TEXT,
                model TEXT,
                input_tokens INTEGER,
                output_tokens INTEGER,
                cost REAL,
                context_used INTEGER,
                context_limit INTEGER,
                session_type TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_summary (
                date TEXT PRIMARY KEY,
                total_tokens INTEGER,
                total_cost REAL,
                session_count INTEGER,
                models_used TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def log_usage(self, 
                  model: str,
                  input_tokens: int,
                  output_tokens: int,
                  session_id: str = None,
                  context_used: int = 0,
                  context_limit: int = 200000,
                  session_type: str = "unknown"):
        """Log a usage event to the database"""
        
        cost = self.calculate_cost(model, input_tokens, output_tokens)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO usage_log 
            (session_id, model, input_tokens, output_tokens, cost, 
             context_used, context_limit, session_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (session_id, model, input_tokens, output_tokens, cost,
              context_used, context_limit, session_type))
        
        conn.commit()
        conn.close()
        
        # Update daily summary
        self.update_daily_summary()
    
    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate cost for given model and token usage"""
        
        # Normalize model name
        model_key = self.normalize_model_name(model)
        
        if model_key not in self.MODEL_PRICING:
            # Default to Sonnet pricing for unknown models
            pricing = self.MODEL_PRICING['sonnet']
        else:
            pricing = self.MODEL_PRICING[model_key]
        
        input_cost = (input_tokens / 1_000_000) * pricing['input']
        output_cost = (output_tokens / 1_000_000) * pricing['output']
        
        return round(input_cost + output_cost, 4)
    
    def normalize_model_name(self, model: str) -> str:
        """Normalize model name to match pricing keys"""
        model = model.lower()
        
        if 'haiku' in model:
            return 'haiku'
        elif 'opus' in model:
            return 'opus'
        elif 'sonnet' in model:
            if '3.5' in model or '35' in model:
                if '2024' in model and ('1022' in model or 'oct' in model):
                    return 'claude-3-5-sonnet-20241022'
                else:
                    return 'claude-3-5-sonnet-20240620'
            else:
                return 'claude-3-sonnet-20240229'
        
        return model
    
    def update_daily_summary(self):
        """Update daily summary statistics"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get today's stats
        cursor.execute('''
            SELECT 
                SUM(input_tokens + output_tokens) as total_tokens,
                SUM(cost) as total_cost,
                COUNT(DISTINCT session_id) as session_count,
                GROUP_CONCAT(DISTINCT model) as models_used
            FROM usage_log 
            WHERE DATE(timestamp) = ?
        ''', (today,))
        
        result = cursor.fetchone()
        
        if result and result[0]:
            cursor.execute('''
                INSERT OR REPLACE INTO daily_summary 
                (date, total_tokens, total_cost, session_count, models_used)
                VALUES (?, ?, ?, ?, ?)
            ''', (today, result[0], result[1], result[2], result[3]))
        
        conn.commit()
        conn.close()
    
    def get_daily_stats(self, days: int = 7) -> List[Dict]:
        """Get daily statistics for the last N days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM daily_summary 
            ORDER BY date DESC 
            LIMIT ?
        ''', (days,))
        
        results = cursor.fetchall()
        conn.close()
        
        columns = ['date', 'total_tokens', 'total_cost', 'session_count', 'models_used']
        return [dict(zip(columns, row)) for row in results]
    
    def get_current_usage(self) -> Dict:
        """Get current session usage statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get today's usage
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''
            SELECT 
                SUM(input_tokens + output_tokens) as tokens,
                SUM(cost) as cost,
                COUNT(*) as requests
            FROM usage_log 
            WHERE DATE(timestamp) = ?
        ''', (today,))
        
        result = cursor.fetchone()
        conn.close()
        
        return {
            'daily_tokens': result[0] or 0,
            'daily_cost': result[1] or 0.0,
            'daily_requests': result[2] or 0,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_model_breakdown(self, days: int = 7) -> Dict:
        """Get usage breakdown by model"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        since_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        cursor.execute('''
            SELECT 
                model,
                SUM(input_tokens + output_tokens) as total_tokens,
                SUM(cost) as total_cost,
                COUNT(*) as request_count,
                AVG(cost) as avg_cost_per_request
            FROM usage_log 
            WHERE DATE(timestamp) >= ?
            GROUP BY model
            ORDER BY total_cost DESC
        ''', (since_date,))
        
        results = cursor.fetchall()
        conn.close()
        
        breakdown = {}
        for row in results:
            breakdown[row[0]] = {
                'total_tokens': row[1],
                'total_cost': row[2],
                'request_count': row[3],
                'avg_cost_per_request': row[4]
            }
        
        return breakdown
    
    def get_optimization_suggestions(self) -> List[str]:
        """Generate optimization suggestions based on usage patterns"""
        suggestions = []
        
        # Get model breakdown
        breakdown = self.get_model_breakdown(days=7)
        current_usage = self.get_current_usage()
        
        # Check for expensive model overuse
        total_cost = sum(model['total_cost'] for model in breakdown.values())
        
        if 'opus' in breakdown or 'claude-3-opus' in breakdown:
            opus_key = 'opus' if 'opus' in breakdown else 'claude-3-opus-20240229'
            opus_cost = breakdown[opus_key]['total_cost']
            if opus_cost / total_cost > 0.4:
                suggestions.append("🔥 High Opus usage detected - consider using Sonnet for code/analysis tasks")
        
        # Check for Haiku underuse
        haiku_usage = any('haiku' in model for model in breakdown.keys())
        if not haiku_usage:
            suggestions.append("⚡ Try Haiku for simple tasks - 5x cheaper than Sonnet")
        
        # Daily cost alerts
        if current_usage['daily_cost'] > 20:
            suggestions.append("💰 Daily spending above $20 - monitor usage closely")
        elif current_usage['daily_cost'] > 10:
            suggestions.append("📊 Daily spending above $10 - consider model optimization")
        
        # Context efficiency
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT AVG(CAST(context_used AS FLOAT) / context_limit * 100) as avg_context_pct
            FROM usage_log 
            WHERE DATE(timestamp) = DATE('now')
            AND context_limit > 0
        ''')
        result = cursor.fetchone()
        conn.close()
        
        if result[0] and result[0] > 70:
            suggestions.append("📝 High context usage - consider more frequent compaction")
        
        if not suggestions:
            suggestions.append("✅ Usage patterns look optimized!")
        
        return suggestions


def integrate_with_openclaw():
    """Example integration with OpenClaw session_status"""
    try:
        # This would integrate with OpenClaw's session status
        # For now, we'll simulate it
        
        tracker = AnthropicUsageTracker()
        
        # Simulate session data (in real integration, get from OpenClaw API)
        session_data = {
            'model': 'anthropic/claude-sonnet-4-20250514',
            'tokens': {'input': 1234, 'output': 567},
            'context_usage': {'used': 61000, 'limit': 200000}
        }
        
        tracker.log_usage(
            model=session_data['model'],
            input_tokens=session_data['tokens']['input'],
            output_tokens=session_data['tokens']['output'],
            context_used=session_data['context_usage']['used'],
            context_limit=session_data['context_usage']['limit'],
            session_type='openclaw'
        )
        
        return tracker.get_current_usage()
        
    except Exception as e:
        print(f"Error integrating with OpenClaw: {e}")
        return None


if __name__ == "__main__":
    # Example usage
    tracker = AnthropicUsageTracker()
    
    # Log some sample usage
    tracker.log_usage('sonnet', 1500, 800, 'session_123')
    tracker.log_usage('haiku', 500, 200, 'session_124')
    
    # Get statistics
    current = tracker.get_current_usage()
    print(f"Today's usage: {current['daily_tokens']:,} tokens, ${current['daily_cost']:.2f}")
    
    # Get suggestions
    suggestions = tracker.get_optimization_suggestions()
    print("\\nOptimization suggestions:")
    for suggestion in suggestions:
        print(f"  {suggestion}")
    
    # Model breakdown
    breakdown = tracker.get_model_breakdown()
    print("\\nModel breakdown (last 7 days):")
    for model, stats in breakdown.items():
        print(f"  {model}: {stats['total_tokens']:,} tokens, ${stats['total_cost']:.2f}")