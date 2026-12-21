# Сценарий демо на защите (5-7 минут)

1. Корректная программа: токены, затем AST, затем результат
       python main.py examples/demo.ml --tokens --ast
2. Лексическая ошибка
       python main.py examples/error_lexical.ml
3. Синтаксическая ошибка
       python main.py examples/error_syntax.ml
4. Главное: синтаксис корректен, а выполнение падает
       python main.py examples/error_runtime.ml --check     # OK
       python main.py examples/error_runtime.ml             # ошибка выполнения
5. Защита от бесконечного цикла
       python main.py examples/infinite_loop.ml --max-steps 500
6. Машина Тьюринга
       python main.py --turing increment --tape 1011
7. Запуск тестов
       python -m pytest
