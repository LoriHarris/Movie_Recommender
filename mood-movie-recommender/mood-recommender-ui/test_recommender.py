# test_recommender.py
import unittest
import pandas as pd
from recommendation.engine import MoodBasedRecommender

class TestRecommender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Set up test environment once before all tests"""
        cls.recommender = MoodBasedRecommender()
        cls.recommender.load_data('test_movies.csv')
        cls.recommender.prepare_features()
    
    def test_data_loading(self):
        """Test that data is loaded correctly"""
        self.assertIsNotNone(self.recommender.movies_df)
        self.assertGreater(len(self.recommender.movies_df), 0)
        self.assertIn('dominant_mood', self.recommender.movies_df.columns)
    
    def test_mood_coverage(self):
        """Test that all mood categories are represented"""
        expected_moods = ['happy', 'sad', 'excited', 'relaxed', 'tense', 'thoughtful', 'romantic']
        actual_moods = self.recommender.movies_df['dominant_mood'].unique()
        for mood in expected_moods:
            self.assertIn(mood, actual_moods)
    
    def test_maintain_preference(self):
        """Test recommendations for maintain preference"""
        for mood in ['happy', 'sad', 'excited', 'relaxed', 'tense', 'thoughtful', 'romantic']:
            recs = self.recommender.recommend_by_mood(mood, preference='maintain', n=3)
            self.assertFalse(recs.empty)
            # All recommendations should have the same mood as requested
            self.assertTrue(all(recs['dominant_mood'] == mood))
    
    def test_change_preference(self):
        """Test recommendations for change preference"""
        for mood in ['happy', 'sad', 'excited', 'relaxed', 'tense', 'thoughtful', 'romantic']:
            target_mood = 'happy' if mood != 'happy' else 'relaxed'
            recs = self.recommender.recommend_by_mood(
                mood, preference='change', target_mood=target_mood, n=3
            )
            self.assertFalse(recs.empty)
            # All recommendations should have the target mood
            self.assertTrue(all(recs['dominant_mood'] == target_mood))
    
    def test_intensify_preference(self):
        """Test recommendations for intensify preference"""
        for mood in ['happy', 'sad', 'excited', 'relaxed', 'tense', 'thoughtful', 'romantic']:
            recs = self.recommender.recommend_by_mood(mood, preference='intensify', n=3)
            self.assertFalse(recs.empty)
            # All recommendations should have the same mood as requested
            self.assertTrue(all(recs['dominant_mood'] == mood))
    
    def test_hybrid_recommendations(self):
        """Test hybrid recommendations with a reference movie"""
        if len(self.recommender.movies_df) > 0:
            sample_movie = self.recommender.movies_df.iloc[0]
            movie_id = sample_movie['movieId']
            mood = sample_movie['dominant_mood']
            
            recs = self.recommender.hybrid_recommend(mood, movie_id, n=3)
            self.assertFalse(recs.empty)
            # Recommendations should not include the reference movie
            self.assertFalse((recs['movieId'] == movie_id).any())
    
    def test_performance(self):
        """Test recommendation generation performance"""
        import time
        
        start_time = time.time()
        self.recommender.recommend_by_mood('happy', n=5)
        simple_time = time.time() - start_time
        
        start_time = time.time()
        if len(self.recommender.movies_df) > 0:
            movie_id = self.recommender.movies_df.iloc[0]['movieId']
            self.recommender.hybrid_recommend('happy', movie_id, n=5)
        hybrid_time = time.time() - start_time
        
        # Basic performance assertions - adjust thresholds as needed
        self.assertLess(simple_time, 1.0)  # Simple recommendation should take < 1 sec
        self.assertLess(hybrid_time, 1.5)  # Hybrid recommendation should take < 1.5 sec

if __name__ == '__main__':
    unittest.main()