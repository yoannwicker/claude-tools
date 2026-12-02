"""feedback — base de constats sur la config (skills, plugins, hooks, consignes, MCP) tirés
des sessions Claude Code : réglages (.session-analysis.json), état local des sessions,
lecture des transcripts, base de constats (index.md + constats/<id>-<slug>.md).

Utilisé par bin/session-analysis-feedback (commandes), bin/session-analysis-hook (hooks)
et bin/session-analysis-collect (bloc « feedback » du rapport).
"""
import contextlib, datetime as dt, fcntl, json, os, re, subprocess, sys, unicodedata

CONFIG = ".session-analysis.json"
THRESHOLD = 3  # sessions distinctes sur un constat ouvert avant de solliciter l'utilisateur
TYPES = ("skill", "plugin", "hook", "consigne", "mcp", "session", "autre")
ANGLES = ("déclenchement", "résultat", "friction", "consignes", "outillage", "manques")
STATUSES = ("ouvert", "reporté", "rejeté", "corrigé")
SOURCES = ("claude", "utilisateur")
EXCERPT = 300
ANALYZING = "SESSION_ANALYSIS_ANALYZING"  # posé sur la session d'analyse : les hooks sortent


class Error(Exception):
    pass


def home():
    return os.path.expanduser("~")


def state_dir():
    return os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.join(home(), ".local", "state"),
                        "session-analysis")


def today():
    return dt.date.today().isoformat()


def now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


# --- dépôt, projet -----------------------------------------------------------------------------

def repo_root(cwd=None):
    """Dépôt principal, même depuis un worktree ; None hors d'un dépôt git."""
    out = subprocess.run(["git", "-C", cwd or os.getcwd(), "rev-parse", "--path-format=absolute",
                          "--git-common-dir"], capture_output=True, text=True)
    return os.path.dirname(out.stdout.strip()) if out.returncode == 0 else None


def project_name(cwd=None):
    """Nom du projet tel qu'AgentsView l'affiche : dossier du dépôt principal, - en _."""
    return os.path.basename(repo_root(cwd) or cwd or os.getcwd()).replace("-", "_")


# --- réglages ----------------------------------------------------------------------------------

def load_config(path):
    if not os.path.isfile(path):
        return None
    try:
        with open(path) as f:
            data = json.load(f)
    except ValueError as e:
        raise Error(f"{path} illisible : {e}")
    fb = data.get("feedback") if isinstance(data, dict) else None
    return fb if isinstance(fb, dict) else {}


def config_paths(cwd=None):
    """(fichier du projet ou None, fichier de ~)."""
    root = repo_root(cwd)
    return (os.path.join(root, CONFIG) if root else None), os.path.join(home(), CONFIG)


def on(value):
    return value in ("on", True)


def resolve(cwd=None):
    """Réglages qui s'appliquent au dossier : le fichier du projet l'emporte sur celui de ~,
    et dans un fichier la clé la plus précise. Rien de réglé : désactivé."""
    proj_path, home_path = config_paths(cwd)
    proj = load_config(proj_path) if proj_path and proj_path != home_path else None
    glob = load_config(home_path)
    name = project_name(cwd)
    enabled = None
    if proj is not None and "enabled" in proj:
        enabled = on(proj["enabled"])
    elif glob is not None:
        projects = glob.get("projects") or {}
        for key in (name, "*"):
            if key in projects:
                enabled = on(projects[key])
                break
        else:
            if "enabled" in glob:
                enabled = on(glob["enabled"])
    base, remote = None, None
    for conf, root in ((proj, os.path.dirname(proj_path or "")), (glob, home())):
        if conf and conf.get("base"):
            if is_url(conf["base"]):
                remote, base = conf["base"], clone_path(conf["base"])
            else:
                base = os.path.join(root, os.path.expanduser(conf["base"]))
            break
    return {"project": name, "cwd": cwd or os.getcwd(), "enabled": bool(enabled),
            "targets": [(proj or {}).get("targets") or {}, (glob or {}).get("targets") or {}],
            "base": os.path.normpath(base or state_dir()), "remote": remote,
            "notes": on((proj or {})["notes"] if "notes" in (proj or {}) else (glob or {}).get("notes")),
            "model": (proj or {}).get("model") or (glob or {}).get("model") or "sonnet",
            "claude": (glob or {}).get("claude") or "claude",
            "files": [p for p, c in ((proj_path, proj), (home_path, glob)) if c is not None]}


def plugin_of(target):
    kind, _, name = target.partition(":")
    if kind == "plugin":
        return name
    if kind in ("hook", "mcp"):
        return name
    if kind == "skill" and ":" in name:
        return name.split(":", 1)[0]
    return None


def target_on(cfg, target):
    """Cible observée ? Fichier du projet puis ~ ; dans un fichier : cible exacte, son plugin, "*"."""
    if not cfg["enabled"]:
        return False
    plugin = plugin_of(target)
    keys = [target] + ([f"plugin:{plugin}"] if plugin and target != f"plugin:{plugin}" else []) + ["*"]
    for targets in cfg["targets"]:
        for key in keys:
            if key in targets:
                return on(targets[key])
    return False


def set_config(scope, key, value, cwd=None, sub=None):
    """Écrit une clé de la section feedback (sub : dans targets ou projects)."""
    proj_path, home_path = config_paths(cwd)
    path = home_path if scope == "global" else proj_path
    if not path:
        raise Error("hors d'un dépôt git : --global, ou se placer dans le projet")
    data = {}
    if os.path.isfile(path):
        with open(path) as f:
            data = json.load(f)
    fb = data.setdefault("feedback", {})
    if sub:
        if value is None:
            (fb.get(sub) or {}).pop(key, None)
        else:
            fb.setdefault(sub, {})[key] = value
    elif value is None:
        fb.pop(key, None)
    else:
        fb[key] = value
    with open(path, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return path


# --- extraits ----------------------------------------------------------------------------------

SECRETS = [
    (re.compile(r"(?i)(authorization:\s*)(bearer\s+|basic\s+|token\s+)?\S+"), r"\1\2…"),
    (re.compile(r"(?i)\b(password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key)(\s*[=:]\s*)\S+"), r"\1\2…"),
    (re.compile(r"(://[^/\s:@]+):[^@\s/]+@"), r"\1:…@"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"), "…"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"), "…"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), "…"),
    (re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"), "…"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "…"),
    (re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}"), "…"),
]


def mask(text, limit=EXCERPT):
    """Une ligne, secrets évidents masqués, coupée à `limit` caractères."""
    text = " ".join(str(text or "").split())
    for rx, repl in SECRETS:
        text = rx.sub(repl, text)
    return text if len(text) <= limit else text[:limit - 1] + "…"


# --- plugins installés -------------------------------------------------------------------------

def installed_plugins():
    """{nom: {"marketplace", "path" (installé), "repo" (clone source, ou None)}}."""
    base = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(home(), ".claude"), "plugins")
    try:
        with open(os.path.join(base, "installed_plugins.json")) as f:
            installed = json.load(f)
        installed = installed.get("plugins", installed)
    except (OSError, ValueError):
        installed = {}
    try:
        with open(os.path.join(base, "known_marketplaces.json")) as f:
            markets = json.load(f)
    except (OSError, ValueError):
        markets = {}
    out = {}
    for key, entries in installed.items():
        name, _, market = key.partition("@")
        entry = entries[0] if isinstance(entries, list) and entries else entries if isinstance(entries, dict) else {}
        src = (markets.get(market) or {}).get("source") or {}
        repo = None
        if src.get("source") == "directory" and src.get("path"):
            repo = repo_root(src["path"]) or src["path"]
        out[name] = {"marketplace": market, "path": entry.get("installPath"), "repo": repo}
    return out


def plugin_bins(plugins):
    """{commande du bin/ d'un plugin: plugin}."""
    out = {}
    for name, p in plugins.items():
        d = os.path.join(p.get("path") or "", "bin")
        if os.path.isdir(d):
            for f in os.listdir(d):
                out.setdefault(f, name)
    return out


def locate(target, cwd=None):
    """Dépôt où vit la cible : le clone du marketplace pour un plugin, sinon le projet."""
    plugin = plugin_of(target)
    if plugin:
        repo = (installed_plugins().get(plugin) or {}).get("repo")
        if repo:
            return repo
    return repo_root(cwd)


# --- transcript ----------------------------------------------------------------------------------

COMMAND = re.compile(r"<command-name>/?([^<\s]+)</command-name>")
HOOK = re.compile(r"(\w+)(?::\w+)? hook error")


def first_word(cmd):
    cmd = re.sub(r"^\s*(cd\s+[^&;]+&&\s*)?((\w+=\S*\s+)*)", "", cmd or "")
    word = cmd.split()[0] if cmd.split() else ""
    return os.path.basename(word)


def tool_targets(name, inp, text, plugins, bins):
    """Cibles directement touchées par un appel d'outil en erreur."""
    out = []
    if name == "Skill" and inp.get("skill"):
        out.append(f"skill:{inp['skill']}")
    m = re.match(r"mcp__plugin_([^_]+(?:-[^_]+)*)_", name)
    if m:
        out.append(f"plugin:{m.group(1)}")
    elif name.startswith("mcp__"):
        out.append(f"mcp:{name.split('__')[1]}")
    if name == "Bash":
        word = first_word(inp.get("command", ""))
        if word in bins:
            out.append(f"plugin:{bins[word]}")
    if HOOK.search(text or ""):
        named = [p for p in plugins if re.search(rf"\b{re.escape(p)}\b", text)]
        out += [f"hook:{p}" for p in named] or ["hook:?"]
    return out


def error_kind(text):
    if "hook error" in text:
        return "refus de hook"
    if "doesn't want to proceed" in text:
        return "refus de l'utilisateur"
    if "auto mode classifier" in text:
        return "refus du mode auto"
    return "erreur d'outil"


def read_transcript(path, start=0):
    """Événements notables du transcript à partir de la ligne `start` : erreurs et refus
    d'outils, interruptions, skills lancés ; plus les messages de l'utilisateur et l'heure
    du premier message. Retourne (dict, nombre de lignes lues)."""
    plugins = installed_plugins()
    bins = plugin_bins(plugins)
    res = {"events": [], "prompts": [], "skills": [], "started": None}
    uses, active, n, seen = {}, None, 0, set()
    try:
        f = open(path, errors="ignore")
    except OSError:
        return res, start
    with f:
        for n, line in enumerate(f, 1):
            if n <= start:
                continue
            try:
                j = json.loads(line)
            except ValueError:
                continue
            if j.get("uuid") in seen:  # ligne recopiée (reprise, compaction)
                continue
            seen.add(j.get("uuid"))
            res["started"] = res["started"] or j.get("timestamp")
            m = j.get("message")
            if not isinstance(m, dict) or j.get("isSidechain"):
                continue
            content = m.get("content")
            blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content or []
            at = j.get("timestamp")
            for b in blocks:
                if not isinstance(b, dict):
                    continue
                if j.get("type") == "user" and b.get("type") == "text":
                    text = b.get("text") or ""
                    cmd = COMMAND.search(text)
                    if cmd:
                        active = f"skill:{cmd.group(1)}"
                        res["skills"].append(active)
                    if text.startswith("[Request interrupted by user"):
                        res["events"].append({"at": at, "kind": "interruption",
                                              "targets": [active or "session"], "tool": None,
                                              "excerpt": mask(text)})
                    elif not text.startswith("<") and not j.get("isMeta"):
                        if not cmd:
                            active = None
                        res["prompts"].append({"at": at, "text": mask(text)})
                    elif cmd:
                        args = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
                        res["prompts"].append({"at": at, "text": mask(f"/{cmd.group(1)} {args.group(1) if args else ''}")})
                elif b.get("type") == "tool_use":
                    inp = b.get("input") or {}
                    uses[b.get("id")] = (b.get("name", "?"), inp)
                    if b.get("name") == "Skill" and inp.get("skill"):
                        active = f"skill:{inp['skill']}"
                        res["skills"].append(active)
                elif b.get("type") == "tool_result" and b.get("is_error"):
                    text = b.get("content")
                    text = text if isinstance(text, str) else json.dumps(text, ensure_ascii=False)
                    name, inp = uses.get(b.get("tool_use_id"), ("?", {}))
                    targets = tool_targets(name, inp, text, plugins, bins)
                    if active and active not in targets:
                        targets.append(active)
                    call = inp.get("command") or inp.get("skill") or inp.get("file_path") or ""
                    res["events"].append({"at": at, "kind": error_kind(text), "targets": targets or ["session"],
                                          "tool": name, "excerpt": mask(f"{name} {call} → {text}")})
    return res, n


# --- état local d'une session -------------------------------------------------------------------

def session_path(sid, suffix=".json"):
    return os.path.join(state_dir(), "sessions", f"{sid}{suffix}")


def load_session(sid):
    try:
        with open(session_path(sid)) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def save_session(data):
    path = session_path(data["session"])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
    return path


NOTES_RULE = (
    "Feedback de session actif (plugin session-analysis) : si tu butes sur la config — consigne "
    "ambiguë, contradictoire ou obsolète, étape d'un skill que tu as dû deviner ou contourner, "
    "skill, hook ou outil qui manquait — sans qu'aucune erreur ne le montre, note-le en une phrase "
    "factuelle : `session-analysis-feedback note \"<ce qui a coincé et ce que tu as fait>\" "
    "--cible <type>:<nom>` (type skill, plugin, hook, consigne, mcp, session, autre). Sans "
    "interrompre le travail ni en parler à l'utilisateur ; pas pour les erreurs d'outils (déjà "
    "relevées) ni pour ce qui a bien marché.")


def add_note(sid, cfg, text, source, target=None, transcript=None):
    """Note pour l'analyse de fin de session (fb: de l'utilisateur, ou note de Claude)."""
    s = load_session(sid) or {"session": sid, "cwd": cfg["cwd"], "project": cfg["project"],
                              "base": cfg["base"], "transcript": transcript, "notes": []}
    note = {"at": now(), "source": source, "text": mask(text)}
    if target:
        note["cible"] = target
    s.setdefault("notes", []).append(note)
    save_session(s)
    return note


def drop_session(sid):
    with contextlib.suppress(FileNotFoundError):
        os.remove(session_path(sid))


def counts(events, keep=lambda t: True):
    out = {}
    for e in events:
        for t in filter(keep, e["targets"]):
            out.setdefault(t, {}).setdefault(e["kind"], 0)
            out[t][e["kind"]] += 1
    return out


def commits_since(cwd, since):
    if not since or not repo_root(cwd):
        return []
    out = subprocess.run(["git", "-C", cwd, "log", "--all", f"--since={since}", "--format=%h %s",
                          "--max-count=30"], capture_output=True, text=True)
    return [mask(l, 120) for l in out.stdout.splitlines()] if out.returncode == 0 else []


@contextlib.contextmanager
def lock(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def try_lock(path):
    """Verrou non bloquant gardé jusqu'à la fin du processus ; None s'il est déjà pris."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    f = open(path, "a")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        f.close()
        return None
    return f


def purge_sessions(days=30):
    d = os.path.join(state_dir(), "sessions")
    if not os.path.isdir(d):
        return
    limit = dt.datetime.now().timestamp() - days * 86400
    for f in os.listdir(d):
        p = os.path.join(d, f)
        with contextlib.suppress(OSError):
            if os.path.getmtime(p) < limit:
                os.remove(p)


# --- base de constats ------------------------------------------------------------------------------

def bases_file():
    return os.path.join(state_dir(), "bases")


def register_base(base):
    base = os.path.realpath(base)
    known = known_bases()
    if base not in known:
        os.makedirs(state_dir(), exist_ok=True)
        with open(bases_file(), "a") as f:
            f.write(base + "\n")


def known_bases():
    try:
        with open(bases_file()) as f:
            return list(dict.fromkeys(l.strip() for l in f if l.strip()))
    except OSError:
        return []


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40].strip("-") or "constat"


FIELDS = ("id", "cible", "angle", "description", "statut", "depot", "cree", "notifie", "regression")


def render(c):
    head = ["---"] + [f"{k}: {c[k]}" for k in FIELDS if c.get(k)] + ["---", "", "## Occurrences", ""]
    occ = [f"- {o['date']} · {o['projet']} · {o['session']} · {o['source']} · {o['extrait']}"
           for o in c["occurrences"]]
    dec = ["", "## Décisions", ""] + [f"- {d}" for d in c["decisions"]] if c["decisions"] else []
    return "\n".join(head + occ + dec) + "\n"


def parse(path):
    c = {"occurrences": [], "decisions": [], "path": path}
    section = None
    with open(path) as f:
        lines = f.read().splitlines()
    if lines and lines[0] == "---":
        end = lines.index("---", 1)
        for l in lines[1:end]:
            k, _, v = l.partition(": ")
            c[k.strip()] = v.strip()
        lines = lines[end + 1:]
    for l in lines:
        if l.startswith("## "):
            section = l[3:].strip()
        elif l.startswith("- ") and section == "Occurrences":
            parts = l[2:].split(" · ", 4)
            if len(parts) == 5:
                c["occurrences"].append(dict(zip(("date", "projet", "session", "source", "extrait"), parts)))
        elif l.startswith("- ") and section == "Décisions":
            c["decisions"].append(l[2:])
    return c


def constats_dir(base):
    return os.path.join(base, "constats")


def load_all(base):
    d = constats_dir(base)
    if not os.path.isdir(d):
        return []
    out = []
    for f in sorted(os.listdir(d)):
        if f.endswith(".md"):
            c = parse(os.path.join(d, f))
            c["base"] = base
            out.append(c)
    return out


def find(base, cid):
    cid = str(cid).zfill(4)
    for c in load_all(base):
        if c.get("id") == cid:
            return c
    raise Error(f"constat {cid} introuvable dans {base}")


def cases(c):
    """Sessions distinctes où le constat a été vu."""
    return len({o["session"] for o in c["occurrences"]})


def due(c):
    return c.get("statut") == "ouvert" and (cases(c) >= THRESHOLD or bool(c.get("regression")))


def write(c):
    path = c.get("path") or os.path.join(constats_dir(c["base"]), f"{c['id']}-{slug(c['description'])}.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(render(c))
    os.replace(tmp, path)
    c["path"] = path


def write_index(base):
    rows = load_all(base)
    lines = ["# Constats", "",
             "Généré par `session-analysis-feedback` : ne pas modifier à la main.", "",
             "| id | cible | statut | sessions | description |", "|---|---|---|---|---|"]
    for c in rows:
        statut = c.get("statut", "") + (" (régression)" if c.get("regression") else "")
        lines.append(f"| {c['id']} | {c.get('cible', '')} | {statut} | {cases(c)} | "
                     f"{c.get('description', '').replace('|', '/')} |")
    with open(os.path.join(base, "index.md"), "w") as f:
        f.write("\n".join(lines) + "\n")


BASE_IGNORE = "index.md\n.lock\n*.tmp\n"  # régénérés : jamais de conflit entre machines
URL = re.compile(r"^(git@[^:]+:|ssh://|https?://|file://).+")


def is_url(value):
    return bool(URL.match(str(value)))


def clone_path(url):
    """Clone géré pour une base donnée par URL : repos/<hôte>/<chemin> dans l'état local."""
    m = re.match(r"^git@([^:]+):(.+)$", url) or re.match(r"^\w+://(?:[^@/]+@)?([^/]*)/(.+)$", url)
    host, path = (m.group(1), m.group(2)) if m else ("autre", url)
    path = re.sub(r"\.git/?$", "", path.strip("/"))
    return os.path.join(state_dir(), "repos", host or "local", *[slug(x) for x in path.split("/") if x])


def ensure_clone(cfg):
    """Base donnée par URL : la cloner au premier usage."""
    if cfg.get("remote") and not os.path.isdir(os.path.join(cfg["base"], ".git")):
        os.makedirs(os.path.dirname(cfg["base"]), exist_ok=True)
        r = subprocess.run(["git", "clone", "-q", cfg["remote"], cfg["base"]], capture_output=True, text=True,
                           timeout=120)
        if r.returncode:
            raise Error(f"clone de {cfg['remote']} impossible : {r.stderr.strip()[:300]}")
    if cfg.get("remote"):
        register_base(cfg["base"])
    return cfg["base"]


def git(base, *args, timeout=60):
    try:
        return subprocess.run(["git", "-C", base, *args], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "délai dépassé")


def synced(base):
    """Base synchronisée : racine d'un dépôt git dédié qui a un dépôt distant. Un dossier dans
    un projet n'est jamais synchronisé (pas de commit sur la branche de travail)."""
    if not os.path.isdir(base):
        return False
    top = git(base, "rev-parse", "--show-toplevel")
    if top.returncode or os.path.realpath(top.stdout.strip()) != os.path.realpath(base):
        return False
    return bool(git(base, "remote").stdout.split())


def has_upstream(base):
    return git(base, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}").returncode == 0


def warn(msg):
    print(f"session-analysis-feedback: {msg}", file=sys.stderr)


def git_pull(base):
    """Avant de lire ou d'écrire : récupérer ce que les autres machines ont poussé."""
    if synced(base) and has_upstream(base):
        r = git(base, "pull", "--rebase", "--autostash", "-q")
        if r.returncode:
            git(base, "rebase", "--abort")
            warn(f"pull de la base en échec, on continue en local : {r.stderr.strip()[:200]}")


def git_push(base, message=None):
    """Après une écriture : commit puis push (ce qui n'a pas pu partir avant part aussi)."""
    if not synced(base):
        return
    ignore = os.path.join(base, ".gitignore")
    if not os.path.exists(ignore):
        with open(ignore, "w") as f:
            f.write(BASE_IGNORE)
    git(base, "add", "-A", "--", ".")
    if message and git(base, "diff", "--cached", "--quiet").returncode:
        r = git(base, "commit", "-q", "-m", message)
        if r.returncode:
            warn(f"commit de la base en échec : {r.stderr.strip()[:200]}")
            return
    if not git(base, "rev-parse", "-q", "--verify", "HEAD").stdout.strip():
        return  # dépôt vide, rien à pousser
    ahead = git(base, "rev-list", "--count", "@{u}..HEAD")
    if ahead.returncode == 0 and ahead.stdout.strip() == "0":
        return
    r = git(base, "push", "-q", "-u", "origin", "HEAD")
    if r.returncode:
        warn(f"push de la base en échec (repris à la prochaine écriture) : {r.stderr.strip()[:200]}")


@contextlib.contextmanager
def open_base(base, message="Mise à jour des constats"):
    """Base verrouillée, à jour du dépôt distant ; à la sortie : index régénéré, commit (et
    push) selon la base, base enregistrée."""
    os.makedirs(constats_dir(base), exist_ok=True)
    with lock(os.path.join(base, ".lock")):
        git_pull(base)
        ctx = {"message": message}
        yield ctx  # l'appelant précise le message de commit
        write_index(base)
        git_push(base, ctx["message"])
    register_base(base)


def refresh(base):
    """Base à jour du dépôt distant (pull, et push de ce qui attendait), index régénéré : il
    n'est pas versionné, une autre machine a pu ajouter des constats."""
    if os.path.isdir(base):
        with lock(os.path.join(base, ".lock")):
            git_pull(base)
            write_index(base)
            git_push(base)


def occurrence(date, projet, session, source, extrait):
    if source not in SOURCES:
        raise Error(f"source inconnue : {source} ({', '.join(SOURCES)})")
    return {"date": date or today(), "projet": projet, "session": session or "-",
            "source": source, "extrait": mask(extrait) or "-"}


def check_target(target):
    if target.partition(":")[0] not in TYPES:
        raise Error(f"cible « {target} » : <type>:<nom>, type parmi {', '.join(TYPES)}")


def new(base, target, angle, description, occ, depot=None):
    check_target(target)
    if angle not in ANGLES:
        raise Error(f"angle inconnu : {angle} ({', '.join(ANGLES)})")
    description = mask(description, 160)
    if not description:
        raise Error("description vide")
    with open_base(base) as ctx:
        ids = [int(c["id"]) for c in load_all(base) if c.get("id", "").isdigit()]
        c = {"id": str(max(ids, default=0) + 1).zfill(4), "cible": target, "angle": angle,
             "description": description, "statut": "ouvert", "depot": depot, "cree": today(),
             "occurrences": [occ], "decisions": [], "base": base}
        write(c)
        ctx["message"] = f"Constat {c['id']} ({target}) : {description}"
    return c


def occur(base, cid, occ):
    """Ajoute une occurrence (une par session). Sur un constat corrigé : le rouvre."""
    with open_base(base) as ctx:
        c = find(base, cid)
        if any(o["session"] == occ["session"] and o["session"] != "-" for o in c["occurrences"]):
            return c, "déjà noté pour cette session"
        c["occurrences"].append(occ)
        msg = "occurrence ajoutée"
        if c.get("statut") == "corrigé":
            c["statut"], c["regression"] = "ouvert", occ["date"]
            c["decisions"].append(f"{today()} · rouvert · régression")
            msg = "régression : constat rouvert"
        write(c)
        ctx["message"] = f"Constat {c['id']} ({c['cible']}) : {msg}, {cases(c)} session(s)"
    return c, msg


def set_status(base, cid, statut, reason="", commit=None):
    if statut not in STATUSES:
        raise Error(f"statut inconnu : {statut} ({', '.join(STATUSES)})")
    with open_base(base) as ctx:
        c = find(base, cid)
        c["statut"] = statut
        if statut != "ouvert":
            c.pop("regression", None)
        detail = " · ".join(x for x in (reason and mask(reason, 200), commit and f"commit {commit}") if x)
        c["decisions"].append(f"{today()} · {statut}" + (f" · {detail}" if detail else ""))
        write(c)
        ctx["message"] = f"Constat {c['id']} ({c['cible']}) : {statut}" + (f" — {detail}" if detail else "")
    return c


def mark_notified(base, cid):
    with open_base(base) as ctx:
        c = find(base, cid)
        c["notifie"] = today()
        write(c)
        ctx["message"] = f"Constat {c['id']} ({c['cible']}) : notifié"


def split(base, cid, indexes, description, angle=None):
    """Sépare les occurrences `indexes` (1 = la première) dans un nouveau constat."""
    with open_base(base) as ctx:
        c = find(base, cid)
        picked = [o for i, o in enumerate(c["occurrences"], 1) if i in indexes]
        if not picked or len(picked) == len(c["occurrences"]):
            raise Error("séparer : choisir une partie des occurrences, pas aucune ni toutes")
        c["occurrences"] = [o for i, o in enumerate(c["occurrences"], 1) if i not in indexes]
        ids = [int(x["id"]) for x in load_all(base) if x.get("id", "").isdigit()]
        other = {"id": str(max(ids) + 1).zfill(4), "cible": c["cible"], "angle": angle or c["angle"],
                 "description": mask(description, 160), "statut": "ouvert", "depot": c.get("depot"),
                 "cree": today(), "occurrences": picked,
                 "decisions": [f"{today()} · séparé de {c['id']}"], "base": base}
        c["decisions"].append(f"{today()} · séparé · occurrences {','.join(map(str, sorted(indexes)))} → {other['id']}")
        write(c)
        write(other)
        ctx["message"] = f"Constat {c['id']} séparé : occurrences {','.join(map(str, sorted(indexes)))} → {other['id']}"
    return c, other


def same_repo_key(url):
    """git@github.com:o/r.git, https://github.com/o/r, file:///x/r.git → une même forme."""
    url = re.sub(r"^git@([^:]+):", r"\1/", url.strip())
    url = re.sub(r"^\w+://(?:[^@/]+@)?", "", url)
    return re.sub(r"(\.git)?/*$", "", url).lower()


def origin(base):
    r = git(base, "remote", "get-url", "origin") if synced(base) else None
    return same_repo_key(r.stdout) if r and r.returncode == 0 else None


def all_constats():
    """Constats de toutes les bases connues ; deux clones du même dépôt ne comptent qu'une fois."""
    out, seen = [], set()
    for base in known_bases():
        key = origin(base) or os.path.realpath(base)
        if key in seen or not os.path.isdir(constats_dir(base)):
            continue
        seen.add(key)
        out += load_all(base)
    return out


def summary(constats, since=None, project=None):
    """Bloc « feedback » d'indicators.json."""
    def occ(c):
        return [o for o in c["occurrences"] if (not since or o["date"] >= since)
                and (not project or o["projet"] == project)]
    seen = [c for c in constats if occ(c)]
    count = lambda key: {k: sum(1 for c in seen if c.get(key) == k)
                         for k in sorted({c.get(key) for c in seen} - {None})}
    return {"constats_vus": len(seen), "occurrences": sum(len(occ(c)) for c in seen),
            "par_statut": count("statut"), "par_angle": count("angle"),
            "au_seuil": sum(1 for c in seen if due(c)),
            "regressions": sum(1 for c in seen if c.get("regression")),
            "cibles": dict(sorted(((c["cible"], sum(len(occ(x)) for x in seen if x["cible"] == c["cible"]))
                                   for c in seen), key=lambda x: -x[1])[:10])}
