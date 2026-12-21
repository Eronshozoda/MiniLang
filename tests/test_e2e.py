"""Сквозные тесты: весь конвейер через CLI. Ключевой тест — отличие
«синтаксис корректен» от «программа выполняется»."""
import main


def run_cli(tmp_path, code, *flags):
    f = tmp_path / "p.ml"
    f.write_text(code, encoding="utf-8")
    return main.main([str(f), *flags])


def test_valid_program(tmp_path, capsys):
    assert run_cli(tmp_path, "x = 2 * 3; print(x);") == 0
    assert capsys.readouterr().out.strip() == "6"


def test_lexical_error_exit_code(tmp_path, capsys):
    assert run_cli(tmp_path, "x = 5 @ 3;") == 1
    assert "Лексическая ошибка" in capsys.readouterr().err


def test_syntax_error_exit_code(tmp_path, capsys):
    assert run_cli(tmp_path, "x = ;") == 1
    assert "Синтаксическая ошибка" in capsys.readouterr().err


def test_runtime_error_exit_code(tmp_path, capsys):
    assert run_cli(tmp_path, "x = 1 / 0;") == 1
    assert "Ошибка выполнения" in capsys.readouterr().err


def test_syntax_valid_but_runtime_fails(tmp_path, capsys):
    code = "print(1);\nx = 1 / 0;\n"
    assert run_cli(tmp_path, code, "--check") == 0          # грамматика соблюдена
    out = capsys.readouterr().out
    assert "корректен" in out and "1\n" not in out.replace("инструкций верхнего уровня: 2", "")
    assert run_cli(tmp_path, code) == 1                      # но выполнение падает


def test_check_does_not_execute(tmp_path, capsys):
    run_cli(tmp_path, "print(42);", "--check")
    assert "42" not in capsys.readouterr().out


def test_tokens_and_ast_flags(tmp_path, capsys):
    run_cli(tmp_path, "x = 1;", "--tokens", "--ast", "--check")
    out = capsys.readouterr().out
    assert "ASSIGN" in out and "Assign" in out


def test_missing_file(capsys):
    assert main.main(["/no/such/file.ml"]) == 2


def test_turing_cli(capsys):
    assert main.main(["--turing", "increment", "--tape", "1011"]) == 0
    assert "1100" in capsys.readouterr().out


def test_bundled_examples():
    assert main.main(["examples/factorial.ml"]) == 0
    assert main.main(["examples/error_lexical.ml"]) == 1
    assert main.main(["examples/error_syntax.ml"]) == 1
    assert main.main(["examples/error_runtime.ml"]) == 1
