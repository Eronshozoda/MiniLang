# Defense questions with answers

Any participant can be asked about any part. Answer in your own words, using these points as a guide.

## General questions

**1. What does your project do in one sentence?**
It is an interpreter for the simple language MiniLang: it splits the text into tokens, checks the structure against a grammar, builds a tree of the program and executes it.

**2. How does syntax recognition differ from execution?**
Recognition only checks the form of a program against the grammar. Execution gives the program meaning and depends on values. Example: `x = 1 / 0;` passes `--check` but causes a division by zero when run. A grammar cannot express "the divisor is not zero" or "the variable is declared".

**3. Why three separate modules?**
Each stage solves its own problem and relies on its own theory: regular languages, context-free languages, a model of computation. The modules are connected only by tokens and the AST, so they can be developed and tested independently.

**4. How did you make sure everything works?**
Automated tests (`python -m pytest`, 97 tests), the `python verify.py` script that checks every requirement of the assignment, and end-to-end tests through the command line.

## Lexical analysis

**5. What is a DFA and how is it built in your code?**
A deterministic finite automaton: states, an alphabet, a transition table, a start state and accepting states. In the code it is the `DFA` class in `lexer/dfa.py` with a table `(state, character_class) -> state`.

**6. What is maximal munch?**
Of all possible matches the longest one is taken. That is why `==` is read as one operator and not as two `=`.

**7. How does the automaton tell `=` from `==`?**
The operator automaton is built as a prefix tree. After the first `=` the state is accepting, but there is a transition on a second `=`. The lexer keeps going while transitions exist.

**8. Why does `1.` give an error?**
In the number automaton the state after the dot is not accepting: at least one digit is required. The longest accepted match is `1`, and the remaining dot matches no token.

**9. How do you tell a keyword from a name?**
A lexeme is first accepted by the identifier automaton, then looked up in the keyword dictionary. So `iffy` is a name and `if` is a keyword.

## Syntax analysis

**10. What is a CFG?**
A set of rules of the form "nonterminal -> sequence of terminals and nonterminals". It describes nested constructs (brackets, blocks, expressions) that regular expressions cannot express.

**11. Why can't expressions be parsed with a regular expression?**
Brackets can be nested to any depth, and a finite automaton cannot count the depth. A stack is needed, which is what a context-free grammar provides.

**12. How is operator precedence encoded in the grammar?**
By the levels `expr -> term -> factor`. Multiplication sits deeper than addition and binds tighter.

**13. How do you get left associativity?**
The repetition `(...)*` is implemented as a loop. The expression `10 - 3 - 2` is parsed as `(10 - 3) - 2`.

**14. What are FIRST and FOLLOW, and why?**
FIRST is the set of tokens a rule can start with. FOLLOW is the set of tokens that can come right after a nonterminal. If they do not overlap where a choice is needed, the grammar is LL(1) and one token of lookahead is enough for the parser.

**15. How does a parse tree differ from an AST?**
A parse tree contains all grammar rules, including technical nodes and brackets. An AST keeps only the meaning of the program: nodes such as `Assign`, `BinOp`, `Number` and so on.

**16. What is recursive descent?**
For every grammar rule a method is written that calls the methods for the nonterminals on its right-hand side. The code mirrors the grammar one to one.

**17. Do you have the "dangling else" problem?**
No: branches are always in curly braces, so `else` unambiguously belongs to the nearest `if`.

## Interpreter and Turing machine

**18. What is the Visitor pattern?**
A tree traversal where every node type has its own method `visit_<Type>`. To add a new node you write one method.

**19. How do you protect against infinite loops?**
A step counter: every statement and every loop iteration increases it. When the limit is exceeded (100,000 by default) a runtime error is raised.

**20. What is a Turing machine?**
A model of computation: an infinite tape, a head, a finite set of states and a transition table `(state, symbol) -> (new state, symbol to write, move)`.

**21. How is the Turing machine related to your interpreter?**
By the Church-Turing thesis, everything that is algorithmically computable is computable by a Turing machine. MiniLang (unbounded integers, branching, a loop) has the same power: a Minsky counter machine can be simulated with it. The interpreter is a practical analogue of a universal machine: it receives a description of a computation (the program) and executes it.

**22. Is MiniLang Turing-complete?**
Theoretically yes, because it has variables with unbounded integers, conditions and a loop. In practice the step limit bounds the running time, but it can be increased with the `--max-steps` flag.

**23. What would you add to the language?**
Strings, the logical operators `and`/`or`, functions, `else if`. Every extension touches all three modules: tokens, the grammar and the interpreter.
