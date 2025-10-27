"""
Traffic Agent LangSmith Evaluation with LLM-as-a-Judge
Comprehensive evaluation using LangSmith's LLM-based evaluators
"""

from datetime import datetime
from typing import Dict, Any

from langsmith import evaluate, traceable, Client

from traffic_agent.main import run_with_prompt
from .test_prompts import TEST_PROMPTS
from .evaluators import ALL_EVALUATORS, EVALUATOR_NAMES


@traceable
def traffic_agent_app(inputs: dict) -> dict:
    """Traceable wrapper for the traffic agent."""
    prompt = inputs["prompt"]
    try:
        response = run_with_prompt(prompt)
        return {"response": response}
    except Exception as e:
        return {"response": f"Error: {str(e)}"}

def _create_dataset(client: Client, timestamp: str) -> tuple[str, int]:
    """Create LangSmith dataset with test prompts."""
    dataset_name = f"traffic_agent_comprehensive_{timestamp}"
    dataset = client.create_dataset(dataset_name=dataset_name)
    
    examples = [
        {
            "inputs": {"prompt": test_prompt["prompt"]},
            "metadata": {
                "test_id": test_prompt["id"], 
                "category": test_prompt["category"],
                "description": test_prompt["description"]
            }
        }
        for test_prompt in TEST_PROMPTS
    ]
    
    client.create_examples(
        inputs=[ex["inputs"] for ex in examples],
        metadata=[ex["metadata"] for ex in examples],
        dataset_id=dataset.id
    )
    
    return dataset_name, len(examples)


def _process_results(results_list: list) -> None:
    """Process and display evaluation results."""
    print("\n" + "="*70)
    print("COMPREHENSIVE LLM-AS-A-JUDGE EVALUATION RESULTS")
    print("="*70)
    
    total_examples = len(results_list)
    overall_scores = []
    
    for evaluator_name in EVALUATOR_NAMES:
        scores = []
        for result in results_list:
            # Handle different result structures
            if hasattr(result, 'evaluation_results'):
                eval_results = result.evaluation_results.results
            elif 'evaluation_results' in result:
                eval_results = result['evaluation_results']['results']
            else:
                continue
                
            # Find the score for this evaluator
            for eval_result in eval_results:
                eval_key = eval_result.key if hasattr(eval_result, 'key') else eval_result.get('key')
                if eval_key == evaluator_name:
                    score = eval_result.score if hasattr(eval_result, 'score') else eval_result.get('score')
                    if score is not None:
                        scores.append(score)
                    break
        
        if scores:
            avg_score = sum(scores) / len(scores)
            pass_rate = sum(1 for score in scores if score >= 0.5) / len(scores)
            overall_scores.extend(scores)
            
            print(f"{evaluator_name.replace('_evaluator', '').replace('_', ' ').title()}:")
            print(f"  Average Score: {avg_score:.3f}")
            print(f"  Pass Rate (≥0.5): {pass_rate:.1%}")
            print()
    
    # Overall statistics
    if overall_scores:
        overall_avg = sum(overall_scores) / len(overall_scores)
        print(f"Overall Average Score: {overall_avg:.3f}")
    
    print(f"Total Examples Evaluated: {total_examples}")
    print("="*70)
    print(f"✅ View detailed results at: https://smith.langchain.com/")


def run_comprehensive_evaluation():
    """Run LangSmith evaluation with LLM-as-a-Judge evaluators"""
    client = Client()
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Create dataset
    dataset_name, num_examples = _create_dataset(client, timestamp)
    
    print(f"🧪 Running comprehensive LLM-as-a-Judge evaluation")
    print(f"📊 Dataset: {dataset_name} ({num_examples} examples)")
    
    try:
        # Run evaluation
        results = evaluate(
            traffic_agent_app,
            data=dataset_name,
            evaluators=ALL_EVALUATORS,
            experiment_prefix=f"comprehensive_llmaaj_{timestamp}",
            max_concurrency=2
        )
        
        # Process and display results
        results_list = list(results)
        _process_results(results_list)
        
        return results_list
        
    except Exception as e:
        print(f"❌ Evaluation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Main function"""
    return run_comprehensive_evaluation()

if __name__ == "__main__":
    main()