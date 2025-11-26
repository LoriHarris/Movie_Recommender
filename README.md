# Mood-Based Movie Recommendation System

A recommendation system that suggests movies based on your current mood and how you want to feel after watching.

## Features

- Select from 7 different mood states (happy, sad, excited, relaxed, tense, thoughtful, romantic)
- Specify whether you want to maintain, change, or intensify your mood
- Choose a specific target mood when changing your emotional state
- View personalized movie recommendations with mood explanations
- Track your mood history and get insights about your preferences

## Installation

1. Clone this repository:
git clone https://github.com/LoriHarris/Movie_Recommender/
    * cd movie-recommender
    * cd mood-movie-recommender
    * cd mood-recommender-ui


2. Install dependencies:
pip install -r requirements.txt


3. Ensure you have the movie dataset:
    * Place `enhanced_mood_movies.csv` in the root directory

4. Run the application: python app.py


5. Access the web interface at: http://localhost:5000

## System Requirements

- Python 3.7 or higher
- Web browser (Chrome, Firefox, Safari, Edge)
- 4GB RAM minimum recommended

## Usage

1. On the homepage, select your current mood
2. Choose what you want to do with this mood (maintain/change/intensify)
3. If changing, select your desired target mood
4. View personalized recommendations
5. Click on individual movies for more details
6. Check your profile to see your mood history

## Technology Stack

- **Backend**: Python, Flask, pandas, scikit-learn
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Data Processing**: pandas, NumPy
- **Machine Learning**: scikit-learn (cosine similarity, feature engineering)

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- MovieLens dataset for the initial movie data
- TMDB API for additional movie information
