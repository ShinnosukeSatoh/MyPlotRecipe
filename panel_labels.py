import string

_ROMAN_TABLE = [
    (1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'),
    (100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'),
    (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i'),
]


def _int_to_roman(n: int) -> str:
    out = ''
    for value, sym in _ROMAN_TABLE:
        while n >= value:
            out += sym
            n -= value
    return out


def _roman_to_int(s: str) -> int:
    """小文字ローマ数字を整数に。正規の表記でなければ ValueError。"""
    s = s.lower()
    if not s or any(ch not in 'ivxlcdm' for ch in s):
        raise ValueError(f'Not a roman numeral: {s!r}')
    vals = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000}
    total = 0
    for i, ch in enumerate(s):
        v = vals[ch]
        if i + 1 < len(s) and vals[s[i + 1]] > v:
            total -= v
        else:
            total += v
    if _int_to_roman(total) != s:   # 'iiii' や 'vx' などを弾く
        raise ValueError(f'Not a canonical roman numeral: {s!r}')
    return total


def _detect_style(begin: str) -> str:
    """
    開始文字から文字種を推定する。
      '1', '5', ...            -> 'arabic'
      'i', 'ii', 'iv', ...     -> 'roman'   ('I', 'II' なら 'ROMAN')
      'a'〜'z' の1文字(i以外) -> 'alpha'   ('A'〜'Z' なら 'ALPHA')
    1文字の 'v', 'x', 'c' などはアルファベット扱い。
    """
    if begin.isdigit():
        return 'arabic'
    if begin.lower() == 'i' or len(begin) > 1:
        _roman_to_int(begin)  # 不正なら ValueError
        return 'ROMAN' if begin.isupper() else 'roman'
    if begin in string.ascii_lowercase:
        return 'alpha'
    if begin in string.ascii_uppercase:
        return 'ALPHA'
    raise ValueError(f'Unsupported panel_beginwith: {begin!r}')


def make_panel_labels(begin='a', n=12, style=None):
    """
    パネル名のリストを自動生成する。各要素は左右に半角スペース付き(' a ')。

    begin : 開始文字。'a', 'b', 'A', 'i', 'ii', 'I', '1', '3' など。None なら 'a'。
    n     : 生成する個数(デフォルト12)。
    style : 文字種を明示したいとき。'alpha', 'ALPHA', 'roman', 'ROMAN', 'arabic'。
            None なら begin から自動判定(例: アルファベットの i から始めたいときは
            begin='i', style='alpha')。

    アルファベットで途中で 'z' を越えてしまう場合は ValueError。
    """
    if begin is None:
        begin = 'a'
    begin = str(begin)
    if style is None:
        style = _detect_style(begin)

    if style in ('alpha', 'ALPHA'):
        letters = string.ascii_lowercase if style == 'alpha' else string.ascii_uppercase
        if begin not in letters:
            raise ValueError(f'{begin!r} is not a valid start for style {style!r}')
        start = letters.index(begin)
        if start + n > len(letters):
            raise ValueError(
                f'Panel labels starting at {begin!r} run past '
                f'{letters[-1]!r} ({n} labels requested, '
                f'only {len(letters) - start} available).')
        labels = letters[start:start + n]

    elif style in ('roman', 'ROMAN'):
        start = _roman_to_int(begin)
        labels = [_int_to_roman(k) for k in range(start, start + n)]
        if style == 'ROMAN':
            labels = [s.upper() for s in labels]

    elif style == 'arabic':
        start = int(begin)
        labels = [str(k) for k in range(start, start + n)]

    else:
        raise ValueError(f'Unknown style: {style!r}')

    return [f' {s} ' for s in labels]
