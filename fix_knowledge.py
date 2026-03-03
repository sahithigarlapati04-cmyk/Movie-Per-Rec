import nbformat
import os

def fix_knowledge():
    if not os.path.exists('KnowledgeRecom_v1a.ipynb'):
        print("File not found.")
        return
    
    with open('KnowledgeRecom_v1a.ipynb', 'r', encoding='utf-8') as f:
        nb = nbformat.read(f, as_version=4)
    
    for cell in nb.cells:
        if cell.cell_type == 'code':
            if 'def get_preferrence(self):' in cell.source:
                # Replace the whole function
                cell.source = cell.source.replace(
                    'def get_preferrence(self):',
                    'def get_preferrence(self, genre="comedy", low_time=40, high_time=180, low_year=1993, high_year=2012):'
                )
                # Replace input calls with assignments from parameters
                lines = cell.source.split('\n')
                new_lines = []
                for line in lines:
                    if 'self.genre = input()' in line:
                        new_lines.append('        self.genre = genre')
                    elif 'self.low_time = int(input())' in line:
                        new_lines.append('        self.low_time = low_time')
                    elif 'self.high_time = int(input())' in line:
                        new_lines.append('        self.high_time = high_time')
                    elif 'self.low_year = int(input())' in line:
                        new_lines.append('        self.low_year = low_year')
                    elif 'self.high_year = int(input())' in line:
                        new_lines.append('        self.high_year = high_year')
                    else:
                        new_lines.append(line)
                cell.source = '\n'.join(new_lines)
            
            if 'self.get_preferrence()' in cell.source:
                cell.source = cell.source.replace('self.get_preferrence()', 'self.get_preferrence()') # Keep as is, it now has defaults
            
            # Fix Mixed Types warning for movies_metadata if possible
            if 'pd.read_csv(path_database, low_memory=True)' in cell.source:
                cell.source = cell.source.replace('low_memory=True', 'low_memory=False')

    with open('KnowledgeRecom_v1a_no_input.ipynb', 'w', encoding='utf-8') as f:
        nbformat.write(nb, f)
    print("Created KnowledgeRecom_v1a_no_input.ipynb")

if __name__ == "__main__":
    fix_knowledge()
