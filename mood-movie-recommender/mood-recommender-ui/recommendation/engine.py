import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import joblib
import os

class MoodBasedRecommender:
    """
    Recommendation system that considers both movie content and users' mood transitions.
    """
    
    def __init__(self):
        self.movies_df = None
        self.feature_matrix = None
        self.mood_transition_prefs = {
            'happy': {'maintain': 0.58, 'change': 0.22, 'intensify': 0.20},
            'sad': {'maintain': 0.23, 'change': 0.62, 'intensify': 0.15},
            'excited': {'maintain': 0.45, 'change': 0.25, 'intensify': 0.30},
            'relaxed': {'maintain': 0.52, 'change': 0.28, 'intensify': 0.20},
            'tense': {'maintain': 0.25, 'change': 0.53, 'intensify': 0.22},
            'thoughtful': {'maintain': 0.47, 'change': 0.33, 'intensify': 0.20},
            'romantic': {'maintain': 0.40, 'change': 0.30, 'intensify': 0.30}
        }
        
        # Define mood similarity
        self.mood_similarity = {
            'happy': {'happy': 1.0, 'excited': 0.7, 'romantic': 0.5, 'relaxed': 0.4, 'thoughtful': 0.2, 'tense': -0.2, 'sad': -0.3},
            'sad': {'sad': 1.0, 'thoughtful': 0.5, 'relaxed': 0.3, 'romantic': 0.2, 'tense': 0.2, 'excited': -0.2, 'happy': -0.3},
            'excited': {'excited': 1.0, 'happy': 0.7, 'tense': 0.5, 'romantic': 0.4, 'thoughtful': 0.1, 'relaxed': -0.1, 'sad': -0.2},
            'relaxed': {'relaxed': 1.0, 'thoughtful': 0.6, 'happy': 0.4, 'sad': 0.3, 'romantic': 0.3, 'excited': -0.1, 'tense': -0.5},
            'tense': {'tense': 1.0, 'excited': 0.5, 'sad': 0.2, 'thoughtful': 0.2, 'romantic': 0.0, 'happy': -0.2, 'relaxed': -0.5},
            'thoughtful': {'thoughtful': 1.0, 'relaxed': 0.6, 'sad': 0.5, 'romantic': 0.4, 'happy': 0.2, 'tense': 0.2, 'excited': 0.1},
            'romantic': {'romantic': 1.0, 'happy': 0.5, 'excited': 0.4, 'relaxed': 0.3, 'thoughtful': 0.4, 'sad': 0.2, 'tense': 0.0}
        }
        
        # Define common mood transitions
        self.mood_transitions = {
            'sad': ['happy', 'relaxed', 'thoughtful'],  # When sad, people often want to feel happy, relaxed or thoughtful
            'tense': ['relaxed', 'happy', 'excited'],   # When tense, people want to relax or get happy/excited
            'happy': ['happy', 'excited', 'romantic'],  # When happy, people want to stay happy or get excited/romantic
            'excited': ['excited', 'happy', 'tense'],   # etc.
            'relaxed': ['relaxed', 'thoughtful', 'happy'],
            'thoughtful': ['thoughtful', 'relaxed', 'happy'],
            'romantic': ['romantic', 'happy', 'thoughtful']
        }
    
    def load_data(self, movies_file='enhanced_mood_movies.csv'):
        """Load movie data with engineered features."""
        try:
            self.movies_df = pd.read_csv(movies_file)
            print(f"Loaded {len(self.movies_df)} movies")
            
            # Add missing columns if needed
            if 'avg_rating' not in self.movies_df.columns:
                print("Adding missing avg_rating column")
                self.movies_df['avg_rating'] = 3.0  # Default rating
                
            return True
        except Exception as e:
            print(f"Error loading movie data: {e}")
            return False
    
    def prepare_features(self):
        """Prepare features for content-based recommendations."""
        if self.movies_df is None:
            print("No movie data loaded. Call load_data() first.")
            return False
        
        # Identify feature columns
        feature_cols = []
        
        # Sentiment features
        sentiment_cols = ['sentiment_negative', 'sentiment_neutral', 'sentiment_positive', 'sentiment_compound']
        feature_cols.extend([col for col in sentiment_cols if col in self.movies_df.columns])
        
        # Genre features
        genre_cols = [col for col in self.movies_df.columns if col.startswith('genre_')]
        feature_cols.extend(genre_cols)
        
        # Mood vector features
        mood_cols = [col for col in self.movies_df.columns if col.startswith('mood_vec_')]
        feature_cols.extend(mood_cols)
        
        # Other numeric features
        other_cols = ['overview_word_count', 'exclamation_count', 'question_count']
        feature_cols.extend([col for col in other_cols if col in self.movies_df.columns])
        
        if not feature_cols:
            print("No usable feature columns found!")
            return False
        
        print(f"Using {len(feature_cols)} features for recommendations")
        
        # Select and scale features
        X = self.movies_df[feature_cols].fillna(0)
        scaler = StandardScaler()
        self.feature_matrix = scaler.fit_transform(X)
        
        return True
    
    def calculate_similarity(self):
        """Calculate cosine similarity matrix between movies."""
        if self.feature_matrix is None:
            print("Feature matrix not prepared. Call prepare_features() first.")
            return None
        
        # Calculate cosine similarity
        similarity_matrix = cosine_similarity(self.feature_matrix)
        return similarity_matrix
    
    def get_mood_transition_preference(self, current_mood, user_id=None):
        """Determine how the user prefers to transition from current mood."""
        if user_id is not None:
            # This would check a user_preferences dataframe
            # For now, we'll use the average preferences
            pass
        
        mood_prefs = self.mood_transition_prefs.get(current_mood, 
                         {'maintain': 0.33, 'change': 0.33, 'intensify': 0.34})
        
        return max(mood_prefs.items(), key=lambda x: x[1])[0]
    
    def determine_target_mood(self, current_mood, preference=None):
        """Determine target mood based on current mood and preference."""
        if preference is None:
            preference = self.get_mood_transition_preference(current_mood)
        
        if preference == 'maintain':
            return current_mood
        elif preference == 'intensify':
            return current_mood  # Same mood but we'll boost intensity in recommendation logic
        elif preference == 'change':
            # Get top transition target from current mood
            if current_mood in self.mood_transitions and self.mood_transitions[current_mood]:
                return self.mood_transitions[current_mood][0]
            else:
                # Default to happy if no transitions defined
                return 'happy'
        else:
            return current_mood
    
    def recommend_by_mood(self, current_mood, n=5, preference=None, target_mood=None, user_id=None):
        """
        Recommend movies based on mood transitions.
        
        Args:
            current_mood: User's current mood
            n: Number of recommendations
            preference: Force a specific transition preference
            target_mood: Specific target mood (overrides automatic determination)
            user_id: User ID for personalized preferences
        """
        if self.movies_df is None or self.feature_matrix is None:
            print("Data not loaded or prepared. Call load_data() and prepare_features().")
            return pd.DataFrame()
        
        # Determine how user wants to transition from this mood
        if preference is None:
            preference = self.get_mood_transition_preference(current_mood, user_id)
        
        print(f"Mood transition preference: {preference}")
        
        # Initialize target_mood variable
        final_target_mood = None
        
        if preference in ['maintain', 'intensify']:
            # For maintain and intensify, keep the same mood but with different logic
            final_target_mood = current_mood
            
            # Get movies matching this mood
            mood_matches = self.movies_df[self.movies_df['dominant_mood'] == final_target_mood].copy()
            
            if len(mood_matches) == 0:
                print(f"No movies found for mood: {final_target_mood}")
                return pd.DataFrame()
            
            if preference == 'intensify':
                # For intensify, prioritize stronger mood signals
                if 'sentiment_compound' in mood_matches.columns:
                    # For happy/positive moods, higher sentiment is more intense
                    if final_target_mood in ['happy', 'romantic', 'excited']:
                        mood_matches = mood_matches.sort_values('sentiment_compound', ascending=False)
                    # For sad/negative moods, lower sentiment is more intense
                    elif final_target_mood in ['sad', 'tense']:
                        mood_matches = mood_matches.sort_values('sentiment_compound', ascending=True)
            
            # Prioritize by ratings if available
            if 'avg_rating' in mood_matches.columns:
                if preference == 'maintain':
                    # For maintain, just use rating
                    mood_matches = mood_matches.sort_values('avg_rating', ascending=False)
                elif preference == 'intensify':
                    # For intensify, we've already sorted by sentiment, now consider rating too
                    if 'sentiment_compound' in mood_matches.columns:
                        # Normalize sentiment for combining with rating
                        max_abs_sentiment = mood_matches['sentiment_compound'].abs().max() or 1
                        mood_matches['normalized_sentiment'] = mood_matches['sentiment_compound'] / max_abs_sentiment
                        
                        # Create combined score - more weight to sentiment for intensification
                        mood_matches['combined_score'] = mood_matches['normalized_sentiment'] * 0.7 + mood_matches['avg_rating'] / 5 * 0.3
                        mood_matches = mood_matches.sort_values('combined_score', ascending=False)
                    else:
                        # If no sentiment data, just use rating
                        mood_matches = mood_matches.sort_values('avg_rating', ascending=False)
            
            recommendations = mood_matches.head(n)
            
        else:  # preference == 'change'
            # If target_mood is explicitly provided and valid, use it
            # Otherwise determine target mood from common transitions
            valid_moods = ['happy', 'sad', 'excited', 'relaxed', 'tense', 'thoughtful', 'romantic']
            if target_mood in valid_moods:
                final_target_mood = target_mood
            else:
                # Determine target mood for change based on common transitions
                final_target_mood = self.determine_target_mood(current_mood, 'change')
            
            print(f"Target mood for change: {final_target_mood}")
            
            # Get movies matching target mood
            mood_matches = self.movies_df[self.movies_df['dominant_mood'] == final_target_mood].copy()
            
            if len(mood_matches) == 0:
                print(f"No movies found for target mood: {final_target_mood}")
                return pd.DataFrame()
            
            # Sort by rating
            if 'avg_rating' in mood_matches.columns:
                mood_matches = mood_matches.sort_values('avg_rating', ascending=False)
            
            recommendations = mood_matches.head(n)
        
        # Get available columns for return
        available_columns = ['movieId', 'title', 'dominant_mood']
        if 'genres' in recommendations.columns:
            available_columns.append('genres')
        if 'avg_rating' in recommendations.columns:
            available_columns.append('avg_rating')
        
        return recommendations[available_columns]
    
    def hybrid_recommend(self, current_mood, movie_id=None, n=5, preference=None, target_mood=None, user_id=None):
        """
        Hybrid recommendation combining content-based and mood-based approaches.
        """
        if self.movies_df is None or self.feature_matrix is None:
            print("Data not loaded or prepared. Call load_data() and prepare_features().")
            return pd.DataFrame()
        
        # Determine how user wants to transition from this mood
        if preference is None:
            preference = self.get_mood_transition_preference(current_mood, user_id)
        
        # Determine target mood - either explicitly provided or from common patterns
        valid_moods = ['happy', 'sad', 'excited', 'relaxed', 'tense', 'thoughtful', 'romantic']
        if preference == 'change' and target_mood in valid_moods:
            final_target_mood = target_mood
        else:
            final_target_mood = self.determine_target_mood(current_mood, preference)
        
        # Calculate similarity matrix
        similarity_matrix = self.calculate_similarity()
        
        # If reference movie provided, use content-based approach
        if movie_id is not None and movie_id in self.movies_df['movieId'].values:
            # Get index of reference movie
            movie_idx = self.movies_df.index[self.movies_df['movieId'] == movie_id].tolist()[0]
            
            # Get similarity scores
            movie_similarities = similarity_matrix[movie_idx]
            
            # Create DF with similarities
            similar_movies = pd.DataFrame({
                'movieId': self.movies_df['movieId'],
                'title': self.movies_df['title'],
                'genres': self.movies_df['genres'] if 'genres' in self.movies_df.columns else '',
                'dominant_mood': self.movies_df['dominant_mood'],
                'similarity': movie_similarities
            })
            
            # Filter for target mood
            mood_matches = similar_movies[similar_movies['dominant_mood'] == final_target_mood].copy()
            
            if len(mood_matches) < n:
                # Not enough exact matches, add similar moods
                similar_moods = [m for m, score in self.mood_similarity[final_target_mood].items() 
                               if score >= 0.5 and m != final_target_mood]
                for mood in similar_moods:
                    additional = similar_movies[similar_movies['dominant_mood'] == mood].copy()
                    mood_matches = pd.concat([mood_matches, additional])
                    if len(mood_matches) >= n * 2:  # Get more than needed, then sort and trim
                        break
            
            # Sort by similarity
            recommendations = mood_matches.sort_values('similarity', ascending=False)
            
            # Exclude the reference movie
            recommendations = recommendations[recommendations['movieId'] != movie_id]
            
            # Take top N
            recommendations = recommendations.head(n)
        
        else:
            # Without reference movie, use mood-based approach
            recommendations = self.recommend_by_mood(
                current_mood, 
                n=n, 
                preference=preference, 
                target_mood=target_mood, 
                user_id=user_id
            )
        
        # Get available columns for return
        available_columns = ['movieId', 'title', 'dominant_mood']
        if 'genres' in recommendations.columns:
            available_columns.append('genres')
        if 'avg_rating' in recommendations.columns:
            available_columns.append('avg_rating')
        
        return recommendations[available_columns]