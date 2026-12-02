---
name: analyze
description: Classe les problèmes d'une session terminée dans la base de constats (skills, plugins, hooks, consignes, MCP observés) — lancé en arrière-plan par le hook SessionEnd, sans question
argument-hint: "<identifiant de session>"
disable-model-invocation: true
allowed-tools: Bash(session-analysis-feedback:*)
---

Arguments : `$ARGUMENTS`

Tu tournes **en arrière-plan, sans utilisateur** (`claude -p`, lancé par le hook
`SessionEnd`) : ne pose aucune question, ne modifie aucun fichier, n'utilise que
`session-analysis-feedback`. But : ranger ce qui a posé problème dans la session terminée
dans la base de constats, pour que les problèmes qui reviennent soient reconnus.

## 1. Lire la session

```
session-analysis-feedback extract <session>
```

En-tête (projet, dossier, base), notes de l'utilisateur (`fb:`) et de Claude pendant la
session (ce qui a coincé sans erreur), événements notables
(erreurs et refus d'outils, refus de hook, interruptions) avec leurs cibles, marquées
**observé** ou non, compteurs, skills lancés, messages de l'utilisateur, commits, puis
l'index des constats existants. Pas d'état local : le dire et s'arrêter.

## 2. Trouver les observations

Une observation est un **problème** (ou un manque) sur une cible observée, appuyé sur un
fait de la session. Sources :

- les événements **observés** — un échec de commande ordinaire (fichier absent, test
  rouge) n'est pas un problème de config : l'écarter ;
- les notes `fb:` de l'utilisateur, quelle que soit leur cible : elles comptent toujours
  (source `utilisateur`) ;
- les notes de Claude pendant la session (source `claude`) : consigne ambiguë, étape
  devinée, outil qui manquait. Les vérifier dans les messages et les événements ; une note
  qui ne tient pas (la consigne était claire, le travail a été refait pour une autre raison)
  s'écarte ;
- les messages de l'utilisateur qui corrigent Claude pendant un skill observé (« non »,
  « pas ça », consigne répétée, étape refaite).

Les juger selon six angles : **déclenchement** (utilisé quand il fallait, hook qui refuse à
tort), **résultat** (fait du premier coup, ou corrigé et refait), **friction** (refus,
questions en trop, permissions, tours perdus), **consignes** (suivies, contournées,
contradictoires, obsolètes), **outillage** (MCP ou outil en échec, repli sur Bash),
**manques** (ce qui mériterait un skill, un hook, une consigne).

Cible : `<type>:<nom>` avec type `skill`, `plugin`, `hook`, `consigne`, `mcp`, `session`
ou `autre` (`skill:git-nav:pr`, `hook:build-brief`, `consigne:AGENTS.md`). Au plus 6
observations ; ce qui a bien marché ne se note pas. Une observation par problème et par
session : trois refus identiques dans la session font une seule observation.

## 3. Classer

Pour chaque observation, chercher dans l'index un constat qui décrit **le même problème** :
même cible et même cause, pas seulement la même cible (« build-brief refuse `--version` »
et « build-brief refuse `--stop` » sont deux constats). Ouvrir un constat
(`session-analysis-feedback show <id> --base <base>`) seulement pour trancher entre deux
candidats.

- Trouvé : `session-analysis-feedback occur <id> --base <base> --session <session>
  --source claude|utilisateur --projet <projet> --extrait "<fait de cette session>"`.
- Sinon : `session-analysis-feedback new --base <base> --cible <cible> --angle <angle>
  --description "<problème>" --session <session> --source claude|utilisateur
  --projet <projet> --cwd <dossier de la session> --extrait "<fait de cette session>"`.

La **description** sert à reconnaître le problème les prochaines fois : courte (une ligne),
générale (sans détail propre à cette session), le problème et pas sa solution. L'**extrait**
est le fait de cette session (commande, message d'erreur, phrase de l'utilisateur), court ;
le script masque les secrets et coupe à 300 caractères.

## 4. Finir

```
session-analysis-feedback done <session>
session-analysis-feedback notify-due
```

`done` supprime l'état local de la session ; `notify-due` notifie les constats arrivés au
seuil (3 sessions, ou régression d'un constat corrigé). Terminer par une ligne par
observation : constat (nouveau ou existant), cible, description.
