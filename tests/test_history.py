from pathlib import Path
import sys
import pytest
sys.path.insert(0, str(Path(__file__).parents[1] / 'toolhub'))
from history import save_run, save_task, export_document, read_data

def test_empty(tmp_path):
    assert read_data(tmp_path) == {'runs': [], 'tasks': [], 'documents': []}

def test_persistent_evidence(tmp_path):
    a = save_run(tmp_path,'java','T-1','java','sha',0,2.4,'batch')
    save_run(tmp_path,'react','T-1','typescript','sha2',1,8.2)
    save_task(tmp_path,'java','T-1','Title','review')
    save_task(tmp_path,'java','T-1','Title','done')
    export_document(tmp_path,'java','README.md','# Example')
    d=read_data(tmp_path)
    assert len(d['runs'])==2 and a in d['runs']
    assert d['tasks'][0]['status']=='done'
    assert d['documents'][0]['body']=='# Example'

def test_invalid_input(tmp_path):
    with pytest.raises(ValueError):
        save_task(tmp_path,'java','T-1','Title','unknown')
    with pytest.raises(ValueError):
        save_run(tmp_path,'../x','T-1','java','sha',0,2)
    with pytest.raises(ValueError):
        export_document(tmp_path,'java','README.md','x'*128001)
