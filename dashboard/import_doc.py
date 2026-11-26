"""Explicitly publish an approved Markdown document to the local dashboard."""
import argparse
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'toolhub'))
from history import export_document
from runner import project_path, STATE
p=argparse.ArgumentParser(); p.add_argument('project'); p.add_argument('name'); p.add_argument('file',type=Path); a=p.parse_args()
project_path(a.project)
export_document(STATE,a.project,a.name,a.file.read_text(encoding='utf-8'))
print('Document imported. Review for confidential data before sharing the dashboard.')
