---
name: config
description: Régler le feedback de session — projets observés, cibles observées (skills, plugins, hooks…), emplacement de la base de constats — dans le .session-analysis.json du projet ou de ~
argument-hint: "[ce qu'il faut régler]"
disable-model-invocation: true
allowed-tools: Bash(session-analysis-feedback:*)
---

Arguments : `$ARGUMENTS`

Le feedback de session est **désactivé par défaut**. Il se règle dans `.session-analysis.json`,
à la racine du projet (commitable, vaut pour ceux qui clonent) ou dans `~` (pour tous les
projets) ; le fichier du projet l'emporte sur celui de `~`, et dans un fichier la clé la plus
précise l'emporte (cible exacte > plugin > `"*"`). Ne jamais écrire ce fichier à la main :
passer par `session-analysis-feedback config`.

## 1. L'état actuel

`session-analysis-feedback config` : projet observé ou non, base, cibles réglées et fichiers
lus. Le montrer en trois lignes.

## 2. Ce qu'il faut régler

Partir des arguments ; sinon demander (`AskUserQuestion`, header « Réglage ») : **Observer ce
projet** / **Choisir les cibles** / **Déplacer la base** / **Rien**. Pour chaque réglage,
demander aussi la portée si elle n'est pas évidente : **ce projet** (fichier du projet) ou
**tous les projets** (`--global`).

- **Projet** : `config enabled on|off|unset [--global]` ; dans `~`, un projet précis :
  `config project <nom> on|off|unset` (nom AgentsView : `claude_tools`).
- **Cibles** : `config target <cible> on|off|unset [--global]`, cible `skill:<nom>`,
  `plugin:<nom>`, `hook:<nom>`, `consigne:<fichier>`, `mcp:<nom>`, `session`, ou `"*"` (tout
  le reste). Rien d'observé tant qu'aucune cible n'est `on` : proposer `"*"` à `on` pour
  tout observer, ou les plugins un par un.
- **Base** : `config base <dossier>|<url>|unset [--global]`. Un dossier est relatif au dossier
  du fichier (`docs/feedback` dans un projet). Une URL de dépôt git (GitHub, GitLab ; dépôt
  privé : les extraits viennent des conversations) est clonée par l'outil et synchronisée
  (pull, commit, push à chaque écriture) ; un dossier racine d'un dépôt git avec un dépôt
  distant aussi ; un dossier dans un projet, jamais (l'utilisateur commite). L'état des sessions en cours reste toujours local
  (`~/.local/state/session-analysis/sessions/`) ; seule la base se déplace. Les constats
  déjà notés ne sont pas déplacés : le dire.
- **Notes de Claude** : `config notes on|off|unset [--global]` (`off` par défaut). Actives,
  Claude reçoit au démarrage des sessions du projet une consigne courte : noter, avec
  `session-analysis-feedback note`, ce qui coince sans laisser d'erreur (consigne ambiguë,
  étape d'un skill devinée, outil qui manquait). Le seul moyen de voir ces problèmes
  silencieux ; en contrepartie, quelques lignes de contexte par session et un Claude qui se
  sait observé.
- **Modèle** de l'analyse de fin de session : `config model <modèle> [--global]` (`sonnet`
  par défaut).

## 3. Fin

Remontrer `session-analysis-feedback config`. Si le fichier du projet a changé, rappeler
qu'il peut être commité (il ne l'est pas d'office) ; une base dans le dépôt aussi : en cas de
conflit sur `index.md`, garder un côté, le prochain constat écrit le régénère.
