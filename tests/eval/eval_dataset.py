"""
Generic evaluation dataset loader.
Loads JSON files with unified schema: id, inputs, outputs, tool_uses.
"""

import json
from typing import List, Dict, Any
from pathlib import Path


class EvalDataset:
    """Generic dataset loader for evaluation examples."""
    
    def __init__(self):
        """Initialize the dataset with the base path."""
        self.base_path = Path(__file__).parent / "datasets"
    
    def load_json(self, dataset_name: str, filename: str) -> List[Dict[str, Any]]:
        """
        Load a dataset from JSON file.
        
        Args:
            dataset_name: Name of the dataset subfolder
            filename: Name of the JSON file (without extension)
            
        Returns:
            List of evaluation examples with schema: {id, inputs, outputs, tool_uses}
        """
        file_path = self.base_path / dataset_name / f"{filename}.json"
        
        if not file_path.exists():
            raise FileNotFoundError(f"Dataset file not found: {file_path}")
        
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        # Validate schema
        for item in data:
            required_fields = {'id', 'inputs', 'outputs', 'tool_uses'}
            if not required_fields.issubset(item.keys()):
                missing = required_fields - item.keys()
                raise ValueError(f"Item {item.get('id', 'unknown')} missing required fields: {missing}")
            
            # Validate inputs has query field
            if 'query' not in item['inputs']:
                raise ValueError(f"Item {item['id']} missing 'query' field in inputs")
        
        return data