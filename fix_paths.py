import os

replacements = {
    r"C:\Users\MMIL\Panithan\Git_projects\TheMoviesDataset\archive\movies_metadata.csv": "data/movies_metadata.csv",
    r"C:\Users\MMIL\Panithan\Git_projects\TheMoviesDataset\archive\ratings_small.csv": "data/ratings_small.csv",
    r"C:\Users\MMIL\Panithan\Git_projects\TheMoviesDataset\archive\links_small.csv": "data/links_small.csv",
    r"C:\Users\MMIL\Panithan\Git_projects\movies_metadata.csv": "data/movies_metadata.csv",
    r"C:\Users\MMIL\Panithan\Git_projects\credits.csv": "data/credits.csv",
    r"C:\Users\MMIL\Panithan\Git_projects\keywords.csv": "data/keywords.csv",
    r"C:\Users\MMIL\Panithan\Git_projects\MovieLensDataset\ml-100k\u.user": "data/ml-100k/u.user",
    r"C:\Users\MMIL\Panithan\Git_projects\MovieLensDataset\ml-100k\u.item": "data/ml-100k/u.item",
    r"C:\Users\MMIL\Panithan\Git_projects\MovieLensDataset\ml-100k\u.data": "data/ml-100k/u.data",
}

def fix_notebook(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    for old, new in replacements.items():
        # Replace normal path
        content = content.replace(old, new)
        # Replace double backslash (for JSON)
        content = content.replace(old.replace('\\', '\\\\'), new.replace('\\', '\\\\'))
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Fixed {file_path}")

if __name__ == "__main__":
    for file in os.listdir('.'):
        if file.endswith('.ipynb'):
            fix_notebook(file)
