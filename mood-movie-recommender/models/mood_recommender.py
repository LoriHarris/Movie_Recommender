# File: src/models/mood_recommender.py

import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder

class MoodBasedRecommender:
    """A content-based recommendation system focusing on mood transitions."""
    
    def __init__(self):
        self.movies_df = None
        self.mood_matrix = None
        self.encoder = None
        self.mood_similarity = None
        
    def fit(self, movies_df):
        """
        Fit the recommender with movie data.
        
        Parameters:
        -----------
        movies_df : pandas DataFrame
            Movie data with at least movieId, title, and dominant_mood columns
        """
        self.movies_df = movies_df.copy()
        
        # Create one-hot encoding of moods
        moods = movies_df['dominant_mood'].values.reshape(-1, 1)
        self.encoder = OneHotEncoder(sparse=False, handle_unknown='ignore')
        mood_encoded = self.encoder.fit_transform(moods)
        
        # Create mood feature matrix
        self.mood_matrix = pd.DataFrame(
            mood_encoded, 
            index=movies_df['movieId'],
            columns=self.encoder.categories_[0]
        )
        
        # Calculate mood similarity matrix
        self.mood_similarity = cosine_similarity(self.mood_matrix)
        
        return self
    
    def recommend_by_mood(self, current_mood, target_mood=None, top_n=5):
        """
        Recommend movies based on mood transitions.
        
        Parameters:
        -----------
        current_mood : str
            User's current mood
        target_mood : str, optional
            Desired mood after watching (if None, will maintain current_mood)
        top_n : int
            Number of recommendations to return
            
        Returns:
        --------
        pandas DataFrame with recommended movies
        """
        if target_mood is None:
            target_mood = current_mood
        
        # Filter movies by target mood
        target_movies = self.movies_df[self.movies_df['dominant_mood'] == target_mood]
        
        if len(target_movies) == 0:
            return pd.DataFrame(columns=['movieId', 'title', 'dominant_mood'])
        
        # Sort by rating if available
        if 'avg_rating' in target_movies.columns:
            recommended = target_movies.sort_values('avg_rating', ascending=False).head(top_n)
        else:
            recommended = target_movies.sample(min(top_n, len(target_movies)))
            
        return recommended[['movieId', 'title', 'dominant_mood']]
    
    def recommend_by_movie_and_mood_transition(self, movie_id, target_mood=None, top_n=5):
        """
        Recommend movies similar to a given movie but with a specific target mood.
        
        Parameters:
        -----------
        movie_id : int
            ID of the reference movie
        target_mood : str, optional
            Desired mood (if None, will use the same mood as the reference movie)
        top_n : int
            Number of recommendations to return
            
        Returns:
        --------
        pandas DataFrame with recommended movies
        """
        if movie_id not in self.movies_df['movieId'].values:
            return pd.DataFrame(columns=['movieId', 'title', 'dominant_mood'])
        
        # Get reference movie details
        ref_movie = self.movies_df[self.movies_df['movieId'] == movie_id].iloc[0]
        
        # Determine target mood
        if target_mood is None:
            target_mood = ref_movie['dominant_mood']
            
        # Get movies with target mood
        target_mood_movies = self.movies_df[self.movies_df['dominant_mood'] == target_mood]
        
        if len(target_mood_movies) == 0:
            return pd.DataFrame(columns=['movieId', 'title', 'dominant_mood'])
            
        # Return top rated movies with that mood
        if 'avg_rating' in target_mood_movies.columns:
            recommended = target_mood_movies.sort_values('avg_rating', ascending=False).head(top_n)
        else:
            recommended = target_mood_movies.sample(min(top_n, len(target_mood_movies)))
            
        return recommended[['movieId', 'title', 'dominant_mood']]