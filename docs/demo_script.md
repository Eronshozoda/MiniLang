# Demo script for the defense (5-7 minutes)

1. A valid program: tokens, then the AST, then the result
       python main.py examples/demo.ml --tokens --ast
2. A lexical error
       python main.py examples/error_lexical.ml
3. A syntax error
       python main.py examples/error_syntax.ml
4. The key point: the syntax is valid, but execution fails
       python main.py examples/error_runtime.ml --check     # OK
       python main.py examples/error_runtime.ml             # runtime error
5. Protection against infinite loops
       python main.py examples/infinite_loop.ml --max-steps 500
6. The Turing machine
       python main.py --turing increment --tape 1011
7. Running the tests
       python -m pytest
