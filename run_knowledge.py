import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
from unittest.mock import patch
import os

def run_knowledge_recom():
    with open('KnowledgeRecom_v1a.ipynb', 'r', encoding='utf-8') as f:
        nb = nbformat.read(f, as_version=4)
    
    # We will insert a cell that overrides input at the very beginning of the notebook execution
    # But since ExecutePreprocessor runs in a separate kernel, we need the kernel itself to have the mock.
    # So inserting a cell is the right way.
    
    inputs = ["comedy", "40", "180", "1993", "2012", "action", "40", "150", "1900", "2010"]
    
    mock_cell = nbformat.v4.new_code_cell(source=f"""
import builtins
ITERATOR = iter({inputs})
def mocked_input(prompt=''):
    try:
        val = next(ITERATOR)
        print(f"MOCKED INPUT: {{val}}")
        return val
    except StopIteration:
        return '0'
builtins.input = mocked_input
""")
    nb.cells.insert(0, mock_cell)
    
    # To avoid StdinNotImplementedError, we must ensure the preprocessor 
    # doesn't try to use the real stdin. 
    # Actually, the error happens when input() is called and the kernel's allow_stdin is False.
    # By mocking it, it shouldn't call the real input().
    
    ep = ExecutePreprocessor(timeout=600, kernel_name='python3')
    try:
        ep.preprocess(nb, {'metadata': {'path': '.'}})
        with open('KnowledgeRecom_v1a_executed.ipynb', 'w', encoding='utf-8') as f:
            nbformat.write(nb, f)
        print("Successfully executed KnowledgeRecom_v1a.ipynb")
    except Exception as e:
        print(f"Error executing KnowledgeRecom_v1a.ipynb: {e}")

if __name__ == "__main__":
    run_knowledge_recom()
