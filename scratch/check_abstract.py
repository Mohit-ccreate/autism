import re

with open('final_overleaf/main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

m = re.search(r'\\begin\{abstract\}([\s\S]*?)\\end\{abstract\}', text)
if m:
    abstract_raw = m.group(1).strip()
    print('=== RAW ABSTRACT ===')
    print(abstract_raw)
    
    clean_lines = [line.split('%')[0] for line in abstract_raw.splitlines()]
    clean_text = ' '.join(clean_lines)
    
    with open('final_overleaf/numbers.tex', 'r', encoding='utf-8') as fn:
        num_text = fn.read()
    macros = dict(re.findall(r'\\def\\([a-zA-Z]+)\{([^}]+)\}', num_text))
    macros.update(dict(re.findall(r'\\newcommand\{\\([a-zA-Z]+)\}\{([^}]+)\}', num_text)))
    
    expanded = clean_text
    for k, v in macros.items():
        expanded = expanded.replace('\\' + k, v)
        
    expanded = re.sub(r'\$([^$]+)\$', r'\1', expanded)
    expanded = re.sub(r'\\[a-zA-Z]+', ' ', expanded)
    expanded = expanded.replace('{', ' ').replace('}', ' ')
    
    words = expanded.split()
    print('\n=== EXPANDED WORDS ===')
    print(f'Total words in abstract: {len(words)}')
    print('Words preview:', ' '.join(words[:25]), '...')
