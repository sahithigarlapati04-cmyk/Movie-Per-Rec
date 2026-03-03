import pandas as pd
import os

def sample_datasets(sample_size=10000):
    print(f"Sampling datasets to {sample_size} movies to avoid memory issues...")
    
    if os.path.exists('data/movies_metadata.csv'):
        df = pd.read_csv('data/movies_metadata.csv', low_memory=False)
        # We should sample by popularity or some criteria to keep relevant movies
        if 'vote_count' in df.columns:
            df = df.sort_values('vote_count', ascending=False).head(sample_size)
        else:
            df = df.head(sample_size)
        
        df.to_csv('data/movies_metadata_sampled.csv', index=False)
        print("Created data/movies_metadata_sampled.csv")

if __name__ == "__main__":
    sample_datasets()
