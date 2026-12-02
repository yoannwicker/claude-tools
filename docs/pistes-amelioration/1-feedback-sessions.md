# Feedback des sessions : constats récurrents sur la config

- **Statut** : en cours (codé, branche `plan/session-feedback` ; reste l'essai sur quelques jours d'usage réel)
- **Origine** : idée d'un collègue (2026-10-28), conception arrêtée le 2026-11-30

## Constat

`/session-analysis:report` et `:session` mesurent l'usage en chiffres (AgentsView), mais ne
disent pas quel skill, plugin, hook, consigne ou MCP pose problème, ni si c'est un problème
qui revient. Une première version (branche `feat/session-feedback`, non mergée) notait des
retours à la demande, session par session : il fallait penser à la lancer, valider chaque
session, et elle comptait par cible, ce qui ne dit pas si c'est **le même** problème.

Le skill `retrospective` de `petsitter-harnessed` fait le point à la main et corrige tout de
suite, ce qui marche quand les cibles sont dans le dépôt de la session. Ici elles sont
souvent ailleurs (un hook de `claude-tools` observé dans `petsitter`), et corriger dès le
premier cas, c'est corriger un cas isolé.

## Proposition

Recueillir sans effort ni coût par tour, classer automatiquement, et ne solliciter
l'utilisateur que sur un problème avéré : **3 cas identiques**.

```
session ─ événement notable sur une cible observée ? ── non ──→ rien n'est écrit
              │ oui
              ▼
   sessions/<id>.json (marqueur, compteurs)                    toujours local, temporaire
              │ fermeture → analyse en arrière-plan (sans hooks, sans transcript, verrouillée)
              ▼
   classement : lit index.md → ajoute une occurrence à un constat, ou en crée un
              │ puis supprime sessions/<id>.json
              ▼
   constats/<id>.md ── 3 cas sur un constat ouvert ? ── non ──→ on attend
              │ oui
              ▼
   notification (clic) + rappel au démarrage suivant
   Ouvrir → session improve │ Reporter → prochain rapport │ Rejeter → rapport │ Séparer
```

### Décisions

| Sujet | Décision |
|---|---|
| Activation | Désactivé par défaut. `.session-analysis.json` du projet > `~/.session-analysis.json` ; cible exacte (`skill:git-nav:pr`) > plugin (`plugin:git-nav`) > `"*"` (même convention que les watchers). Cible absente de la config : non observée. |
| Sources | Transcript et commits de la session (`git log --since=<début du transcript>`). Plus d'AgentsView pour le feedback (le rapport le garde). |
| Pendant la session | Hooks sans LLM. `sessions/<id>.json` créé seulement au premier événement notable ; session sans histoire : rien d'écrit. |
| Notes `fb:` | Message préfixé `fb:` noté sans être envoyé à Claude, si la session est concernée (projet activé ou cible activée utilisée) ; sinon refusé avec une ligne d'explication. Classé comme les autres observations, marqué « de l'utilisateur ». |
| Fermeture | `claude -p` en arrière-plan, seulement si la session est marquée, classe les observations dans la base de constats. |
| Reconnaître un constat | L'analyse ne charge que `index.md` (descriptions courtes) ; elle n'ouvre un constat que pour trancher entre deux candidats. Les descriptions ne sont **pas** injectées dans les sessions normales. |
| Seuil | 3 occurrences sur un constat **ouvert** : notification desktop (clic → session d'amélioration) + rappel au démarrage suivant si ignorée. |
| Au seuil | **Ouvrir** (session `improve` dans le dépôt de la cible) / **Reporter** (reproposé au prochain rapport) / **Rejeter** (raison notée, reprise dans le rapport avec les nouvelles occurrences) / **Séparer** (mal classé : ce ne sont pas les mêmes problèmes). |
| Régression | Une occurrence sur un constat corrigé le rouvre (« revenu après le commit … »). |
| Angles | Les 6 communs : déclenchement, résultat, friction, consignes, outillage, manques. |
| Stockage | `sessions/<id>.json` : toujours `~/.local/state/session-analysis/sessions/`. Base de constats : par défaut `~/.local/state/session-analysis/`, déplaçable (et commitable) par `.session-analysis.json`. |
| Extraits | Dans les constats (pour en profiter ailleurs si la base est commitée) : 300 caractères au plus, secrets masqués. |
| Anti-boucle | La session d'analyse porte `SESSION_ANALYSIS_ANALYZING=1` (tous les hooks du plugin sortent aussitôt), tourne avec `--no-session-persistence` ; verrou par session et verrou sur la base. |

### Stockage

```
~/.local/state/session-analysis/
├── sessions/<id>.json          marqueur, compteurs, observations brutes ; jamais déplacé
├── bases                       liste des bases connues (toutes lues pour le seuil et le rapport)
├── index.md                    base par défaut : généré par le script, une ligne par constat
└── constats/<id>-<slug>.md     un fichier par constat
```

```markdown
---
id: 0007
cible: hook:build-brief
angle: friction
description: refuse `./gradlew --version`, pourtant autorisé par la consigne
statut: ouvert          # ouvert · reporté · rejeté · corrigé
---
## Occurrences
- 2026-11-24 · petsitter_harnessed · 47dadbd2 · utilisateur|claude · « extrait »
## Décisions
- 2026-11-30 · rejeté · « refus voulu »
```

Le script est le seul à écrire dans la base (format stable, index régénéré, verrou).

`.session-analysis.json` :

```json
{
  "feedback": {
    "enabled": "on",
    "targets": { "*": "off", "plugin:git-nav": "on", "hook:build-brief": "on" },
    "base": "docs/feedback"
  }
}
```

`enabled` (le projet est-il observé), `targets` (quoi observer), `base` (où ranger les
constats, relatif au dossier du fichier). Dans `~/.session-analysis.json`, `projects` en plus
(`{"*": "off", "claude_tools": "on"}`).

### Skills et scripts

| Élément | État | Rôle |
|---|---|---|
| `bin/session-analysis-feedback` | refondu (v1 : journal JSONL) | Config (résolution précis > général), base de constats (`new`, `occur`, `status`, `decide`, `split`, `index`, `list`, `due` pour les constats au seuil), extrait d'une session pour l'analyse (`extract`). Seul à écrire dans la base. |
| `bin/session-analysis-hook` | nouveau | Hooks sans LLM : marque, compte, `fb:`, lance l'analyse, rappel au démarrage. |
| `/session-analysis:analyze <session>` | nouveau | En arrière-plan : classe les observations, sans question. |
| `/session-analysis:feedback` | refondu | Présente les constats au seuil : Ouvrir / Reporter / Rejeter / Séparer. Ouvert par la notification ou le rappel. |
| `/session-analysis:improve <constat>` | nouveau | Dans le dépôt de la cible : propose une correction, corrige sur accord, commit, statut corrigé. |
| `/session-analysis:config` | nouveau | Règle activation, cibles et emplacement de la base dans `.session-analysis.json` (projet ou `~`). |
| `/session-analysis:report` | modifié | Section *Retours* depuis la base. |
| `/session-analysis:session` | inchangé | Cite les constats auxquels la session a ajouté une occurrence. |

## Plan d'implémentation

Une branche, un commit par étape, doc dans le même commit (`AGENTS.md`). Reprendre de
`feat/session-feedback` la recherche de `.session-analysis.json` (dépôt principal même
depuis un worktree, puis `~`) et le nom de projet (`project_of`), puis supprimer cette
branche.

1. **Config et base de constats.** `session-analysis-feedback` : résolution de la config
   (projet > `~`, cible > plugin > `"*"`, défaut off), base (fichiers Markdown à front matter,
   verrou `fcntl`, ids croissants, index régénéré, masquage des secrets et coupe à 300
   caractères), commandes `new`, `occur`, `status`, `decide`, `split`, `index`, `list`,
   `due`, registre `bases`. Tests `plugins/session-analysis/tests/feedback.test.py` (HOME de
   test). Skill `/session-analysis:config`.
2. **Hooks de capture.** `hooks/hooks.json` (`SessionStart`, `Stop`, `PostToolUseFailure`,
   `PermissionDenied`, `UserPromptSubmit`, `SessionEnd`) → `session-analysis-hook <événement>`,
   qui lit le JSON du hook sur l'entrée standard et sort aussitôt si
   `SESSION_ANALYSIS_ANALYZING` est posé ou si rien n'est activé. Attribution d'un événement
   à une cible : outil `Skill` → `skill:<nom>` ; refus `PreToolUse:… [nom]` → `hook:<nom>` ;
   `mcp__plugin_<p>_…` → `plugin:<p>` ; commande Bash venant du `bin/` d'un plugin →
   `plugin:<p>` ; le reste → `session`. `Stop` relit la fin du transcript (refus de
   l'utilisateur, interruptions) depuis le dernier décalage lu. `fb:` : `decision: block`
   avec une ligne de confirmation. Sous Cursor (`CURSOR_VERSION`) : rien.
3. **Analyse à la fermeture.** `SessionEnd` : si la session est marquée et non verrouillée,
   `session-analysis-feedback extract <id>` (événements, messages de l'utilisateur, commits,
   extraits masqués, borné en taille) puis, détaché,
   `SESSION_ANALYSIS_ANALYZING=1 claude -p --no-session-persistence --model sonnet
   "/session-analysis:analyze <id>"`. Skill `analyze` : 6 angles, lit `index.md`, `occur` ou
   `new` par observation, supprime `sessions/<id>.json`. Journal d'exécution dans
   `~/.local/state/session-analysis/logs/`.
4. **Seuil et décision.** `analyze` finit par `due` : constat ouvert à 3 occurrences →
   notification (clic → `/session-analysis:feedback <constat>` dans une session ouverte sur
   le projet). `SessionStart` : rappel des constats au seuil sans décision. Skill `feedback`
   refondu (Ouvrir / Reporter / Rejeter / Séparer). Ouverture des sessions par `gh-watch`
   (dépendance déclarée dans `plugin.json`) : exposer dans `watchlib` une ouverture de session
   et une notification utilisables sans `configure` d'un watcher (aujourd'hui liées à `S`),
   sans copie de code.
5. **Amélioration.** `/session-analysis:improve <constat>` : dépôt de la cible (plugin → son
   marketplace, skill ou consigne de projet → le projet), constat et occurrences avec
   extraits, correction proposée puis faite sur accord, commit, `status corrigé --commit`.
6. **Rapport.** `/session-analysis:report` : section *Retours* depuis toutes les bases
   connues (ouverts, au seuil, reportés, rejetés avec raison et nouvelles occurrences,
   corrigés, régressions) ; bloc `feedback` d'`indicators.json` calculé depuis la base (par
   statut, angle, cible) ; `docs/README.md` : le premier rapport qui l'a le signale dans
   *Méthode*.
7. **Doc.** `CLAUDE-CODE.md` (sous-section `session-analysis` : config, hooks, base, skills,
   anti-boucle, dépendance `gh-watch`, ligne **Fichiers**), `README.md` (*Au quotidien*,
   *Structure*), descriptions de `plugin.json` et `marketplace.json`.

## Réalisation

Doc : [CLAUDE-CODE.md, *Feedback de session*](../../CLAUDE-CODE.md#feedback-de-session).
Écarts au plan :

- **Hooks** : seulement `SessionStart`, `UserPromptSubmit` et `SessionEnd`. Le transcript
  contient déjà erreurs, refus et interruptions : relu une fois à la fermeture, il remplace
  `Stop`, `PostToolUseFailure` et `PermissionDenied`, et rien n'est écrit pendant la session
  (ni décalage de lecture, ni `HEAD` : les commits se retrouvent par `--since` le début du
  transcript).
- **Seuil** : 3 **sessions** distinctes (une occurrence par session), pour qu'un même
  problème répété dans une session ne compte qu'une fois ; une régression est annoncée tout
  de suite.

- **Notes de Claude** (ajout, 2026-12-02) : le transcript ne montre pas ce qui coince sans
  erreur (consigne ambiguë, étape devinée). Option `notes` (off par défaut) : une consigne
  au démarrage fait noter ces cas par Claude (`session-analysis-feedback note`), classés à la
  fermeture comme les autres observations. Contrepartie acceptée : un peu de contexte par
  session, et un Claude qui se sait observé.

- **Base synchronisée par git** (ajout, 2026-12-02) : `base` peut être l'URL d'un dépôt
  (clone géré par l'outil) ; une base qui est la racine d'un dépôt avec un dépôt distant est
  synchronisée d'office (pull avant chaque lecture ou écriture, commit et push après), un
  dossier dans un projet jamais. Utilisé avec `yoannwicker/session-feedback` (privé), réglé
  dans `~/.session-analysis.json` pour tous les projets.

## Vérification

- Tests du script sur un HOME de test : résolution de la config, création et occurrences,
  seuil, statuts, séparation, masquage, accès concurrents.
- Hooks rejoués avec des JSON d'entrée enregistrés : session sans histoire → aucun fichier ;
  refus de hook sur une cible observée → marqueur ; `fb:` dans un projet non activé → refusé.
- Analyse lancée à la main sur une vraie session marquée : constats classés, état supprimé,
  pas de nouvelle analyse déclenchée par la session d'analyse (anti-boucle).
- `./install.sh plugin session-analysis`, `status`, `plugin --remove`, `status` sur un HOME
  de test (dépendance `gh-watch` installée avec).
- Un cycle complet sur quelques jours d'usage réel : 3 cas → notification → Ouvrir → commit
  → statut corrigé ; une occurrence de plus → réouverture.

## Points à régler en route

- Le modèle de la session d'analyse (Sonnet par défaut) et la taille maximale de l'extrait :
  à ajuster sur les premières sessions réelles.
- Les rétros faites avec `retrospective` dans `petsitter-harnessed` servent à vérifier le
  seuil et les angles avant de brancher la notification (étape 4).
