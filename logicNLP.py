import random
import re
import os
from bisect import bisect_left, bisect_right

SENTENCE_PATTERN = None
ENDING_PATTERN = None

DEFAULT_SENTENCE_ENDINGS = [
    # Western (Latin, Cyrillic)
    '.', '?', '!', '…', '‥',
    
    # CJK (Chinese, Japanese, Korean)
    '。', '｡', '！', '？', '．',
    
    # Arabic & Persian
    '؟',     # Arabic question mark
    '۔',     # Urdu full stop
    
    # South Asian
    '।',     # Devanagari danda (Hindi, Sanskrit, Nepali, Marathi)
    '॥',     # Devanagari double danda
    
    # Southeast Asian
    '။',     # Burmese full stop
    '។',     # Khmer sign khan
    '៕',     # Khmer sign bariyoosan
    '๚',     # Thai paiyan noi (sentence delimiter)
    '።',     # Ethiopic full stop
    '፧',     # Ethiopic question mark
    '፨',     # Ethiopic paragraph separator
    
    # Middle Eastern
    '։',     # Armenian full stop
    '՞',     # Armenian question mark
    
    # East Asian
    '᠃',     # Mongolian full stop
    '᠉',     # Mongolian manchu full stop
    '།',     # Tibetan shad (full stop)
    '༎',     # Tibetan nyis shad (double shad)
    
    # Other
    '჻',     # Georgian paragraph separator
    '|'      # Special delimiter (custom)
]

SENTENCE_ENDINGS = list(DEFAULT_SENTENCE_ENDINGS)

DEFAULT_ABBREVIATIONS = [
    'Mr.', 'Mrs.', 'Ms.', 'Dr.', 'Jr.', 'Sr.', 'St.', 'Prof.', 'No.',
    'e.g.', 'i.e.', 'etc.', 'vs.', 'Inc.', 'Ltd.', 'Co.',
    'т.д.', 'т.п.', 'т.е.', 'т.к.', 'напр.', 'прим.', 'н.э.',
    'р.', 'о.', 'с.', 'м.', 'см.', 'млн.', 'млрд.', 'грн.', 'коп.', 'кв.', 'дол.', 'г.', 'ул.', 'д.', 'стр.',
    'z.B.', 'u.a.', 'u.U.', 'd.h.', 'bzw.', 'sog.', 'ca.', 'Nr.', 'usw.', 'v.a.',
    'M.', 'Mme.', 'Mlle.', 'av.', 'env.', 'p.ex.', 'cf.',
    'Sra.', 'Srta.', 'Dra.', 'EE.UU.', 'p.ej.', 'aprox.', 'núm.', 'Ud.', 'Uds.',
    'al.', 'viz.', 'ibid.', 'op.', 'loc.', 'cit.',
    'cm.', 'kg.', 'mm.', 'mL.', 'p.m.', 'a.m.'
]

SKIP_ABBREVIATIONS = list(DEFAULT_ABBREVIATIONS)

def split_sentences(text, isUsingExtraAbbr):
    """
    Splits text into sentences, respecting abbreviations.
    
    Three categories of abbreviations:
    1. Titles (Mr., Mrs., Dr., Prof.) - NEVER end a sentence
    2. Multi-period (z.B., EE.UU., т.д.) - end sentence if followed by capital letter
    3. Single-period (etc., e.g.) - end sentence if followed by capital letter
    
    Args:
        text: Input text to split
        isUsingExtraAbbr: If True, use abbreviations list to avoid splitting on them
        
    Returns:
        List of sentences
    """
    if not any(ending in text for ending in SENTENCE_ENDINGS):
        return []
    
    # Titles that NEVER end a sentence (always followed by a name)
    # Also includes academic degrees that are typically part of a person's name
    TITLE_ABBRS = {
        'Mr.', 'Mrs.', 'Ms.', 'Dr.', 'Jr.', 'Sr.', 'Prof.', 'St.', 'M.', 'Mme.', 'Mlle.', 
        'Sra.', 'Srta.', 'Dra.', 'Gen.', 'Col.', 'Capt.', 'Lt.', 'Sgt.', 'Rev.', 'Hon.',
        'Gov.', 'Sen.', 'Rep.', 'Esq.', 'Atty.',
        # Academic degrees
        'M.D.', 'Ph.D.', 'B.A.', 'M.A.', 'B.S.', 'M.S.', 'J.D.', 'LL.B.', 'M.B.A.', 
        'D.D.S.', 'D.V.M.', 'R.N.',
        # Italian
        'Sig.', 'Sig.ra', 'Dott.', 'Dott.ssa', 'Ing.', 'Avv.', 'Geom.', 'Rag.', 'Arch.',
        # Portuguese
        'Eng.', 'Arq.', 'Adv.', 'Profa.',
        # Polish
        'Pan', 'Pani', 'Mgr.', 'Inż.', 'Doc.', 'Hab.', 'Lic.', 'Techn.'
    }
    
    working_text = text
    placeholder_map = {}  # placeholder -> (abbr, is_sentence_end)

    # Protect chains of initials (e.g., J.R.R., A.B.) from being split.
    initials_counter = 0
    initials_pattern = re.compile(r'(?<!\w)(?:[A-ZА-ЯІЇЄҐ]\.\s*){2,}')
    initials_matches = list(initials_pattern.finditer(working_text))
    for match in reversed(initials_matches):
        placeholder = f'\x01I{initials_counter:03d}\x02'
        placeholder_map[placeholder] = (match.group(0), False)
        working_text = working_text[:match.start()] + placeholder + working_text[match.end():]
        initials_counter += 1
    
    if isUsingExtraAbbr:
        sorted_abbrs = sorted(SKIP_ABBREVIATIONS, key=len, reverse=True)
        
        # Replace titles first (they never end sentences)
        for i, abbr in enumerate(sorted_abbrs):
            if abbr in TITLE_ABBRS and abbr in working_text:
                placeholder = f'\x01T{i:03d}\x02'
                placeholder_map[placeholder] = (abbr, False)  # Never ends sentence
                working_text = working_text.replace(abbr, placeholder)
        
        # For multi-period abbreviations, we need to check context
        # Find each occurrence and determine if it ends a sentence
        for i, abbr in enumerate(sorted_abbrs):
            if abbr.count('.') > 1 and abbr not in TITLE_ABBRS:
                # Find all occurrences
                start = 0
                while True:
                    pos = working_text.find(abbr, start)
                    if pos == -1:
                        break
                    
                    # Check what follows this abbreviation
                    after_pos = pos + len(abbr)
                    # Skip whitespace
                    while after_pos < len(working_text) and working_text[after_pos] in ' \t':
                        after_pos += 1
                    
                    is_sentence_end = False
                    if after_pos >= len(working_text):
                        # End of text
                        is_sentence_end = True
                    elif working_text[after_pos].isupper():
                        # Followed by capital letter - sentence ends here
                        is_sentence_end = True
                    # else: followed by lowercase - abbreviation in middle of sentence
                    
                    # Create unique placeholder for this occurrence
                    placeholder = f'\x01M{i:03d}_{pos:04d}\x02'
                    placeholder_map[placeholder] = (abbr, is_sentence_end)
                    
                    # Replace this specific occurrence
                    working_text = working_text[:pos] + placeholder + working_text[pos+len(abbr):]
                    start = pos + len(placeholder)
    
    # Build single-period abbreviation set (excluding titles)
    single_abbr_set = set()
    if isUsingExtraAbbr:
        for abbr in SKIP_ABBREVIATIONS:
            if abbr.count('.') == 1 and abbr not in TITLE_ABBRS:
                single_abbr_set.add(abbr)
    
    max_abbr_len = max(len(a) for a in single_abbr_set) if single_abbr_set else 0
    
    sentences = []
    current_start = 0
    i = 0
    
    while i < len(working_text):
        char = working_text[i]
        
        # Check for placeholder that ends sentence
        if char == '\x01':
            # Find the end of placeholder
            end = working_text.find('\x02', i)
            if end != -1:
                placeholder = working_text[i:end+1]
                if placeholder in placeholder_map:
                    abbr, is_sentence_end = placeholder_map[placeholder]
                    if is_sentence_end:
                        # This abbreviation ends a sentence
                        sentence = working_text[current_start:end+1].strip()
                        if sentence:
                            sentences.append(sentence)
                        current_start = end + 1
                        # Skip whitespace after
                        while current_start < len(working_text) and working_text[current_start] in ' \t':
                            current_start += 1
                i = end + 1
                continue
        
        if char in SENTENCE_ENDINGS:
            end_pos = i + 1
            while end_pos < len(working_text) and working_text[end_pos] in SENTENCE_ENDINGS:
                end_pos += 1
            
            # Check if this is part of a single-period abbreviation in mid-sentence
            is_abbreviation_mid_sentence = False
            
            if isUsingExtraAbbr and char == '.':
                check_start = max(0, i + 1 - max_abbr_len)
                potential = working_text[check_start:i+1]
                
                for abbr in single_abbr_set:
                    if potential.endswith(abbr):
                        abbr_start = i + 1 - len(abbr)
                        if abbr_start == 0 or not working_text[abbr_start - 1].isalnum():
                            next_char_pos = end_pos
                            while next_char_pos < len(working_text) and working_text[next_char_pos] in ' \t':
                                next_char_pos += 1
                            
                            if next_char_pos < len(working_text):
                                next_char = working_text[next_char_pos]
                                if not next_char.isupper():
                                    is_abbreviation_mid_sentence = True
                            break
            
            if not is_abbreviation_mid_sentence:
                sentence = working_text[current_start:end_pos].strip()
                if sentence:
                    sentences.append(sentence)
                current_start = end_pos
            
            i = end_pos
        else:
            i += 1
    
    # Handle remaining text
    remaining = working_text[current_start:].strip()
    if remaining:
        if not any(c in remaining for c in SENTENCE_ENDINGS):
            remaining += '.'
        sentences.append(remaining)
    
    # Restore placeholders
    result = []
    for sentence in sentences:
        for placeholder, (abbr, _) in placeholder_map.items():
            sentence = sentence.replace(placeholder, abbr)
        if sentence.strip():
            result.append(sentence.strip())
    
    return result

def mixing_symbols_global(text, K, space=False):
    """
        Mixes symbols in the given text by swapping random pairs of characters.

        Args:
            text (str): The input text to be modified.
            K (int): The number of symbol mixings to perform.
            space (bool, optional): Flag indicating whether to allow swapping spaces. Defaults to False.

        Returns:
            str: The modified text with symbols mixed.

        Example:
            text = "Hello, World!"
            mixed_text = mixing_symbols_global(text, 5)
            print(mixed_text)
            leHlo, Wlord!

        """
    text = list(text)

    for i in range(K):
        while True:
            x1, x2 = (random.randint(0, len(text) - 1), random.randint(0, len(text) - 1))
            if space:
                break
            if text[x1] != " " and text[x2] != " ":
                break

        text[x1], text[x2] = text[x2], text[x1]
    return ''.join(text)


def mixing_words_global(text, K):
    """
    Mixes the words in the given text by swapping random pairs of words.

    Args:
        text (str): The input text to be modified.
        K (int): The number of word mixings to perform.

    Returns:
        str: The modified text with words mixed.

    Example:
        text = "Hello, world! This is a sample text."
        mixed_text = mixing_words_global(text, 3)
        print(mixed_text)
        world Hello This a is sample text

    """
    text = text.split(" ")

    swap_indices = ((random.randint(0, len(text) - 1), random.randint(0, len(text) - 1)) for _ in range(K))
    for x1, x2 in swap_indices:
        text[x1], text[x2] = text[x2], text[x1]
    return ' '.join(text)


def mixing_strings_global(text, K, isUsingExtraAbbr):
    """
    Mixes substrings in the given text by swapping random pairs of substrings separated by periods.

    Args:
        text (str): The input text to be modified.
        K (int): The number of substring mixings to perform.

    Returns:
        str: The modified text with substrings mixed.

    Example:
        text = "Hello. World. This. Is. A. Test."
        mixed_text = mixing_strings_global(text, 3)
        print(mixed_text)
        This. World. Hello. Is. A. Test.

    """
    text = split_sentences(text, isUsingExtraAbbr)
    text_length = len(text)
    if text_length == 0:
        return ""
    swap_indices = ((random.randint(0, text_length-1), random.randint(0, text_length - 1)) for _ in range(K))
    for x1, x2 in swap_indices:
        text[x1], text[x2] = text[x2], text[x1]

    return ' '.join(text)


"""
Далі ф-ції для 2-локального перемішування
"""

def lok2_mix_symbols_within_words(text, K, WIN, KROK):
    """
    Shuffles symbols within each word independently.
    
    OPTIMIZED: Uses list comprehension and avoids repeated conversions.
    """
    words = text.split(" ")
    
    for i, word in enumerate(words):
        if len(word) > 1:
            word_chars = list(word)
            word_len = len(word_chars)
            # Perform K swaps
            for _ in range(K):
                x1 = random.randint(0, word_len - 1)
                x2 = random.randint(0, word_len - 1)
                word_chars[x1], word_chars[x2] = word_chars[x2], word_chars[x1]
            words[i] = ''.join(word_chars)
    
    return ' '.join(words)


def lok2_mix_words_within_sentences(text, K, WIN, KROK, isUsingExtraAbbr):
    """
    Shuffles words within each sentence independently.
    
    OPTIMIZED: Avoids repeated list/string conversions.
    """
    sentences = split_sentences(text, isUsingExtraAbbr)
    if not sentences:
        return ""
    
    result = []
    for sentence in sentences:
        words = sentence.split(' ')
        word_count = len(words)
        
        if word_count > 1:
            for _ in range(K):
                x1 = random.randint(0, word_count - 1)
                x2 = random.randint(0, word_count - 1)
                words[x1], words[x2] = words[x2], words[x1]
        
        result.append(' '.join(words))
    
    return ' '.join(result)


"""
Далі ф-ції для 1-локального пермішування
"""


def lok1_mix_symbols_in_words(text, K, WIN, KROK):
    """
    Local symbol shuffling within a sliding window.
    
    FULLY OPTIMIZED: Pre-filters non-space indices, uses random.sample for O(1) selection.
    """
    chars = list(text)
    text_len = len(chars)
    
    if text_len < 2:
        return text
    
    # Pre-compute all non-space character indices (one-time cost)
    non_space_indices = [i for i, c in enumerate(chars) if c not in ' \t\n']
    
    if len(non_space_indices) < 2:
        return text
    
    for i in range(0, text_len, KROK):
        # Calculate window bounds
        win_start = max(0, i - WIN)
        win_end = min(text_len, i + WIN)

        left = bisect_left(non_space_indices, win_start)
        right = bisect_right(non_space_indices, win_end - 1)
        count = right - left

        if count < 2:
            continue

        # Perform K swaps within this window using index range, no per-window list copy
        for _ in range(K):
            r1 = random.randint(left, right - 1)
            r2 = random.randint(left, right - 1)
            if r1 == r2:
                continue
            idx1 = non_space_indices[r1]
            idx2 = non_space_indices[r2]
            chars[idx1], chars[idx2] = chars[idx2], chars[idx1]
    
    return ''.join(chars)


def lok1_mix_words_in_sentences(text, K, WIN, KROK):
    """
    Local word shuffling within a sliding window.
    
    OPTIMIZED: Uses generator expressions and pre-computed bounds.
    """
    words = text.split(" ")
    word_count = len(words)
    
    if word_count < 2:
        return text
    
    # Pre-compute indices of non-period words for faster selection
    non_period_indices = [i for i, w in enumerate(words) if w != "."]
    
    for i in range(0, word_count, KROK):
        win_start = max(0, i - WIN)
        win_end = min(word_count, i + WIN)
        
        left = bisect_left(non_period_indices, win_start)
        right = bisect_right(non_period_indices, win_end - 1)
        count = right - left

        if count < 2:
            continue

        for _ in range(K):
            r1 = random.randint(left, right - 1)
            r2 = random.randint(left, right - 1)
            if r1 == r2:
                continue
            x1 = non_period_indices[r1]
            x2 = non_period_indices[r2]
            words[x1], words[x2] = words[x2], words[x1]
    
    return ' '.join(words)


def lok1_mix_sentences_in_text(text, K, WIN, KROK, isUsingExtraAbbr):
    """
    Local sentence shuffling within a sliding window.
    
    OPTIMIZED: Uses pre-computed bounds and direct indexing.
    """
    sentences = split_sentences(text, isUsingExtraAbbr)
    if not sentences:
        return ""
    
    sent_count = len(sentences)
    if sent_count < 2:
        return ' '.join(sentences)
    
    for i in range(0, sent_count, KROK):
        win_start = max(0, i - WIN)
        win_end = min(sent_count, i + WIN)
        
        if win_end - win_start < 2:
            continue
        
        for _ in range(K):
            x1 = random.randint(win_start, win_end - 1)
            x2 = random.randint(win_start, win_end - 1)
            sentences[x1], sentences[x2] = sentences[x2], sentences[x1]
    
    return ' '.join(sentences)

def load_list_from_file(file_path):
    items = []
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and line not in items:
                    items.append(line)
    return items

def init_sentence_pattern():
    """
    Initializes sentence splitting patterns from config files.
    Called once at startup to load abbreviations and endings.
    """
    global SKIP_ABBREVIATIONS
    global SENTENCE_ENDINGS

    # Get the directory of this module
    module_dir = os.path.dirname(os.path.abspath(__file__))
    abbreviations_file = os.path.join(module_dir, 'abbreviations.txt')
    endings_file = os.path.join(module_dir, 'endings.txt')

    extra_abbreviations = load_list_from_file(abbreviations_file)
    extra_endings = load_list_from_file(endings_file)

    # Merge defaults with file-loaded values (remove duplicates)
    SKIP_ABBREVIATIONS = list(dict.fromkeys(DEFAULT_ABBREVIATIONS + extra_abbreviations))
    SENTENCE_ENDINGS = list(dict.fromkeys(DEFAULT_SENTENCE_ENDINGS + extra_endings))

    ending_chars = ''.join(re.escape(c) for c in SENTENCE_ENDINGS)
    ending_pattern = f"[{ending_chars}]+|\\n{{2,}}"

    pattern = re.compile(rf"""
        (.*?                    
        (?:{ending_pattern}))
        (?=\s|$|\w|[^\x00-\x7F])
    """, re.VERBOSE | re.DOTALL)

    global SENTENCE_PATTERN
    SENTENCE_PATTERN = pattern

    global ENDING_PATTERN
    ENDING_PATTERN = re.compile(f"[{ending_chars}]+$")
    pass

if __name__ == "__main__":
    pass
