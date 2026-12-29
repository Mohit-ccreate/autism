import json
import pandas as pd
import numpy as np
import re

# B.1: Compare table_threshold_sweep.tex vs current Table 2
print('=== B.1: Threshold Sweep Investigation ===')
try:
    with open('table_threshold_sweep.tex', 'r') as f:
        print('Original table_threshold_sweep.tex:\n', f.read())
except Exception as e:
    print('Could not read table_threshold_sweep.tex:', e)

# B.2: Compare reviewed Table V
print('\n=== B.2: Reviewed Table V ===')
try:
    with open('table_questionnaire_audit.tex', 'r') as f:
        print('Original table_questionnaire_audit.tex:\n', f.read())
except Exception as e:
    print('Could not read table_questionnaire_audit.tex:', e)

# B.3: Check benchmark_leaderboard.json and paper_facts.json for models
print('\n=== B.3: Model Leaderboard Investigation ===')
try:
    with open('results/benchmark_leaderboard.json', 'r') as f:
        lb = json.load(f)
        for m, v in lb.items():
            print(f'Leaderboard: {m} -> {v}')
except Exception as e:
    print('Could not read benchmark_leaderboard.json:', e)

# Also check site_analysis.json
try:
    with open('results/site_analysis.json', 'r') as f:
        sa = json.load(f)
        if 'models' in sa:
            for m, v in sa['models'].items():
                print(f'site_analysis model: {m} -> {v}')
        elif 'model_comparison' in sa:
            for m, v in sa['model_comparison'].items():
                print(f'site_analysis model_comparison: {m} -> {v}')
except Exception as e:
    pass

# B.4: Meta-audit publication year
print('\n=== B.4: Meta-audit years ===')
try:
    lit = pd.read_csv('docs/literature_audit.csv')
    print('Years in literature_audit.csv:')
    print('Min year:', lit['year'].min(), 'Max year:', lit['year'].max())
    print('Year counts:\n', lit['year'].value_counts().sort_index())
except Exception as e:
    print('literature_audit.csv error:', e)

# A.1: Conformal code check
print('\n=== A.1: Conformal Calibration Protocol ===')
try:
    with open('scripts/run_revision_uncertainty_protocol.py', 'r') as f:
        ucode = f.read()
    # Find calibration set construction
    for line in ucode.splitlines():
        if 'cal' in line.lower() and ('split' in line.lower() or 'loso' in line.lower() or 'len' in line.lower() or 'train' in line.lower()):
            print(' ', line.strip())
except Exception as e:
    print('run_revision_uncertainty_protocol.py error:', e)
