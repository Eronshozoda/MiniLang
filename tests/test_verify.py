import verify


def test_all_requirements_pass():
    results = verify.run_checks()
    failed = [name for name, ok in results if not ok]
    assert not failed, failed
