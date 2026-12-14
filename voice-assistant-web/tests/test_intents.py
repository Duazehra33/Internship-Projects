import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from nlp_engine import IntentClassifier
from config import Config

classifier = IntentClassifier(Config.INTENTS_FILE)

def test_greeting():
    tag, _, score = classifier.classify("hello there")
    assert tag == "greeting"
    assert score > 0.5

def test_time():
    tag, _, _ = classifier.classify("what time is it")
    assert tag == "time"

def test_date():
    tag, _, _ = classifier.classify("what's today's date")
    assert tag == "date"

def test_search():
    tag, _, _ = classifier.classify("search for python tutorials")
    assert tag == "search"

def test_weather():
    tag, _, _ = classifier.classify("what's the weather in paris")
    assert tag == "weather"

def test_exit():
    tag, _, _ = classifier.classify("goodbye")
    assert tag == "exit"

def test_unknown():
    tag, _, _ = classifier.classify("blorf glorp zzz")
    assert tag == "unknown"