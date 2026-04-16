import re
def clean_address(raw_input):
    text = raw_input.lower().strip()
    text = text.replace(',', ' ').replace('.', ' ').replace(';', ' ')

    replacement = {
        r'\bг\b': '',
        r'\bгород\b': '',
        r'\bул\b': '',
        r'\bулица\b': '',
        r'\bд\b': '',
        r'\bдом\b': '',
        r'\bобл\b': '',
        r'\bобласть': ''
    }

    for pattern, replacement in replacement.items():
        text = re.sub(pattern, replacement, text)

    tokens = [t.strip() for t in text.split() if t.strip()]

    parsed = {
        'city': '',
        'street': '',
        'house': ''
    }

    if len(tokens) == 1:
         parsed['city'] == tokens[0]
    elif len(tokens) == 2:
        parsed['city'] == tokens[0]
        parsed['street'] = tokens[1]
    elif len(tokens) >=3:
        parsed['city'] == tokens[0]
        parsed['house'] = tokens[-1]
        parsed['street'] = " ".join(tokens[1:-1])

    return parsed