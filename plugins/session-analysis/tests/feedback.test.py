#!/usr/bin/env python3
"""Tests de la base de constats et des hooks : python3 plugins/session-analysis/tests/feedback.test.py
HOME de test, dépôts git temporaires, faux `claude` (rien n'est lancé pour de vrai), notifications
écrites dans un fichier (WATCHLIB_NOTIFY_LOG)."""
import json, os, shutil, subprocess, sys, tempfile, time, unittest

PLUGIN = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
FEEDBACK = os.path.join(PLUGIN, "bin", "session-analysis-feedback")
HOOK = os.path.join(PLUGIN, "bin", "session-analysis-hook")


def tool_use(uid, name, inp):
    return {"uuid": uid, "type": "assistant", "timestamp": "2026-11-30T10:00:00Z",
            "message": {"role": "assistant", "content": [{"type": "tool_use", "id": f"t{uid}", "name": name, "input": inp}]}}


def tool_error(uid, use, text):
    return {"uuid": uid, "type": "user", "timestamp": "2026-11-30T10:00:01Z",
            "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"t{use}",
                                                     "is_error": True, "content": text}]}}


def read(path):
    with open(path) as f:
        return f.read()


def prompt(uid, text):
    return {"uuid": uid, "type": "user", "timestamp": "2026-11-30T09:59:00Z",
            "message": {"role": "user", "content": text}}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.home = os.path.join(self.tmp, "home")
        self.repo = os.path.join(self.tmp, "mon-projet")
        os.makedirs(self.home)
        os.makedirs(self.repo)
        self.env = {**os.environ, "HOME": self.home, "XDG_STATE_HOME": os.path.join(self.home, ".local", "state"),
                    "WATCHLIB_NOTIFY_LOG": os.path.join(self.tmp, "notify.log"), "CLAUDE_CONFIG_DIR": os.path.join(self.home, ".claude")}
        for k in ("SESSION_ANALYSIS_ANALYZING", "CURSOR_VERSION", "XDG_CONFIG_HOME"):
            self.env.pop(k, None)
        for cmd in (["init", "-q"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "init"]):
            subprocess.run(["git", "-C", self.repo, *cmd], check=True, env=self.env)
        self.fake = os.path.join(self.tmp, "fake-claude")
        with open(self.fake, "w") as f:
            f.write(f"#!/bin/sh\nprintf '%s\\n' \"$SESSION_ANALYSIS_ANALYZING\" \"$@\" > {self.tmp}/claude.args\n")
        os.chmod(self.fake, 0o755)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def fb(self, *args, ok=True, cwd=None):
        r = subprocess.run([sys.executable, FEEDBACK, *args], cwd=cwd or self.repo, env=self.env,
                           capture_output=True, text=True)
        if ok and r.returncode:
            self.fail(f"{args} : {r.stderr}")
        return r

    def hook(self, event, data, env=None):
        r = subprocess.run([sys.executable, HOOK, event], input=json.dumps(data), cwd=self.repo,
                           env={**self.env, **(env or {})}, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout) if r.stdout.strip() else None

    def state(self, *parts):
        return os.path.join(self.home, ".local", "state", "session-analysis", *parts)

    def config(self, where, data):
        path = os.path.join(self.repo if where == "project" else self.home, ".session-analysis.json")
        with open(path, "w") as f:
            json.dump({"feedback": data}, f)

    def transcript(self, lines):
        path = os.path.join(self.tmp, "t.jsonl")
        with open(path, "w") as f:
            for l in lines:
                f.write(json.dumps(l) + "\n")
        return path


class Config(Base):
    def resolved(self):
        return json.loads(self.fb("config", "--json").stdout)

    def test_off_by_default(self):
        self.assertFalse(self.resolved()["enabled"])

    def test_project_wins_over_home(self):
        self.config("home", {"projects": {"*": "on"}})
        self.assertTrue(self.resolved()["enabled"])
        self.config("project", {"enabled": "off"})
        self.assertFalse(self.resolved()["enabled"])

    def test_precise_project_name_wins(self):
        self.config("home", {"projects": {"*": "off", "mon_projet": "on"}})
        self.assertTrue(self.resolved()["enabled"])

    def test_targets(self):
        sys.path.insert(0, os.path.join(PLUGIN, "lib"))
        import feedback as fb
        cfg = {"enabled": True, "targets": [{"skill:git-nav:pr": "off"}, {"*": "off", "plugin:git-nav": "on"}]}
        self.assertTrue(fb.target_on(cfg, "skill:git-nav:br"))   # plugin, dans ~
        self.assertFalse(fb.target_on(cfg, "skill:git-nav:pr"))  # cible exacte, dans le projet
        self.assertTrue(fb.target_on(cfg, "hook:git-nav"))
        self.assertFalse(fb.target_on(cfg, "hook:build-brief"))  # "*"
        self.assertFalse(fb.target_on({**cfg, "enabled": False}, "skill:git-nav:br"))

    def test_set_and_base(self):
        self.fb("config", "enabled", "on")
        self.fb("config", "target", "plugin:git-nav", "on")
        self.fb("config", "base", "docs/feedback")
        cfg = self.resolved()
        self.assertTrue(cfg["enabled"])
        self.assertEqual(cfg["base"], os.path.join(self.repo, "docs", "feedback"))
        self.assertEqual(cfg["targets"][0], {"plugin:git-nav": "on"})
        self.assertEqual(self.fb("config", "target", "truc", "on", ok=False).returncode, 1)

    def test_invalid_json(self):
        with open(os.path.join(self.repo, ".session-analysis.json"), "w") as f:
            f.write("{bad")
        self.assertIn("illisible", self.fb("config", ok=False).stderr)


class Constats(Base):
    def new(self, session="s1", cible="hook:build-brief"):
        return self.fb("new", "--cible", cible, "--angle", "friction", "--description", "refuse --version",
                       "--session", session, "--source", "claude", "--extrait", "refus token=SECRET123")

    def constat(self, cid="0001"):
        return json.loads(self.fb("list", "--json").stdout)[int(cid) - 1]

    def test_threshold_and_dedupe(self):
        self.new("s1")
        self.fb("occur", "1", "--session", "s1", "--source", "claude", "--extrait", "x")
        self.assertEqual(self.constat()["sessions"], 1)
        self.fb("occur", "1", "--session", "s2", "--source", "utilisateur", "--extrait", "x")
        self.assertFalse(self.constat()["au_seuil"])
        self.fb("occur", "1", "--session", "s3", "--source", "claude", "--extrait", "x")
        self.assertTrue(self.constat()["au_seuil"])
        self.assertIn("0001", self.fb("due").stdout)
        self.fb("status", "1", "rejeté", "--raison", "voulu")
        self.assertFalse(self.constat()["au_seuil"])
        self.fb("occur", "1", "--session", "s4", "--source", "claude", "--extrait", "x")
        self.assertEqual(self.constat()["statut"], "rejeté")  # un rejet reste un rejet

    def test_sessions_with_same_prefix(self):
        self.new("live-test-1")
        self.fb("occur", "1", "--session", "live-test-2", "--source", "claude", "--extrait", "x")
        self.assertEqual(self.constat()["sessions"], 2)

    def test_regression(self):
        self.new()
        self.fb("status", "1", "corrigé", "--commit", "claude-tools@abc")
        r = self.fb("occur", "1", "--session", "s9", "--source", "claude", "--extrait", "revenu")
        self.assertIn("régression", r.stdout)
        c = self.constat()
        self.assertEqual(c["statut"], "ouvert")
        self.assertTrue(c["au_seuil"])

    def test_files_and_masking(self):
        self.new()
        base = self.state()
        index = read(os.path.join(base, "index.md"))
        self.assertIn("| 0001 | hook:build-brief | ouvert | 1 |", index)
        path = os.path.join(base, "constats", "0001-refuse-version.md")
        text = read(path)
        self.assertNotIn("SECRET123", text)
        self.assertIn("statut: ouvert", text)
        self.assertIn(base, read(self.state("bases")))

    def test_split(self):
        self.new("s1")
        for s in ("s2", "s3"):
            self.fb("occur", "1", "--session", s, "--source", "claude", "--extrait", s)
        self.fb("split", "1", "--occurrences", "3", "--description", "autre problème")
        rows = json.loads(self.fb("list", "--json").stdout)
        self.assertEqual([len(c["occurrences"]) for c in rows], [2, 1])
        self.assertEqual(self.fb("split", "1", "--occurrences", "1,2", "--description", "x", ok=False).returncode, 1)

    def test_concurrent_occurrences(self):
        self.new("s0")
        procs = [subprocess.Popen([sys.executable, FEEDBACK, "occur", "1", "--session", f"p{i}", "--source",
                                   "claude", "--extrait", "x"], cwd=self.repo, env=self.env,
                                  stdout=subprocess.DEVNULL) for i in range(8)]
        for p in procs:
            p.wait()
        self.assertEqual(self.constat()["sessions"], 9)

    def test_project_base_and_all(self):
        self.fb("config", "base", "docs/feedback")
        self.new()
        self.assertTrue(os.path.isfile(os.path.join(self.repo, "docs", "feedback", "index.md")))
        other = os.path.join(self.tmp, "ailleurs")
        os.makedirs(other)
        self.assertIn("0001", self.fb("show", "1", cwd=other).stdout)  # cherché dans les bases connues

    def test_notify_due_once(self):
        self.new("s1")
        for s in ("s2", "s3"):
            self.fb("occur", "1", "--session", s, "--source", "claude", "--extrait", s)
        self.fb("notify-due")
        self.fb("notify-due")
        lines = read(self.env["WATCHLIB_NOTIFY_LOG"]).splitlines()
        self.assertEqual(len(lines), 1)
        payload = json.loads(lines[0])
        self.assertIn("hook:build-brief", payload["title"])
        self.assertEqual(payload["action"][2:4], ["open", "0001"])


class GitBase(Base):
    def setUp(self):
        super().setUp()
        for k, v in (("NAME", "t"), ("EMAIL", "t@t")):
            self.env[f"GIT_AUTHOR_{k}"] = self.env[f"GIT_COMMITTER_{k}"] = v
        self.remote = os.path.join(self.tmp, "remote.git")
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.remote], check=True)

    def git(self, cwd, *args):
        return subprocess.run(["git", "-C", cwd, *args], check=True, capture_output=True, text=True,
                              env=self.env).stdout

    def new(self, *base):
        self.fb("new", *base, "--cible", "hook:build-brief", "--angle", "friction", "--description",
                "refuse --version", "--session", "s1", "--source", "claude", "--extrait", "x")

    def test_url_base_is_cloned_and_synced(self):
        self.fb("config", "base", f"file://{self.remote}", "--global")
        self.new()  # dépôt distant vide : clone, premier commit, push
        clone = json.loads(self.fb("config", "--json").stdout)["base"]
        self.assertTrue(os.path.isdir(os.path.join(clone, ".git")))
        self.assertIn("Constat 0001 (hook:build-brief)", self.git(self.remote, "log", "--format=%s"))
        files = self.git(self.remote, "ls-tree", "-r", "--name-only", "HEAD")
        self.assertIn(".gitignore", files)
        self.assertNotIn("index.md", files)  # généré, jamais versionné
        # une autre machine : un clone ordinaire, racine d'un dépôt → synchronisé aussi
        other = os.path.join(self.tmp, "autre")
        subprocess.run(["git", "clone", "-q", self.remote, other], check=True, capture_output=True)
        self.fb("occur", "1", "--base", other, "--session", "s2", "--source", "claude", "--extrait", "y")
        self.assertEqual(json.loads(self.fb("list", "--json").stdout)[0]["sessions"], 2)  # pull avant lecture
        self.assertEqual(len(json.loads(self.fb("list", "--all", "--json").stdout)), 1)  # deux clones, un constat
        self.assertEqual(self.git(clone, "status", "--porcelain"), "")
        self.assertIn("synchronisée", self.fb("sync").stdout)

    def test_folder_inside_a_project_is_never_committed(self):
        self.git(self.repo, "remote", "add", "origin", self.remote)
        self.fb("config", "base", "docs/feedback")
        before = self.git(self.repo, "log", "--oneline")
        self.new()
        self.assertTrue(os.path.isfile(os.path.join(self.repo, "docs", "feedback", "index.md")))
        self.assertEqual(self.git(self.repo, "log", "--oneline"), before)
        self.assertIn("locale", self.fb("config").stdout)

    def test_plain_folder(self):
        self.fb("config", "base", "constats-locaux", "--global")
        self.new()
        self.assertTrue(os.path.isdir(os.path.join(self.home, "constats-locaux", "constats")))

    def test_unreachable_url(self):
        self.fb("config", "base", f"file://{self.tmp}/absent.git", "--global")
        self.assertIn("clone de", self.fb("list", ok=False).stderr)


class Hooks(Base):
    def enable(self, targets):
        self.config("project", {"enabled": "on", "targets": targets, "claude": self.fake})
        self.config("home", {"claude": self.fake})

    def end(self, lines, sid="sess-1", env=None):
        return self.hook("SessionEnd", {"session_id": sid, "cwd": self.repo, "transcript_path": self.transcript(lines)}, env)

    def wait_args(self):
        path = os.path.join(self.tmp, "claude.args")
        for _ in range(50):
            if os.path.exists(path):
                return read(path).splitlines()
            time.sleep(0.1)
        return None

    def test_uneventful_session_writes_nothing(self):
        self.enable({"*": "on"})
        self.end([prompt("1", "bonjour")])
        self.assertFalse(os.path.exists(self.state("sessions")))

    def test_disabled_project_writes_nothing(self):
        self.end([tool_use("1", "Bash", {"command": "ls"}), tool_error("2", "1", "boom")])
        self.assertFalse(os.path.exists(self.state()))

    def test_unobserved_target_writes_nothing(self):
        self.enable({"*": "off", "plugin:git-nav": "on"})
        self.end([prompt("0", "<command-name>/git-tidy:ready</command-name>"),
                  tool_use("1", "Bash", {"command": "ls"}), tool_error("2", "1", "boom")])
        self.assertFalse(os.path.exists(self.state("sessions")))

    def test_notable_session_launches_analysis(self):
        self.enable({"*": "off", "plugin:git-tidy": "on"})
        self.end([prompt("0", "<command-name>/git-tidy:ready</command-name>"),
                  tool_use("1", "Bash", {"command": "./gradlew --version"}),
                  tool_error("2", "1", "PreToolUse:Bash hook error: blocked by build-brief"),
                  tool_error("2", "1", "doublon (même uuid)")])
        args = self.wait_args()
        self.assertEqual(args[0], "1")  # SESSION_ANALYSIS_ANALYZING posé
        self.assertIn("--no-session-persistence", args)
        self.assertEqual(args[-1], "/session-analysis:analyze sess-1")
        self.assertEqual(args[-2], "--")  # sinon --allowedTools avale le prompt
        s = json.loads(read(self.state("sessions", "sess-1.json")))
        self.assertEqual(len(s["events"]), 1)
        self.assertEqual(s["counts"], {"skill:git-tidy:ready": {"refus de hook": 1}})
        extract = self.fb("extract", "sess-1").stdout
        self.assertIn("refus de hook", extract)
        self.assertIn("base vide", extract)
        self.fb("done", "sess-1")
        self.assertFalse(os.path.exists(self.state("sessions", "sess-1.json")))
        self.assertTrue(os.path.exists(self.state("sessions", "sess-1.done")))

    def test_anti_loop(self):
        self.enable({"*": "on"})
        self.end([tool_use("1", "Bash", {"command": "ls"}), tool_error("2", "1", "boom")],
                 env={"SESSION_ANALYSIS_ANALYZING": "1"})
        self.assertFalse(os.path.exists(self.state()))
        time.sleep(0.3)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "claude.args")))

    def test_fb_note(self):
        out = self.hook("UserPromptSubmit", {"session_id": "s", "cwd": self.repo, "prompt": "fb: trop lent"})
        self.assertEqual(out["decision"], "block")
        self.assertIn("non actif", out["reason"])
        self.enable({"*": "off"})
        out = self.hook("UserPromptSubmit", {"session_id": "s", "cwd": self.repo, "prompt": "fb: trop lent"})
        self.assertIn("Noté", out["reason"])
        self.assertIsNone(self.hook("UserPromptSubmit", {"session_id": "s", "cwd": self.repo, "prompt": "salut"}))
        self.end([prompt("1", "bonjour")], sid="s")  # une note suffit à lancer l'analyse
        self.assertEqual(self.wait_args()[-1], "/session-analysis:analyze s")

    def test_claude_notes(self):
        r = self.fb("note", "consigne ambiguë", "--session", "n1")
        self.assertIn("non actives", r.stdout)  # feedback désactivé : rien
        self.assertIsNone(self.hook("SessionStart", {"session_id": "n1", "cwd": self.repo}))
        self.enable({"*": "off"})
        self.assertIn("non actives", self.fb("note", "x", "--session", "n1").stdout)  # notes off par défaut
        self.fb("config", "notes", "on")
        out = self.hook("SessionStart", {"session_id": "n1", "cwd": self.repo})
        self.assertIn("session-analysis-feedback note", out["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.fb("note", "x", "--cible", "truc", "--session", "n1", ok=False).returncode, 1)
        env = {**self.env, "CLAUDE_CODE_SESSION_ID": "n1"}
        r = subprocess.run([sys.executable, FEEDBACK, "note", "étape 3 de /git-tidy:ready devinée", "--cible",
                            "skill:git-tidy:ready"], cwd=self.repo, env=env, capture_output=True, text=True)
        self.assertIn("noté", r.stdout)
        r = subprocess.run([sys.executable, FEEDBACK, "note", "x"], cwd=self.repo, capture_output=True, text=True,
                           env={**env, "SESSION_ANALYSIS_ANALYZING": "1"})
        self.assertIn("session d'analyse", r.stdout)
        extract = self.fb("extract", "n1").stdout
        self.assertIn("Notes de Claude", extract)
        self.assertIn("skill:git-tidy:ready : étape 3", extract)
        self.end([prompt("1", "bonjour")], sid="n1")  # une note de Claude suffit à lancer l'analyse
        self.assertEqual(self.wait_args()[-1], "/session-analysis:analyze n1")

    def test_session_start_reminder(self):
        self.assertIsNone(self.hook("SessionStart", {"session_id": "x", "cwd": self.repo}))
        self.fb("new", "--cible", "skill:git-nav:pr", "--angle", "résultat", "--description", "mauvais dépôt",
                "--session", "a", "--source", "claude", "--extrait", "x")
        for s in ("b", "c"):
            self.fb("occur", "1", "--session", s, "--source", "claude", "--extrait", "x")
        out = self.hook("SessionStart", {"session_id": "x", "cwd": self.repo})
        self.assertIn("0001 skill:git-nav:pr", out["systemMessage"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
