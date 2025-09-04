import re
import sys
import string


RULE_REGEX = re.compile(r'(.*)->(.*)')


def parse(lines):
    rules = []
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith('#'): continue
        match = RULE_REGEX.fullmatch(line)
        if not match: raise Exception(f"Syntax error on line {i}: {line}")
        pat, result = match.groups()
        if '(' not in pat: raise Exception(f"Pattern without parentheses on line {i}: {line}")
        if pat.count('(') != pat.count(')') or result.count('(') != result.count(')'):
            raise Exception(f"Unbalanced parentheses on line {i}: {line}")
        pat = pat.strip()
        result = result.strip()
        pat = re.escape(pat)
        for letter in string.ascii_uppercase:
            pat = pat.replace(letter, f'(?P<{letter}>[^()]*)')
            result = result.replace(letter, f'\\g<{letter}>')
        try:
            rules.append((re.compile(pat), result))
        except Exception as ex:
            print(f"Error parsing line {i}: {line}")
            raise
    return rules


def run(rules, state='main()', debug=False):
    while True:
        if debug:
            print(f"DEBUG: {state}")
        for pat, result in rules:
            old_state = state
            state = pat.sub(result, state, 1)
            if state != old_state:
                # rule matched, apply all rules again
                break
        else:
            # no rule matched, program's done
            return state


def main():
    debug = False
    parse_only = False
    initial_state = 'main()'
    args = iter(sys.argv[1:])
    for arg in args:
        if arg == '-d':
            debug = True
        elif arg == '-P':
            parse_only = True
        elif arg == '-i':
            initial_state = next(args)
        else:
            if arg not in ('-h', '--help'):
                print(f"Unrecognized option: {arg}")
            print('\n'.join((
                "Pass a program on stdin.",
                "Options:",
                " -P         Parse & print rules, then exit",
                " -i  STATE  Set initial state",
                " -d         Debug mode",
                " -h|--help  Print this message, then exit",
            )))
            return
    rules = parse(sys.stdin)
    if parse_only:
        for pat, result in rules:
            print(f"{pat.pattern} -> {result}")
        return
    print(run(rules, initial_state, debug=debug))


if __name__ == '__main__':
    main()
