"""Execute all scientific notebook cells from a fresh kernel and retain outputs."""
import asyncio
import sys
import argparse
from pathlib import Path
import nbformat
from nbclient import NotebookClient

if __name__=='__main__':
    if sys.platform=='win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    parser=argparse.ArgumentParser()
    parser.add_argument('--dashboard',action='store_true',help='Internes Dashboard statt wissenschaftlichem Modell ausfÃ¼hren')
    args=parser.parse_args()
    path=Path(__file__).with_name(('Internes_Kalibrierungsdashboard.ipynb' if args.dashboard else 'Gebaeudesektormodell_Analyse.ipynb'))
    notebook=nbformat.read(path,as_version=4)
    NotebookClient(notebook,timeout=900,on_cell_start=lambda cell,cell_index: print(cell_index,flush=True),kernel_name='python3',resources={'metadata':{'path':str(path.parents[2])}}).execute()
    # Quarto must receive HTML, not only the editor-specific Plotly MIME bundle.
    for cell in notebook.cells:
        for output in cell.get('outputs', []):
            data = output.get('data', {})
            if 'application/vnd.plotly.v1+json' in data and 'text/html' not in data:
                raise RuntimeError('Plotly output lacks HTML. Set plotly.io.renderers.default = "notebook" before plotting.')
    nbformat.write(notebook,path)
    print(path)
