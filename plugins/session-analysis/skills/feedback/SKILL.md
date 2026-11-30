---
name: feedback
description: Décider des constats récurrents sur la config (au seuil de 3 sessions, ou régression) — ouvrir une session pour corriger, reporter au prochain rapport, rejeter avec une raison, ou séparer un constat mal classé
argument-hint: "[id] [--base <dossier>]"
disable-model-invocation: true
allowed-tools: Bash(session-analysis-feedback:*)
---

Arguments : `$ARGUMENTS`

Les constats sont classés seuls, en fin de session, par `/session-analysis:analyze`.
L'utilisateur n'intervient que sur un problème avéré : un constat **ouvert** vu dans
**3 sessions**, ou rouvert parce qu'il est revenu après une correction (**régression**).
Ce skill est lancé par la notification qui l'annonce, par le rappel du démarrage, ou à la
main.

## 1. Les constats à décider

- Un id en argument : ce constat (`--base` s'il est donné).
- Sinon : `session-analysis-feedback due --json`. Aucun : le dire (et `session-analysis-feedback
  list --all` pour voir la base) et s'arrêter.

Les traiter un par un, le plus ancien d'abord.

## 2. Présenter

`session-analysis-feedback show <id> [--base <base>]`, puis en quelques lignes : cible,
angle, description, statut (et régression : après quel commit), puis les occurrences
numérotées (date, projet, source, extrait) et les décisions passées (rejet antérieur, report).

## 3. Décider

`AskUserQuestion` (header « Constat <id> », la description dans la question) :

- **Ouvrir** — corriger maintenant, dans une session sur le dépôt de la cible ;
- **Reporter** — le reproposer au prochain `/session-analysis:report` ;
- **Rejeter** — on ne corrige pas ; demander la raison (champ libre) ;
- **Séparer** — ce ne sont pas les mêmes problèmes (classement à revoir).

Puis :

- **Ouvrir** : si le dossier courant est le dépôt de la cible (`depot` du constat, même
  dépôt principal), lire `../improve/SKILL.md` (à côté de ce skill) et en suivre les étapes
  ici. Sinon `session-analysis-feedback open <id> [--base <base>]`, qui ouvre une session
  sur ce dépôt (herdr, sinon un terminal) lancée sur ce même skill ; dire où.
- **Reporter** : `session-analysis-feedback status <id> reporté [--base <base>] --raison
  "<raison s'il y en a une>"`.
- **Rejeter** : `session-analysis-feedback status <id> rejeté [--base <base>] --raison
  "<raison>"`. Les occurrences suivantes s'ajoutent quand même ; le rapport les montre à
  côté de ce rejet.
- **Séparer** : demander quelles occurrences (numéros) décrivent un autre problème, et
  comment le décrire en une ligne ; `session-analysis-feedback split <id> --occurrences
  <n,…> --description "<problème>" [--base <base>]`. Repasser ensuite sur les deux
  constats s'ils sont encore au seuil.

Terminer par une ligne par constat : décision, et où en est la correction s'il a été ouvert.
