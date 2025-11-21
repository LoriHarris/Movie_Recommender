# File: src/data/data_loader.py

import pandas as pd
import os

class DataLoader:
    """Class to load and manage data for the mood-based recommendation system."""
    
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.raw_dir = os.path.join(data_dir, 'raw')
        self.processed_dir = os.path.join(data_dir, 'processed')
        
    def load_movie_data(self, filename='mood_movies_with_romantic.csv'):
        """Load the mood-tagged movie dataset."""
        file_path = os.path.join(self.raw_dir, filename)
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Movie data file not found at {file_path}")
        
        return pd.read_csv(file_path)
    
    def load_user_data(self, filename='user_mood_preferences.csv'):
        """Load the user mood preferences dataset."""
        file_path = os.path.join(self.raw_dir, filename)
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"User data file not found at {file_path}")
        
        return pd.read_csv(file_path)
    
    def save_processed_data(self, data, filename):
        """Save processed data to the processed directory."""
        file_path = os.path.join(self.processed_dir, filename)
        data.to_csv(file_path, index=False)
        print(f"Data saved to {file_path}")