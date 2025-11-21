/**
 * main.js - JavaScript functionality for Mood Movie Recommender
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize Bootstrap tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });

    // Mood selection highlighting
    const moodOptions = document.querySelectorAll('.mood-option input');
    if (moodOptions.length > 0) {
        moodOptions.forEach(input => {
            input.addEventListener('change', function() {
                // Remove selected class from all mood options
                document.querySelectorAll('.mood-option label').forEach(label => {
                    label.classList.remove('selected');
                });
                
                // Add selected class to the chosen mood
                if (this.checked) {
                    this.parentElement.querySelector('label').classList.add('selected');
                    
                    // Show appropriate recommendation based on mood
                    showMoodGuidance(this.value);
                }
            });
        });
    }

    // Preference selection highlighting
    const preferenceOptions = document.querySelectorAll('.preference-option input');
    if (preferenceOptions.length > 0) {
        preferenceOptions.forEach(input => {
            input.addEventListener('change', function() {
                // Remove selected class from all preference options
                document.querySelectorAll('.preference-option label').forEach(label => {
                    label.classList.remove('selected');
                });
                
                // Add selected class to the chosen preference
                if (this.checked) {
                    this.parentElement.querySelector('label').classList.add('selected');
                }
            });
        });
    }
    
    // Function to show guidance text based on selected mood
    function showMoodGuidance(mood) {
        const guidanceElement = document.getElementById('mood-guidance');
        if (!guidanceElement) return;
        
        let guidanceText = '';
        
        switch(mood) {
            case 'happy':
                guidanceText = 'Most users prefer to maintain or intensify their happy mood.';
                break;
            case 'sad':
                guidanceText = 'Most users prefer to change their sad mood to something more positive.';
                break;
            case 'excited':
                guidanceText = 'Most users prefer to maintain their excited mood.';
                break;
            case 'relaxed':
                guidanceText = 'Most users prefer to maintain their relaxed mood.';
                break;
            case 'tense':
                guidanceText = 'Most users prefer to change their tense mood to something more relaxed.';
                break;
            case 'thoughtful':
                guidanceText = 'Most users prefer to maintain their thoughtful mood.';
                break;
            case 'romantic':
                guidanceText = 'Most users prefer to maintain or intensify their romantic mood.';
                break;
            default:
                guidanceText = 'Select a preference for how you want this mood to change.';
        }
        
        guidanceElement.textContent = guidanceText;
        guidanceElement.style.display = 'block';
    }
    
    // Handle movie detail page interactions
    const similarMoviesSection = document.getElementById('similar-movies-section');
    if (similarMoviesSection) {
        // Add animation to similar movies when they come into view
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('visible');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });
        
        document.querySelectorAll('.similar-movie-card').forEach(card => {
            observer.observe(card);
        });
    }
    
    // Handle feedback submission
    const feedbackForm = document.getElementById('recommendation-feedback');
    if (feedbackForm) {
        feedbackForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const feedbackData = {
                movieId: this.dataset.movieId,
                rating: document.querySelector('input[name="rating"]:checked').value,
                moodMatch: document.querySelector('input[name="mood_match"]:checked').value,
                comments: document.getElementById('feedback-comments').value
            };
            
            // Here you would send the feedback to your server
            console.log('Feedback submitted:', feedbackData);
            
            // Show thank you message
            document.getElementById('feedback-form').style.display = 'none';
            document.getElementById('feedback-thank-you').style.display = 'block';
        });
    }
});