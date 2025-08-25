import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import random

class Moodify:
    def __init__(self):
        # Synthetic user listening history data
        self.user_history = pd.DataFrame({
            'user_id': [1, 1, 1, 2, 2, 2, 3, 3, 3],
            'song_id': [101, 102, 103, 201, 202, 203, 301, 302, 303],
            'mood': ['happy', 'sad', 'energetic', 'sad', 'calm', 'happy', 'energetic', 'calm', 'sad'],
            'danceability': [0.7, 0.3, 0.9, 0.2, 0.5, 0.8, 0.9, 0.4, 0.3],
            'energy': [0.8, 0.2, 0.9, 0.3, 0.4, 0.7, 0.9, 0.3, 0.2],
            'valence': [0.9, 0.1, 0.8, 0.2, 0.5, 0.7, 0.8, 0.4, 0.1]
        })

        # Synthetic song metadata
        self.song_metadata = pd.DataFrame({
            'song_id': [101, 102, 103, 201, 202, 203, 301, 302, 303, 401, 402, 403],
            'danceability': [0.7, 0.3, 0.9, 0.2, 0.5, 0.8, 0.9, 0.4, 0.3, 0.6, 0.2, 0.8],
            'energy': [0.8, 0.2, 0.9, 0.3, 0.4, 0.7, 0.9, 0.3, 0.2, 0.7, 0.3, 0.6],
            'valence': [0.9, 0.1, 0.8, 0.2, 0.5, 0.7, 0.8, 0.4, 0.1, 0.6, 0.2, 0.9]
        })

    def infer_mood(self, user_id):
        user_data = self.user_history[self.user_history['user_id'] == user_id]
        if user_data.empty:
            return 'neutral'

        mood_counts = user_data['mood'].value_counts()
        return mood_counts.idxmax()

    def recommend_songs(self, user_id, explicit_mood=None, num_recommendations=3):
        inferred_mood = explicit_mood if explicit_mood else self.infer_mood(user_id)

        # Filter songs based on inferred or explicit mood from user history
        relevant_songs = self.user_history[self.user_history['mood'] == inferred_mood]['song_id'].unique()
        available_songs = self.song_metadata[~self.song_metadata['song_id'].isin(relevant_songs)]

        if available_songs.empty:
            available_songs = self.song_metadata  # Fallback to all songs if no matches

        # Scale features for similarity calculation
        features = ['danceability', 'energy', 'valence']
        scaler = StandardScaler()
        scaled_features = scaler.fit_transform(available_songs[features])

        # Calculate cosine similarity
        user_profile = self.user_history[self.user_history['user_id'] == user_id][features].mean().values.reshape(1, -1)
        scaled_user_profile = scaler.transform(user_profile)

        similarities = cosine_similarity(scaled_user_profile, scaled_features)
        song_indices = np.argsort(similarities[0])[::-1][:num_recommendations]

        recommended_songs = available_songs.iloc[song_indices]['song_id'].tolist()
        return recommended_songs

# Example usage
moodify = Moodify()
user_id = 1
recommendations = moodify.recommend_songs(user_id)
print(f"Recommended songs for user {user_id}: {recommendations}")

user_id = 2
recommendations = moodify.recommend_songs(user_id, explicit_mood='energetic')
print(f"Recommended songs for user {user_id} with explicit mood 'energetic': {recommendations}")

user_id = 4 #New user
recommendations = moodify.recommend_songs(user_id)
print(f"Recommended songs for new user {user_id}: {recommendations}")