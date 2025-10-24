#!/usr/bin/env python3
"""
Simple runner for LangSmith evaluation.
"""

import sys
from tests.eval.langsmith_eval import main

if __name__ == "__main__":
    print("🔧 Traffic Agent Tool Usage Evaluation")
    print("Using LangSmith for evaluation tracking")
    print("-" * 50)
    
    summary = main()
    
    if summary and summary['pass_rate'] >= 0.8:
        print("\n🎉 Evaluation PASSED!")
        sys.exit(0)
    else:
        print("\n❌ Evaluation FAILED!")
        sys.exit(1)
