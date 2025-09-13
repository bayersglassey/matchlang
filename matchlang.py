import re
import sys
import string


VAR_DECL_REGEX = re.compile(r'([A-Z]):(.*)')
RULE_REGEX = re.compile(r'(.*)->(.*)')


# We can't use 'P' as a variable, because named groups use (?P<name>...)
# syntax, and if we expand that 'P' as if it were variable, we'd end up
# with broken regexes...
BAD_VAR = 'P'
VARS = string.ascii_uppercase.replace(BAD_VAR, '')


class ParseError(Exception):
    pass


def parse(lines, filename, show_debug=None):
    rules = []
    var_pats = {}
    default_var_pat = r'[^()]*'
    for i, line in enumerate(lines, 1):
        try:
            line = line.strip()
            if not line or line.startswith('#'): continue
            if match := RULE_REGEX.fullmatch(line):
                pat, result = match.groups()
                if pat.count('(') != pat.count(')') or result.count('(') != result.count(')'):
                    raise ParseError("Unbalanced parentheses")
                if BAD_VAR in pat:
                    raise ParseError(f"Used the forbidden variable name, {BAD_VAR}")
                pat = pat.strip()
                result = result.strip()
                if show_debug == 'text':
                    print(f"{pat} -> {result}")
                pat = re.escape(pat)
                for var in VARS:
                    var_pat = var_pats.get(var, default_var_pat)
                    var_marker = f'!{var}'
                    pat = pat.replace(var, var_marker) # unique thing, not found in our replacement for initial match
                    pat = pat.replace(var_marker, f'(?P<{var}>{var_pat})', 1) # initial match
                    pat = pat.replace(var_marker, f'(?P={var})') # backreferences
                    result = result.replace(var, f'\\g<{var}>')
                try:
                    regex = re.compile(pat)
                except Exception as ex:
                    raise ParseError(f"Compiling regex from {pat}: {ex}")
                if show_debug == 'regex':
                    print(f"{regex.pattern} -> {result}")
                rules.append((regex, result))
            elif match := VAR_DECL_REGEX.fullmatch(line):
                var, pat = match.groups()
                pat = pat.strip()
                if show_debug:
                    print(f"{var}: {pat}")
                var_pats[var] = pat
            else:
                raise ParseError("line doesn't look like a variable declaration or a rule")
        except Exception as ex:
            print(f"In {filename} on line {i}: {line}")
            print(f"ERROR: {ex}")
            sys.exit(1)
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
    show_debug = None
    interactive = False
    initial_state = 'main()'
    args = iter(sys.argv[1:])
    files = []
    for arg in args:
        if arg == '-d':
            debug = True
        elif arg == '-p':
            show_debug = 'text'
        elif arg == '-P':
            show_debug = 'regex'
        elif arg == '-s':
            initial_state = next(args)
        elif arg == '-c':
            files.append(('<text>', next(args).splitlines()))
        elif arg == '-i':
            interactive = True
        elif arg == '-':
            files.append(('<stdin>', sys.stdin))
        elif arg.startswith('-'):
            if arg not in ('-h', '--help'):
                print(f"ERROR: Unrecognized option: {arg}")
                print()
            print('\n'.join((
                "Usage: matchlang [OPTION|FILENAME ...]",
                "Each file should contain a program, i.e. a set of rules.",
                "See lib/* for examples.",
                "The rules from all indicated files are read, and then repeatedly applied to",
                "the initial state, which is a string defaulting to 'main()', or set with",
                "the -s option.",
                "",
                "Options:",
                " -p         Parse & print rules, then exit",
                " -P         Parse & print rules (as raw regexes), then exit",
                " -s  STATE  Set initial state",
                " -c  PROG   A program's text, as opposed to a filename",
                " -i         Interactive mode, i.e. REPL",
                " -d         Debug mode (shows state changes when rules are applied)",
                " -h|--help  Print this message, then exit",
            )))
            return
        else:
            files.append((arg, open(arg, 'r')))

    rules = []
    for filename, file in files:
        rules += parse(file, filename, show_debug=show_debug)

    if show_debug:
        return

    if interactive:
        raise Exception("REPL not implemented yet...")

    print(run(rules, initial_state, debug=debug))


if __name__ == '__main__':
    main()
