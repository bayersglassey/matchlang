# MATCH LANG

A declarative programming language based on repeated pattern matching.

See also:
* https://en.wikipedia.org/wiki/Markov_algorithm


## Language Basics

It's quite simple: a program is just a series of pattern matching rules, of the
form `PATTERN -> REPLACEMENT`.

The PATTERN consists of any sequence of characters; uppercase letters are
VARIABLEs, and each VARIABLE may appear at most once in the PATTERN, and any
number of times (including zero) in the REPLACEMENT.

The program's state during execution is a string, and the program's rules are
applied to it one after another until one matches; iteration over the rules is
reset each time there is a match.
That is, when a rule matches, it prevents rules below it from matching.

Variables match the regex `[^()]*`, that is, any sequence of characters other
than parentheses.
This lets us construct data structures and simulate function calls, as we will
see below.

By default, the initial state is the string "main()", but you can set the initial
state when you run the interpreter.

Look at the examples below, it'll make more sense.


### Examples

Here's a simple example program, consisting of a single rule, which will
immediately match the initial state:

```
main() -> "hello, world"
```

The program's output will therefore be:
```
"hello, world"
```

The quotation marks have no special meaning.
No characters in the state have any special meaning, apart from parentheses.

Here's a slightly fancier program, which... extracts "l"s from things which look
like quoted strings:

```
main() -> "hello, world"
"XlY" -> "XY" l
```

...let's see its output, with debug mode `-d` turned on, so we can see the
state changing with each successful rule application:

```
$ python matchlang.py - -d
main() -> "hello, world"
"XlY" -> "XY" l
DEBUG: main()
DEBUG: "hello, world"
DEBUG: "hello, word" l
DEBUG: "helo, word" l l
DEBUG: "heo, word" l l l
"heo, word" l l l
```

...wheee! This should make it clear that there is no special "syntax" for
quotation marks, or anything else, unless we define that syntax using rules.

A final thing to note is that parentheses must be balanced, and variables don't
match parentheses. They match sequences of non-parenthesis characters.
This allows us to build tree structures in the state, and avoid our regexes
clobbering them by accident.

For instance, let's apply the rule `dX -> y` to the initial state `doo (dee) daa`:

```
$ python matchlang.py -d -c 'dX -> y' -s 'doo (dee) daa'
DEBUG: doo (dee) daa
DEBUG: y(dee) daa
DEBUG: y(y) daa
DEBUG: y(y) y
y(y) y
```

The doos and dees and daas were destroyed, but the parentheses stayed intact!
However, we are free to *explicitly* match against parentheses, which allows
us to simulate "function calls".
For instance, let's add the rule that `y(X) -> quack`:

```
$ python matchlang.py -d -c 'dX -> y' -c 'y(X) -> quack' -s 'doo (dee) daa'
DEBUG: doo (dee) daa
DEBUG: y(dee) daa
DEBUG: y(y) daa
DEBUG: y(y) y
DEBUG: quack y    <=== Our rule explicitly said to get rid of the parentheses!
quack y
```


## Advanced Language Features

There aren't very many, that's for sure.

But there are variable declarations!
By default, variables use the regex pattern `[^()]*`.
That is, any sequence of characters not containing parentheses.

However, a program can include lines of the form `LETTER: PATTERN`, which
declare that the indicated one-letter variable should use the indicated regex
pattern.

For example, this string reversal algorithm wouldn't work if C's pattern was
left as `[^()]*`:

```
# The variable C matches a single character:
C: [a-z]

# Move characters one at a time from the end of the string to the front:
reverse(XC) -> Creverse(X)
reverse() ->
```

Here's what that algorithm looks like in action:

```
reverse(hello)
oreverse(hell)
olreverse(hel)
ollreverse(he)
ollereverse(h)
ollehreverse()
olleh
```


## Advanced Examples

Addition with binary numbers!
(see [lib/binmath.txt](lib/binmath.txt))

```
$ python matchlang.py lib/binmath.txt -s "((0b110 + 0b111100) + 0b1010)" -d
DEBUG: ((0b110 + 0b111100) + 0b1010)
DEBUG: ((0b11 + 0b11110)0 + 0b1010)
DEBUG: ((0b1 + 0b1111)10 + 0b1010)
DEBUG: (((0b + 0b1) + 0b111)010 + 0b1010)
DEBUG: ((0b1 + 0b111)010 + 0b1010)
DEBUG: (((0b + 0b1) + 0b11)0010 + 0b1010)
DEBUG: ((0b1 + 0b11)0010 + 0b1010)
DEBUG: (((0b + 0b1) + 0b1)00010 + 0b1010)
DEBUG: ((0b1 + 0b1)00010 + 0b1010)
DEBUG: (((0b + 0b1) + 0b)000010 + 0b1010)
DEBUG: ((0b1 + 0b)000010 + 0b1010)
DEBUG: (0b1000010 + 0b1010)
DEBUG: (0b100001 + 0b101)0
DEBUG: ((0b10000 + 0b1) + 0b10)00
DEBUG: ((0b1000 + 0b)1 + 0b10)00
DEBUG: (0b10001 + 0b10)00
DEBUG: (0b1000 + 0b1)100
DEBUG: (0b100 + 0b)1100
DEBUG: 0b1001100
0b1001100
```

Convert between binary and hexidecimal!
(see [lib/hex.txt](lib/hex.txt))

```
$ python matchlang.py lib/* -s 'hex((bin(0xcafe) + bin(0x10)))' -d
DEBUG: hex((bin(0xcafe) + bin(0x10)))
DEBUG: hex((bin(0xcafe) + bin(0x1)0000))
DEBUG: hex((bin(0xcafe) + bin(0x)00010000))
DEBUG: hex((bin(0xcaf)1110 + bin(0x)00010000))
DEBUG: hex((bin(0xca)11111110 + bin(0x)00010000))
DEBUG: hex((bin(0xc)101011111110 + bin(0x)00010000))
DEBUG: hex((bin(0x)1100101011111110 + bin(0x)00010000))
DEBUG: hex((0b1100101011111110 + bin(0x)00010000))
DEBUG: hex((0b1100101011111110 + 0b00010000))
DEBUG: hex((0b110010101111111 + 0b0001000)0)
DEBUG: hex((0b11001010111111 + 0b000100)10)
DEBUG: hex((0b1100101011111 + 0b00010)110)
DEBUG: hex((0b110010101111 + 0b0001)1110)
DEBUG: hex(((0b11001010111 + 0b1) + 0b000)01110)
DEBUG: hex((((0b1100101011 + 0b1) + 0b)0 + 0b000)01110)
DEBUG: hex(((((0b110010101 + 0b1) + 0b)0 + 0b)0 + 0b000)01110)
DEBUG: hex((((((0b11001010 + 0b1) + 0b)0 + 0b)0 + 0b)0 + 0b000)01110)
DEBUG: hex((((((0b1100101 + 0b)1 + 0b)0 + 0b)0 + 0b)0 + 0b000)01110)
DEBUG: hex(((((0b11001011 + 0b)0 + 0b)0 + 0b)0 + 0b000)01110)
DEBUG: hex((((0b110010110 + 0b)0 + 0b)0 + 0b000)01110)
DEBUG: hex(((0b1100101100 + 0b)0 + 0b000)01110)
DEBUG: hex((0b11001011000 + 0b000)01110)
DEBUG: hex((0b1100101100 + 0b00)001110)
DEBUG: hex((0b110010110 + 0b0)0001110)
DEBUG: hex((0b11001011 + 0b)00001110)
DEBUG: hex(0b1100101100001110)
DEBUG: hex(0b110010110000)e
DEBUG: hex(0b11001011)0e
DEBUG: hex(0b1100)b0e
DEBUG: hex(0b)0b0e
DEBUG: 0x0b0e
0x0b0e
```

String operations!
(see [lib/strings.txt](lib/strings.txt))

```
$ python matchlang.py lib/strings.txt -s 'double(reverse("hello world"))' -d
DEBUG: double(reverse("hello world"))
DEBUG: double("d"reverse("hello worl"))
DEBUG: double("d""l"reverse("hello wor"))
DEBUG: double("dl"reverse("hello wor"))
DEBUG: double("dl""r"reverse("hello wo"))
DEBUG: double("dlr"reverse("hello wo"))
DEBUG: double("dlr""o"reverse("hello w"))
DEBUG: double("dlro"reverse("hello w"))
DEBUG: double("dlro""w"reverse("hello "))
DEBUG: double("dlrow"reverse("hello "))
DEBUG: double("dlrow"" "reverse("hello"))
DEBUG: double("dlrow "reverse("hello"))
DEBUG: double("dlrow ""o"reverse("hell"))
DEBUG: double("dlrow o"reverse("hell"))
DEBUG: double("dlrow o""l"reverse("hel"))
DEBUG: double("dlrow ol"reverse("hel"))
DEBUG: double("dlrow ol""l"reverse("he"))
DEBUG: double("dlrow oll"reverse("he"))
DEBUG: double("dlrow oll""e"reverse("h"))
DEBUG: double("dlrow olle"reverse("h"))
DEBUG: double("dlrow olle""h"reverse(""))
DEBUG: double("dlrow olleh"reverse(""))
DEBUG: double("dlrow olleh""")
DEBUG: double("dlrow olleh")
DEBUG: double("dlrow olle")"hh"
DEBUG: double("dlrow oll")"ee""hh"
DEBUG: double("dlrow oll")"eehh"
DEBUG: double("dlrow ol")"ll""eehh"
DEBUG: double("dlrow ol")"lleehh"
DEBUG: double("dlrow o")"ll""lleehh"
DEBUG: double("dlrow o")"lllleehh"
DEBUG: double("dlrow ")"oo""lllleehh"
DEBUG: double("dlrow ")"oolllleehh"
DEBUG: double("dlrow")"  ""oolllleehh"
DEBUG: double("dlrow")"  oolllleehh"
DEBUG: double("dlro")"ww""  oolllleehh"
DEBUG: double("dlro")"ww  oolllleehh"
DEBUG: double("dlr")"oo""ww  oolllleehh"
DEBUG: double("dlr")"ooww  oolllleehh"
DEBUG: double("dl")"rr""ooww  oolllleehh"
DEBUG: double("dl")"rrooww  oolllleehh"
DEBUG: double("d")"ll""rrooww  oolllleehh"
DEBUG: double("d")"llrrooww  oolllleehh"
DEBUG: double("")"dd""llrrooww  oolllleehh"
DEBUG: double("")"ddllrrooww  oolllleehh"
DEBUG: """ddllrrooww  oolllleehh"
DEBUG: "ddllrrooww  oolllleehh"
"ddllrrooww  oolllleehh"
```


## Now What

How about we implement more data structures? Like lists and things?
Can we implement a LISP or a mini Haskell in this thing?

Probably, but the way our variables refuse to match parentheses unfortunately
means that we can't "store" structured data within them.

That is, `X` will never match something like `list(1, 2, 3)`, or better yet
`list(1, list(2, list(3, nil)))`.
(See [lib/lists.txt](lib/lists.txt) for examples of the kind of thing we'd
like to have work.)

So, we need variables to use pattern-matching which knows how to balance
parentheses... which regexes famously cannot do.
You need a stack machine for that kind of thing.

See also:
* https://en.wikipedia.org/wiki/Chomsky_hierarchy
* https://en.wikipedia.org/wiki/Regular_language

But okay, then let's abandon regex and implement such matching!.. right?!..
Yes, that's in the works: [balancedexpr.py](balancedexpr.py)
