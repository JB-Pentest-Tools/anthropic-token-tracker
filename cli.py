#!/usr/bin/env python3
"""
CLI interface for the Anthropic Token Tracker
"""

import argparse
import json
import sys
from datetime import datetime

from scripts.usage_tracker import AnthropicUsageTracker


def cmd_status(tracker, args):
    """Show current usage status"""
    current = tracker.get_current_usage()
    
    print("🧠 Anthropic Usage Status")
    print("=" * 30)
    print(f"Today's Tokens: {current['daily_tokens']:,}")
    print(f"Today's Cost:   ${current['daily_cost']:.2f}")
    print(f"Requests:       {current['daily_requests']}")
    print(f"Last Update:    {current['timestamp']}")


def cmd_models(tracker, args):
    """Show model usage breakdown"""
    breakdown = tracker.get_model_breakdown(days=args.days)
    
    print(f"📊 Model Usage (Last {args.days} days)")
    print("=" * 50)
    
    if not breakdown:
        print("No usage data found.")
        return
    
    total_cost = sum(model['total_cost'] for model in breakdown.values())
    
    for model, stats in breakdown.items():
        pct = (stats['total_cost'] / total_cost * 100) if total_cost > 0 else 0
        print(f"{model:25} {stats['total_tokens']:>8,} tokens  ${stats['total_cost']:>6.2f} ({pct:4.1f}%)")


def cmd_suggestions(tracker, args):
    """Show optimization suggestions"""
    suggestions = tracker.get_optimization_suggestions()
    
    print("💡 Optimization Suggestions")
    print("=" * 30)
    
    for suggestion in suggestions:
        print(f"  {suggestion}")


def cmd_log(tracker, args):
    """Log a usage event"""
    tracker.log_usage(
        model=args.model,
        input_tokens=args.input_tokens,
        output_tokens=args.output_tokens,
        session_id=args.session_id,
        session_type='cli'
    )
    
    cost = tracker.calculate_cost(args.model, args.input_tokens, args.output_tokens)
    print(f"✅ Logged: {args.input_tokens + args.output_tokens} tokens, ${cost:.3f}")


def cmd_daily(tracker, args):
    """Show daily statistics"""
    stats = tracker.get_daily_stats(days=args.days)
    
    print(f"📅 Daily Usage (Last {args.days} days)")
    print("=" * 50)
    print(f"{'Date':12} {'Tokens':>10} {'Cost':>8} {'Sessions':>10}")
    print("-" * 50)
    
    for day in stats:
        print(f"{day['date']:12} {day['total_tokens']:>10,} ${day['total_cost']:>7.2f} {day['session_count']:>10}")


def cmd_dashboard(tracker, args):
    """Start the web dashboard"""
    from dashboard_server import start_dashboard_server
    start_dashboard_server(port=args.port)


def cmd_export(tracker, args):
    """Export usage data"""
    stats = tracker.get_daily_stats(days=args.days)
    breakdown = tracker.get_model_breakdown(days=args.days)
    
    data = {
        'export_date': datetime.now().isoformat(),
        'period_days': args.days,
        'daily_stats': stats,
        'model_breakdown': breakdown
    }
    
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"✅ Exported to {args.output}")
    else:
        print(json.dumps(data, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="Anthropic Token Tracker CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show current usage status')
    
    # Models command
    models_parser = subparsers.add_parser('models', help='Show model usage breakdown')
    models_parser.add_argument('--days', type=int, default=7, help='Number of days to analyze')
    
    # Suggestions command
    suggest_parser = subparsers.add_parser('suggestions', help='Show optimization suggestions')
    
    # Log command
    log_parser = subparsers.add_parser('log', help='Log a usage event')
    log_parser.add_argument('model', help='Model name')
    log_parser.add_argument('input_tokens', type=int, help='Input token count')
    log_parser.add_argument('output_tokens', type=int, help='Output token count')
    log_parser.add_argument('--session-id', help='Session ID')
    
    # Daily command
    daily_parser = subparsers.add_parser('daily', help='Show daily statistics')
    daily_parser.add_argument('--days', type=int, default=7, help='Number of days to show')
    
    # Dashboard command
    dash_parser = subparsers.add_parser('dashboard', help='Start web dashboard')
    dash_parser.add_argument('--port', type=int, default=8080, help='Dashboard port')
    
    # Export command
    export_parser = subparsers.add_parser('export', help='Export usage data')
    export_parser.add_argument('--days', type=int, default=30, help='Number of days to export')
    export_parser.add_argument('--output', help='Output file (default: stdout)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Initialize tracker
    tracker = AnthropicUsageTracker()
    
    # Route to appropriate command
    commands = {
        'status': cmd_status,
        'models': cmd_models,
        'suggestions': cmd_suggestions,
        'log': cmd_log,
        'daily': cmd_daily,
        'dashboard': cmd_dashboard,
        'export': cmd_export
    }
    
    if args.command in commands:
        commands[args.command](tracker, args)
    else:
        print(f"Unknown command: {args.command}")
        sys.exit(1)


if __name__ == "__main__":
    main()