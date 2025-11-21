# File: src/models/evaluation.py

import pandas as pd
import numpy as np
from sklearn.metrics import precision_score, recall_score, f1_score

class RecommenderEvaluator:
    """Evaluation utilities for the mood-based recommendation system."""
    
    @staticmethod
    def evaluate_mood_accuracy(predictions, actual_moods):
        """
        Evaluate how well the recommender matches desired moods.
        
        Parameters:
        -----------
        predictions : list
            List of predicted mood categories
        actual_moods : list
            List of actual mood categories
            
        Returns:
        --------
        dict with evaluation metrics
        """
        # Simple accuracy
        accuracy = sum(p == a for p, a in zip(predictions, actual_moods)) / len(predictions)
        
        # Convert to multi-label format for precision/recall
        unique_moods = list(set(predictions + actual_moods))
        y_true = pd.get_dummies(actual_moods)[unique_moods].values
        y_pred = pd.get_dummies(predictions)[unique_moods].values
        
        # Calculate metrics
        metrics = {
            'accuracy': accuracy,
            'precision_macro': precision_score(y_true, y_pred, average='macro'),
            'recall_macro': recall_score(y_true, y_pred, average='macro'),
            'f1_macro': f1_score(y_true, y_pred, average='macro')
        }
        
        return metrics
    
    @staticmethod
    def evaluate_mood_transition(current_moods, target_moods, recommended_moods):
        """
        Evaluate how well the recommender handles mood transitions.
        
        Parameters:
        -----------
        current_moods : list
            List of starting mood states
        target_moods : list
            List of desired mood states
        recommended_moods : list
            List of moods of the recommended items
            
        Returns:
        --------
        dict with transition success metrics
        """
        # Calculate success rate for each transition type
        maintain_mask = [c == t for c, t in zip(current_moods, target_moods)]
        change_mask = [not m for m in maintain_mask]
        
        # Success for "maintain" transitions
        maintain_success = [r == t for r, t, m in 
                           zip(recommended_moods, target_moods, maintain_mask) 
                           if m]
        maintain_rate = sum(maintain_success) / len(maintain_success) if maintain_success else 0
        
        # Success for "change" transitions
        change_success = [r == t for r, t, m in 
                         zip(recommended_moods, target_moods, change_mask) 
                         if m]
        change_rate = sum(change_success) / len(change_success) if change_success else 0
        
        # Overall success
        overall_success = [r == t for r, t in zip(recommended_moods, target_moods)]
        overall_rate = sum(overall_success) / len(overall_success)
        
        return {
            'maintain_success_rate': maintain_rate,
            'change_success_rate': change_rate,
            'overall_success_rate': overall_rate
        }