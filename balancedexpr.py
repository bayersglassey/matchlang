import re
from string import ascii_uppercase
from typing import NamedTuple, List, Dict, Union, Literal, Optional


OPENERS = '({['
CLOSERS = ')}]'
_ESCAPED = re.escape(OPENERS) + re.escape(CLOSERS)
TOKEN_REGEX = re.compile(fr'[{_ESCAPED}A-Z]|.[^{_ESCAPED}A-Z]*')


class BalancedExpr(NamedTuple):
    kind: Literal['', 's', 'v', '(', '{', '[']
    data: Union[str, List['BalancedExpr']]

    def __str__(self):
        if self.kind == '':
            return ''.join(map(str, self.data))
        elif self.kind in 'sv':
            return self.data
        else:
            opener = self.kind
            closer = CLOSERS[OPENERS.index(opener)]
            middle = ''.join(map(str, self.data))
            return f'{opener}{middle}{closer}'

    @staticmethod
    def from_values(values: List['BalancedExpr']) -> 'BalancedExpr':
        return values[0] if len(values) == 1 else BalancedExpr('', values)

    def match(self, other: 'BalancedExpr') -> Optional[Dict[str, 'BalancedExpr']]:
        # NOTE: other must not contain variables, i.e. exprs with kind='v'!..
        bindings = {}
        if self._match(other, bindings):
            return {k: BalancedExpr.from_values(v)
                for k, v in bindings.items()}
        return None

    def _match(self, other: 'BalancedExpr', bindings: Dict[str, List['BalancedExpr']]) -> bool:
        print(f"MATCH: {self} {other}")

        # TODO: match vs find vs sub

        kind, data = self
        other_kind, other_data = other
        if kind == 's':
            # TODO: not sufficient if doing find (as opposed to fullmatch)!..
            return other_kind == 's' and data == other_data

        if kind == 'v':
            # TODO: variables are bound to *lists* of values, need to try
            # different possible matches...
            bindings[data] = other
            return True
        else:
            # TODO: if there are variables in data, need to try different
            # possible matches...
            # Also, we may need to split up strings!..
            # Hmmm so actually, it might be usesful to generate a string
            # like [v.data if v.kind == 's' else v.kind for v in data].
            # So for instance, for parse('add(1, 2), 3') we would get
            # 'add(, 3'.
            # So all the nested stuff inside the (...) disappears, and we
            # get a single-character '(' representation of it.
            # And all variables can be represented as '.*', if this string
            # is used as a regex...
            # NOTE: when two variables are adjacent, the second will always
            # be matched to the empty string, since the first one is greedy.
            # TODO: don't use a dict for bindings; use a singly-linked list
            # NOTE: based on "Regular Expression Matching Can Be Simple And
            # Fast" (https://swtch.com/~rsc/regexp/regexp1.html), let's
            # iterate over `other` instead of `self`.
            # So, no backtracking.
            # But we need to keep track of a FSA's state... and we must build
            # the FSA from `self` somehow.
            return all(x._match(y, bindings) is not None
                for x, y in zip(data, other_data))


class ParseError(Exception):
    pass


def parse(text: str, *, debug=False) -> BalancedExpr:
    stack = []
    values = []
    for token in TOKEN_REGEX.findall(text):
        if debug:
            print(f"TOKEN: {token!r}")
        if token in OPENERS:
            stack.append((token, values))
            values = []
        elif token in CLOSERS:
            if not stack:
                raise ParseError(f"Mismatch: ...{token}")
            old_token, old_values = stack.pop()
            if old_token != OPENERS[CLOSERS.index(token)]:
                raise ParseError(f"Mismatch: {old_token}...{token}")
            old_values.append(BalancedExpr(old_token, values))
            values = old_values
        elif token in ascii_uppercase:
            values.append(BalancedExpr('v', token))
        else:
            values.append(BalancedExpr('s', token))
    if stack:
        old_token, old_values = stack.pop()
        raise ParseError(f"Mismatch: {old_token}...")
    return BalancedExpr.from_values(values)
