import re
from string import ascii_uppercase
from typing import List, Dict, Union, Literal, Optional


OPENERS = '({['
CLOSERS = ')}]'
_ESCAPED = re.escape(OPENERS) + re.escape(CLOSERS)
TOKEN_REGEX = re.compile(fr'[{_ESCAPED}]|.[^{_ESCAPED}]*')


class BalancedExpr:

    def __init__(self, text: str, children: Dict[int, 'BalancedExpr']):
        self.text = text

        pattern = re.escape(text)
        for ascii_uppercase # TODO
        self.regex = re.compile(pattern)

        # The keys are all offsets within self.text of '(', '{', '['
        self.children = children

    def __str__(self):
        s = ''
        for i, c in enumerate(self.text):
            if c in OPENERS:
                opener = c
                closer = CLOSERS[OPENERS.index(opener)]
                middle = str(self.children[i])
                s = f'{s}{opener}{middle}{closer}'
            else:
                s += c
        return s

    def search(self, other: 'BalancedExpr'):
        """Search for self in other. Self may contain variables."""
        self_regex = re.compile()
        for i, c in enumerate(other.text):


class ParseError(Exception):
    pass


def parse(input_text: str, *, debug=False) -> BalancedExpr:
    """

        >>> expr = parse('x(y(1, 2), z(3, 4))', debug=True)
        TOKEN: 'x'
        TOKEN: '('
        TOKEN: 'y'
        TOKEN: '('
        TOKEN: '1, 2'
        TOKEN: ')'
        TOKEN: ', z'
        TOKEN: '('
        TOKEN: '3, 4'
        TOKEN: ')'
        TOKEN: ')'
        >>> expr.text
        'add('
        >>> list(expr.children)
        [3]
        >>> expr.children[3].text
        'add(, add('
        >>> list(expr.children[3].children)
        [3, 9]
        >>> print(expr)
        add(add(1, 2), add(3, 4))

    """
    stack = []
    text = ''
    children = {}
    for token in TOKEN_REGEX.findall(input_text):
        if debug:
            print(f"TOKEN: {token!r}")
        if token in OPENERS:
            stack.append((text + token, children))
            text = ''
            children = {}
        elif token in CLOSERS:
            if not stack:
                raise ParseError(f"Mismatch: ...{token}")
            old_text, old_children = stack.pop()
            old_token = old_text[-1]
            if old_token != OPENERS[CLOSERS.index(token)]:
                raise ParseError(f"Mismatch: {old_token}...{token}")
            old_children[len(old_text) - 1] = BalancedExpr(text, children)
            text = old_text
            children = old_children
        else:
            text += token
    if stack:
        old_text, old_children = stack.pop()
        old_token = old_text[-1]
        raise ParseError(f"Mismatch: {old_token}...")
    return BalancedExpr(text, children)
