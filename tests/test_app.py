from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "app.py")


def start():
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert not app.exception
    return app


def button(app, label):
    return next(b for b in app.button if b.label == label)


def test_app_solves_the_first_puzzle():
    metrics = {m.label: m.value for m in start().metric}
    assert metrics["Level"] == "Expert"
    assert metrics["Clashes"] == "0"


def test_hint_then_place():
    app = start()
    button(app, "Give me a hint").click().run()
    before = app.session_state.play.count(0)
    button(app, "Place it, then next hint").click().run()
    assert not app.exception
    assert app.session_state.play.count(0) == before - 1


def test_compare_button():
    app = start()
    button(app, "Run all methods").click().run()
    assert not app.exception
    assert len(app.session_state.compared[1]) == 5


def test_broken_puzzles_show_an_error():
    app = start()
    for text, words in (("55" + "." * 79, "repeated"), ("123", "81 cells"),
                        ("12345678." + "." * 8 + "9" + "." * 63, "no solution")):
        app.text_area[0].set_value(text).run()
        assert not app.exception
        assert any(words in e.value for e in app.error), text


def test_make_new_puzzle():
    app = start()
    app.selectbox(key="level").set_value("easy").run()
    button(app, "Make new").click().run()
    assert {m.label: m.value for m in app.metric}["Level"] == "Easy"
