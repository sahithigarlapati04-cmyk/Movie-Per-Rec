import pandas as pd
import numpy as np
from ast import literal_eval
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.metrics.pairwise import linear_kernel, cosine_similarity
import os

class MovieEngine:
    def __init__(self, data_dir='data/'):
        self.data_dir = data_dir
        self.metadata = None
        self.credits = None
        self.keywords = None
        self.links_small = None
        self.ratings_small = None
        self.ml_ratings = None
        self.ml_users = None
        self.ml_items = None
        
    def load_base_metadata(self):
        if self.metadata is None:
            path = os.path.join(self.data_dir, 'movies_metadata.csv')
            # Use sampled if it exists and we want speed, but for hosting let's try full first or sampled if it failed before
            # Actually Metadata-based failed on full. Let's use sampled for that SPECIFICALLY if needed.
            # For general browsing, full is fine if not doing 46k x 46k matrix.
            self.metadata = pd.read_csv(path, low_memory=False)
            self.metadata = self.metadata.drop([19730, 29503, 35587]) # Incomplete data
            self.metadata['id'] = self.metadata['id'].astype('int')
            
    def get_simple_recommendations(self, quantile=0.8, top=10):
        self.load_base_metadata()
        df = self.metadata.copy()
        df['vote_count'] = df['vote_count'].fillna(0).astype('int')
        df['vote_average'] = df['vote_average'].fillna(0).astype('float')
        
        C = df['vote_average'].mean()
        m = df['vote_count'].quantile(quantile)
        
        q_movies = df.copy().loc[df['vote_count'] >= m]
        
        def weighted_rating(x, m=m, C=C):
            v = x['vote_count']
            R = x['vote_average']
            return (v/(v+m) * R) + (m/(m+v) * C)
            
        q_movies['score'] = q_movies.apply(weighted_rating, axis=1)
        q_movies = q_movies.sort_values('score', ascending=False)
        return q_movies[['title', 'vote_count', 'vote_average', 'score']].head(top)

    def get_content_recommendations(self, title, top=10):
        self.load_base_metadata()
        df = self.metadata.copy().reset_index()
        df['overview'] = df['overview'].fillna('')
        
        tfidf = TfidfVectorizer(stop_words='english')
        tfidf_matrix = tfidf.fit_transform(df['overview'])
        
        indices = pd.Series(df.index, index=df['title']).drop_duplicates()
        if title not in indices:
            return None
        
        idx = indices[title]
        # We process in chunks or just on the relevant slice to save memory
        cosine_sim = linear_kernel(tfidf_matrix[idx], tfidf_matrix).flatten()
        sim_scores = list(enumerate(cosine_sim))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = sim_scores[1:top+1]
        
        movie_indices = [i[0] for i in sim_scores]
        return df['title'].iloc[movie_indices]

    def get_metadata_recommendations(self, title, top=10):
        # Use sampled metadata for this to avoid memory issues
        path = os.path.join(self.data_dir, 'movies_metadata_sampled.csv')
        if not os.path.exists(path):
            # Fallback to head if sampled missing
            self.load_base_metadata()
            df = self.metadata.head(10000).copy().reset_index()
        else:
            df = pd.read_csv(path, low_memory=False).reset_index()
            
        # Load credits and keywords
        cred = pd.read_csv(os.path.join(self.data_dir, 'credits.csv'), low_memory=False)
        keyw = pd.read_csv(os.path.join(self.data_dir, 'keywords.csv'), low_memory=False)
        
        cred['id'] = cred['id'].astype('int')
        keyw['id'] = keyw['id'].astype('int')
        df['id'] = df['id'].astype('int')
        
        df = df.merge(cred, on='id')
        df = df.merge(keyw, on='id')
        
        features = ['cast', 'crew', 'keywords', 'genres']
        for feature in features:
            df[feature] = df[feature].apply(literal_eval)
            
        def get_director(x):
            for i in x:
                if i['job'] == 'Director':
                    return i['name']
            return np.nan
            
        def get_list(x):
            if isinstance(x, list):
                names = [i['name'] for i in x]
                if len(names) > 3:
                    names = names[:3]
                return names
            return []
            
        df['director'] = df['crew'].apply(get_director)
        for feature in ['cast', 'keywords', 'genres']:
            df[feature] = df[feature].apply(get_list)
            
        def clean_data(x):
            if isinstance(x, list):
                return [str.lower(i.replace(" ", "")) for i in x]
            else:
                if isinstance(x, str):
                    return str.lower(x.replace(" ", ""))
                else:
                    return ''
                    
        for feature in ['cast', 'keywords', 'director', 'genres']:
            df[feature] = df[feature].apply(clean_data)
            
        def create_soup(x):
            return ' '.join(x['keywords']) + ' ' + ' '.join(x['cast']) + ' ' + x['director'] + ' ' + ' '.join(x['genres'])
            
        df['soup'] = df.apply(create_soup, axis=1)
        
        count = CountVectorizer(stop_words='english')
        count_matrix = count.fit_transform(df['soup'])
        
        indices = pd.Series(df.index, index=df['title']).drop_duplicates()
        if title not in indices:
            return None
            
        idx = indices[title]
        cosine_sim = cosine_similarity(count_matrix[idx], count_matrix).flatten()
        sim_scores = list(enumerate(cosine_sim))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = sim_scores[1:top+1]
        
        movie_indices = [i[0] for i in sim_scores]
        return df['title'].iloc[movie_indices]

    def get_knowledge_recommendations(self, genre, low_time, high_time, low_year, high_year, top=10):
        self.load_base_metadata()
        df = self.metadata.copy()
        
        df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
        df['year'] = df['release_date'].dt.year.fillna(0).astype(int)
        
        df['genres'] = df['genres'].fillna('[]').apply(literal_eval)
        df['genres'] = df['genres'].apply(lambda x: [i['name'].lower() for i in x] if isinstance(x, list) else [])
        
        # Simple weighted rating
        C = df['vote_average'].mean()
        m = df['vote_count'].quantile(0.8)
        
        def weighted_rating(x, m=m, C=C):
            v = x['vote_count']
            R = x['vote_average']
            return (v/(v+m) * R) + (m/(m+v) * C)
            
        # Filter
        qualified = df[(df['runtime'] >= low_time) & (df['runtime'] <= high_time) & (df['year'] >= low_year) & (df['year'] <= high_year)]
        qualified = qualified[qualified['genres'].apply(lambda x: genre.lower() in x)]
        qualified = qualified[qualified['vote_count'] >= m]
        
        qualified['score'] = qualified.apply(weighted_rating, axis=1)
        return qualified.sort_values('score', ascending=False).head(top)[['title', 'year', 'runtime', 'vote_average', 'score']]
