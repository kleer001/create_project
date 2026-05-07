from {{package_name}} import main


def test_run(capsys):
    main.run()
    out = capsys.readouterr().out
    assert "{{project_name}}" in out
