"""Offline checks for the actual sidebar guard and provider failure paths."""
import ast
import logging
import unittest
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent

class Stop(Exception):
    pass

class Rerun(Exception):
    pass

def run_ast(nodes, env):
    module = ast.Module(body=nodes, type_ignores=[])
    exec(compile(module, "<entrypoint-test>", "exec"), env)

class StreamlitStub:
    def __init__(self, state):
        self.session_state = state
        self.sidebar = nullcontext()
        self.seen = []
    def title(self, *_): pass
    def radio(self, *_): return "Light"
    def subheader(self, value): self.seen.append(value)
    def text_input(self, label, **_): return label
    def button(self, label, **_): return label == "Login"
    def error(self, *_): pass
    def warning(self, *_): pass
    def stop(self): raise Stop()
    def rerun(self): raise Rerun()

class FailClosedTests(unittest.TestCase):
    def check_sidebar(self, authenticate, state, expected):
        tree = ast.parse((ROOT / "app.py").read_text())
        sidebar = next(n for n in tree.body if isinstance(n, ast.With)
            and ast.unparse(n.items[0].context_expr) == "st.sidebar")
        st = StreamlitStub(state)
        with self.assertRaises(expected):
            run_ast([sidebar], {"st": st, "authenticate_user": authenticate})
        self.assertNotIn("Watchlist", st.seen)
        return st.session_state

    def test_failed_login_does_not_trust_legacy_flag(self):
        self.assertNotIn("verified_username", self.check_sidebar(
            lambda *_: False, {"authenticated": True}, Stop))

    def test_database_error_blocks_access(self):
        def unavailable(*_): raise RuntimeError("fixture unavailable")
        self.assertNotIn("verified_username", self.check_sidebar(unavailable, {}, Stop))

    def test_verified_identity_is_recorded_before_rerun(self):
        state = self.check_sidebar(lambda *_: SimpleNamespace(username="fixture"), {}, Rerun)
        self.assertEqual(state["verified_username"], "fixture")

    def test_provider_failures_supply_no_scoring_input(self):
        names = {"fetch_tweets", "fetch_reddit_posts", "fetch_news"}
        tree = ast.parse((ROOT / "data_fetcher.py").read_text())
        def unavailable(): raise RuntimeError("fixture unavailable")
        env = dict(logger=logging.getLogger(__name__), init_twitter_api=unavailable,
            init_reddit_api=unavailable, init_news_api=unavailable)
        run_ast([n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names], env)
        for name in sorted(names):
            with self.subTest(provider=name):
                self.assertEqual(env[name]("FIXTURE"), [])
