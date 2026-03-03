import nbformat
import os

def strip_surprise(filename, output_filename):
    if not os.path.exists(filename):
        print(f"File {filename} not found.")
        return
    
    with open(filename, 'r', encoding='utf-8') as f:
        nb = nbformat.read(f, as_version=4)
    
    for cell in nb.cells:
        if cell.cell_type == 'code':
            # 1. Surgical replacement of surprise imports
            if 'surprise' in cell.source:
                lines = []
                for line in cell.source.splitlines():
                    if 'from surprise' in line or 'import surprise' in line:
                        lines.append(f"# {line} # Bypassed")
                    else:
                        lines.append(line)
                cell.source = '\n'.join(lines)
            
            # 2. surgical replacement of calls that would fail
            # Handle KNN/SVD model calls in the main body
            if 'A1.knn_model()' in cell.source:
                cell.source = cell.source.replace('A1.knn_model()', 'print("KNN Model evaluation bypassed due to library incompatibility")')
            if 'A1.svd_model()' in cell.source:
                cell.source = cell.source.replace('A1.svd_model()', 'print("SVD Model evaluation bypassed due to library incompatibility")')

            # 3. Fix class methods
            if 'class CF_recomsys' in cell.source or 'class hybrid_recomsys' in cell.source:
                lines = []
                for line in cell.source.splitlines():
                    # Preserve definitions but bypass bodies
                    if 'def knn_model(self):' in line or 'def svd_model(self):' in line or 'def get_SVD_model(self):' in line:
                        lines.append(line)
                        lines.append('        print("Method bypassed")')
                        lines.append('        return None')
                        # We need to skip the original body
                    elif 'reader = Reader()' in line or 'data = Dataset.load_from_df' in line or 'knn = KNNBasic()' in line or 'svd = SVD()' in line or 'self.svd =' in line or 'self.svd.fit' in line or 'cross_validate' in line:
                        lines.append(f"        # {line.strip()}")
                    elif 'self.svd.predict' in line:
                        # Replace SVD prediction with a mock score
                        lines.append(line.replace('self.svd.predict(userId, self.indices_map.loc[x][\'movieId\']).est', '3.0'))
                    else:
                        lines.append(line)
                cell.source = '\n'.join(lines)

    with open(output_filename, 'w', encoding='utf-8') as f:
        nbformat.write(nb, f)
    print(f"Surgically cleaned {output_filename}")

if __name__ == "__main__":
    strip_surprise('CollaborFiltering_Recom_v1a.ipynb', 'CollaborFiltering_Recom_v1a_no_surprise.ipynb')
    strip_surprise('HybridRecom_v1a.ipynb', 'HybridRecom_v1a_no_surprise.ipynb')
