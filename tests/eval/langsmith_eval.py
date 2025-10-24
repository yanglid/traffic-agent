"""
Simple LangSmith-native evaluation for tool usage checking.
Creates dataset, defines evaluator, runs evaluation, and generates report.
"""

import os
from datetime import datetime
from typing import Dict, Any

import dotenv
from langsmith import Client
from traffic_agent.main import TrafficAgent
from tests.eval.datasets.eval_dataset import EvalDataset

# Load environment variables
dotenv.load_dotenv()

# Initialize global agent for evaluator
agent = TrafficAgent(
    os.getenv("ORIGIN_ADDRESS"),
    os.getenv("DESTINATION_ADDRESS")
)


def target(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Target function that runs the traffic agent."""
    query = inputs["query"]
    result = agent.run(query, return_raw_response=True)
    
    # Extract tool calls from intermediate_messages
    called_tools = []
    agent_contents = result.choices[0].intermediate_messages
    for content in agent_contents:
        if isinstance(content, dict) and content.get("role") == "tool":
            tool_name = content.get("name")
            if tool_name:
                called_tools.append(tool_name)
    
    return {
        "answer": result.choices[0].message.content.strip(),
        "tool_uses": called_tools
    }


def tool_usage_evaluator(inputs: Dict[str, Any], outputs: Dict[str, Any], reference_outputs: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluator function that checks if expected tools were called."""
    expected_tools = set(reference_outputs["tool_uses"])
    called_tools = set(outputs.get("tool_uses", []))
    
    # Calculate metrics
    correct_tools = expected_tools.intersection(called_tools)
    missing_tools = expected_tools - called_tools
    unexpected_tools = called_tools - expected_tools
    
    # Calculate scores
    precision = len(correct_tools) / len(called_tools) if called_tools else 0
    recall = len(correct_tools) / len(expected_tools) if expected_tools else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    # Pass/fail based on recall (did we call all expected tools?)
    passed = len(missing_tools) == 0
    
    return {
        "key": "tool_usage_check",
        "score": f1_score,
        "passed": passed,
        "details": {
            "expected_tools": list(expected_tools),
            "called_tools": list(called_tools),
            "correct_tools": list(correct_tools),
            "missing_tools": list(missing_tools),
            "unexpected_tools": list(unexpected_tools),
            "precision": precision,
            "recall": recall,
            "f1_score": f1_score
        }
    }


def create_dataset(dataset_name: str) -> str:
    """Create LangSmith dataset from MVP examples."""
    print(f"Creating LangSmith dataset: {dataset_name}")
    
    client = Client()
    
    # Load examples
    eval_dataset = EvalDataset()
    examples = eval_dataset.load_json("check_tool_use", "mvp_examples")
    
    # Convert to LangSmith format
    langsmith_examples = []
    for example in examples:
        langsmith_examples.append({
            "inputs": {"query": example["inputs"]["query"]},
            "outputs": {"tool_uses": example["tool_uses"]},
            "metadata": {"id": example["id"]}
        })
    
    # Create dataset
    dataset = client.create_dataset(dataset_name=dataset_name)
    
    # Add examples to dataset
    client.create_examples(
        inputs=[ex["inputs"] for ex in langsmith_examples],
        outputs=[ex["outputs"] for ex in langsmith_examples],
        metadata=[ex["metadata"] for ex in langsmith_examples],
        dataset_id=dataset.id
    )
    
    print(f"✅ Created dataset with {len(langsmith_examples)} examples")
    return dataset.id


def generate_summary(results_list) -> Dict[str, Any]:
    """Generate evaluation summary from results - simplified to show only accuracy."""
    results = results_list
    total_examples = len(results)
    passed_count = 0
    
    total_score = 0
    for result in results:
        
        evaluation_data = result['evaluation_results']['results'][0]
        
        # get score to calculate average score
        score = evaluation_data.score
        passed = score > 0.5
        if passed:
            passed_count += 1
        total_score += score
                    
    
    return {
        "total_examples": total_examples,
        "average_score": total_score / total_examples,
        "passed": passed_count,
        "pass_rate": passed_count / total_examples
    }


def main():
    """Main function to run the evaluation."""
    client = Client()
    
    # Create dataset name with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dataset_name = f"traffic_agent_tool_usage"
    
    # if dataset exist, skip create new dataset otherwise create it
    datasets = list(client.list_datasets(dataset_name=dataset_name))
    if len(datasets) > 0:
        print(f"Dataset {dataset_name} already exists. Skipping creation.")
        dataset_id = datasets[0].id
    else:
        dataset_id = create_dataset(dataset_name)
    
    print(f"🚀 Starting LangSmith evaluation on dataset: {dataset_name}")
    
    # Run evaluation using client.evaluate
    experiment_results = client.evaluate(
        target,
        data=dataset_name,
        evaluators=[tool_usage_evaluator],
        experiment_prefix="tool-usage-eval",
        max_concurrency=2,
    )
    
    # Generate summary report (convert generator to list first)
    results_list = list(experiment_results)
    summary = generate_summary(results_list)
    
    print("\n" + "="*50)
    print("EVALUATION RESULTS")
    print("="*50)
    print(f"Accuracy: {summary['pass_rate']:.1%} ({summary['passed']}/{summary['total_examples']})")
    print("="*50)
    
    return summary
        

if __name__ == "__main__":
    main()