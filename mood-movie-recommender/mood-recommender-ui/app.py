# app.py
from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import pandas as pd
import uuid
from datetime import datetime

# Import your recommendation engine
from recommendation.engine import MoodBasedRecommender

app = Flask(__name__)
app.secret_key = os.urandom(24)  # For session management

# Initialize the recommendation engine
recommender = MoodBasedRecommender()
success = recommender.load_data()  # Load movie data
if not success:
    print("WARNING: Failed to load movie data!")

success = recommender.prepare_features()  # Prepare features for recommendations
if not success:
    print("WARNING: Failed to prepare features!")

# Store active user sessions with their history
user_sessions = {}

@app.route('/')
def index():
    """Homepage with mood selection interface"""
    # Generate a session ID if not present
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())
        user_sessions[session['user_id']] = {
            'history': [],
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    # List of available moods
    moods = ['happy', 'sad', 'excited', 'relaxed', 'tense', 'thoughtful', 'romantic']
    
    return render_template('index.html', moods=moods)

@app.route('/recommendations', methods=['POST'])
def get_recommendations():
    """Process the user's mood selection and display recommendations"""
    if request.method == 'POST':
        # Get form data
        current_mood = request.form.get('current_mood', '')
        preference = request.form.get('preference', '')
        target_mood = request.form.get('target_mood', None)
        reference_movie_id = request.form.get('reference_movie', None)
        
        # Print debugging information
        print(f"\n--- Recommendation Request ---")
        print(f"Current mood: {current_mood}")
        print(f"Preference: {preference}")
        print(f"Target mood: {target_mood}")
        print(f"Reference movie: {reference_movie_id}")
        
        # Validate inputs
        if current_mood not in ['happy', 'sad', 'excited', 'relaxed', 'tense', 'thoughtful', 'romantic']:
            flash('Please select a valid mood')
            return redirect(url_for('index'))
        
        if preference not in ['maintain', 'change', 'intensify']:
            preference = None  # Let system decide based on most common preference
        
        # Validate target_mood if preference is 'change'
        if preference == 'change':
            if not target_mood or target_mood not in ['happy', 'sad', 'excited', 'relaxed', 'tense', 'thoughtful', 'romantic']:
                flash('Please select a valid target mood')
                return redirect(url_for('index'))
        
        # Store this request in user history
        if 'user_id' in session and session['user_id'] in user_sessions:
            user_sessions[session['user_id']]['history'].append({
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'mood': current_mood,
                'preference': preference,
                'target_mood': target_mood if preference == 'change' else None
            })
        
        # Get recommendations
        try:
            # IMPORTANT CHANGE: First check if we have movies with the target mood
            if preference == 'change' and target_mood:
                # Check if we have movies with this target mood
                target_mood_count = len(recommender.movies_df[recommender.movies_df['dominant_mood'] == target_mood])
                print(f"Found {target_mood_count} movies with target mood: {target_mood}")
                
                if target_mood_count == 0:
                    # No movies found for this target mood
                    flash(f"Sorry, we don't have any movies tagged as '{target_mood}' in our database yet.")
                    return redirect(url_for('index'))
            
            # Now try to get recommendations
            if reference_movie_id and reference_movie_id.isdigit():
                # Hybrid recommendations
                recommendations = recommender.hybrid_recommend(
                    current_mood, 
                    int(reference_movie_id), 
                    n=6, 
                    preference=preference,
                    target_mood=target_mood
                )
                recommendation_type = "Hybrid"
            else:
                # Basic mood-based recommendations
                recommendations = recommender.recommend_by_mood(
                    current_mood, 
                    n=6, 
                    preference=preference,
                    target_mood=target_mood
                )
                recommendation_type = "Mood-Based"
            
            print(f"Recommendation call completed, found {len(recommendations) if not recommendations.empty else 0} movies")
            
            # IMPORTANT CHANGE: If no recommendations found, fallback to showing popular movies in that mood
            if recommendations.empty:
                final_target_mood = target_mood if preference == 'change' and target_mood else current_mood
                print(f"No specific recommendations found, trying fallback to popular {final_target_mood} movies")
                
                # Fallback: just get popular movies of the target mood
                fallback_recommendations = recommender.movies_df[recommender.movies_df['dominant_mood'] == final_target_mood].copy()
                
                if not fallback_recommendations.empty:
                    if 'avg_rating' in fallback_recommendations.columns:
                        fallback_recommendations = fallback_recommendations.sort_values('avg_rating', ascending=False).head(6)
                    else:
                        fallback_recommendations = fallback_recommendations.head(6)
                    
                    recommendations = fallback_recommendations
                    print(f"Fallback found {len(recommendations)} movies")
            
            # Convert to list of dicts for template
            recommendations_list = []
            if not recommendations.empty:
                for _, movie in recommendations.iterrows():
                    movie_data = {
                        'id': movie.get('movieId', 0),
                        'title': movie.get('title', 'Unknown'),
                        'mood': movie.get('dominant_mood', 'Unknown'),
                        'genres': movie.get('genres', '').split('|') if isinstance(movie.get('genres'), str) else []
                    }
                    
                    # Add rating if available
                    if 'avg_rating' in movie:
                        movie_data['rating'] = round(movie['avg_rating'], 1)
                    
                    recommendations_list.append(movie_data)
            
            # Determine target mood for explanation
            if preference == 'change' and target_mood:
                display_target_mood = target_mood
            elif preference == 'change':
                display_target_mood = recommender.determine_target_mood(current_mood, preference)
            else:
                display_target_mood = current_mood
                
            return render_template(
                'recommendations.html',
                current_mood=current_mood,
                preference=preference or "automatic",
                target_mood=display_target_mood,
                recommendations=recommendations_list,
                recommendation_type=recommendation_type
            )
            
        except Exception as e:
            print(f"ERROR generating recommendations: {str(e)}")
            import traceback
            traceback.print_exc()
            flash(f"Error generating recommendations. Please try again.")
            return redirect(url_for('index'))
    
    return redirect(url_for('index'))

@app.route('/profile')
def profile():
    """Display user profile and recommendation history"""
    if 'user_id' not in session or session['user_id'] not in user_sessions:
        flash('Session not found')
        return redirect(url_for('index'))
    
    user_data = user_sessions[session['user_id']]
    
    # Get mood statistics
    mood_counts = {}
    for entry in user_data['history']:
        mood = entry['mood']
        if mood in mood_counts:
            mood_counts[mood] += 1
        else:
            mood_counts[mood] = 1
    
    # Sort by frequency
    mood_stats = sorted(mood_counts.items(), key=lambda x: x[1], reverse=True)
    
    return render_template(
        'profile.html',
        history=user_data['history'],
        mood_stats=mood_stats,
        session_start=user_data['created_at']
    )

@app.route('/about')
def about():
    """About page with information about the recommendation system"""
    return render_template('about.html')

@app.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    """Display detailed information about a specific movie"""
    # Get movie details from recommender
    movie_df = recommender.movies_df
    
    if movie_df is not None and not movie_df.empty:
        movie = movie_df[movie_df['movieId'] == movie_id]
        
        if not movie.empty:
            # Get first match
            movie = movie.iloc[0]
            
            # Convert to dict for template
            movie_data = {
                'id': movie_id,
                'title': movie.get('title', 'Unknown'),
                'mood': movie.get('dominant_mood', 'Unknown'),
                'genres': movie.get('genres', '').split('|') if isinstance(movie.get('genres'), str) else [],
                'overview': movie.get('overview', 'No description available.')
            }
            
            # Add rating if available
            if 'avg_rating' in movie:
                movie_data['rating'] = round(movie['avg_rating'], 1)
            
            # Get similar movies as recommendations
            try:
                similar_movies = recommender.hybrid_recommend(
                    movie.get('dominant_mood', 'happy'),
                    movie_id,
                    n=4,
                    preference='maintain'
                )
                
                similar_list = []
                if not similar_movies.empty:
                    for _, rec in similar_movies.iterrows():
                        if rec.get('movieId') != movie_id:  # Exclude current movie
                            similar_list.append({
                                'id': rec.get('movieId', 0),
                                'title': rec.get('title', 'Unknown'),
                                'mood': rec.get('dominant_mood', 'Unknown')
                            })
                
                return render_template('movie_detail.html', movie=movie_data, similar_movies=similar_list)
                
            except Exception as e:
                flash(f"Error getting similar movies: {str(e)}")
                
            return render_template('movie_detail.html', movie=movie_data, similar_movies=[])
            
    # Movie not found
    flash('Movie not found')
    return redirect(url_for('index'))

@app.route('/check_data')
def check_data():
    """Admin route to check data quality"""
    if recommender.movies_df is None:
        return "Movie data not loaded"
    
    total_movies = len(recommender.movies_df)
    mood_distribution = recommender.movies_df['dominant_mood'].value_counts().to_dict()
    
    # Format as HTML
    html = f"<h1>Data Quality Check</h1>"
    html += f"<p>Total movies: {total_movies}</p>"
    html += f"<h2>Mood Distribution:</h2><ul>"
    
    for mood, count in mood_distribution.items():
        html += f"<li>{mood}: {count} movies ({count/total_movies:.1%})</li>"
    
    html += "</ul>"
    
    # Check for sample movies in each mood
    html += "<h2>Sample Movies by Mood:</h2>"
    for mood in mood_distribution.keys():
        mood_movies = recommender.movies_df[recommender.movies_df['dominant_mood'] == mood].head(3)
        
        html += f"<h3>{mood.capitalize()} Movies:</h3><ul>"
        if len(mood_movies) > 0:
            for _, movie in mood_movies.iterrows():
                html += f"<li>{movie['title']}</li>"
        else:
            html += "<li>No movies found</li>"
        html += "</ul>"
    
    return html

@app.route('/movie_counts')
def movie_counts():
    """Show how many movies are in each mood category"""
    if recommender.movies_df is None:
        return "No movies loaded"
    
    counts = recommender.movies_df['dominant_mood'].value_counts()
    return str(counts)

if __name__ == '__main__':
    app.run(debug=True)