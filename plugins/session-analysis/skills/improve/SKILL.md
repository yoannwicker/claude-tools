---
name: improve
description: Corriger un constat récurrent de la base (skill, plugin, hook, consigne, MCP) dans le dépôt de la cible — proposer, corriger sur accord, commit, constat marqué corrigé
argument-hint: "<id> [--base <dossier>]"
disable-model-invocation: true
allowed-tools: Bash(session-analysis-feedback:*)
---

Arguments : `$ARGUMENTS`

Corriger le problème décrit par un constat de la base, là où vit sa cible. Rien n'est
modifié sans l'accord de l'utilisateur.

## 1. Le constat et le dépôt

`session-analysis-feedback show <id> [--base <base>]` : cible, angle, description,
occurrences (extraits), décisions passées.

Le dossier courant doit être dans le dépôt de la cible (`depot` du constat, même dépôt
principal). Sinon : le dire, et proposer `session-analysis-feedback open <id> [--base
<base>]` (session ouverte sur le bon dépôt) ; s'arrêter. Constat qui n'est plus ouvert : le
dire et demander s'il faut continuer.

## 2. Comprendre

Trouver ce qui produit le problème : le `SKILL.md` du skill, le script du hook, la
consigne (`AGENTS.md`, `CLAUDE.md`, doc citée), la config du plugin ou du MCP. Relire chaque
occurrence avec ce code ou ce texte en tête : la cause est-elle la même partout ? Si non, le
dire et proposer de séparer le constat (`/session-analysis:feedback <id>`, **Séparer**).

## 3. Proposer

Présenter : la cause, la correction (quoi, où, pourquoi elle règle chaque occurrence), ce
qu'elle pourrait casser ailleurs (autres projets qui utilisent la cible), et la doc à mettre
à jour selon les consignes du dépôt. Puis `AskUserQuestion` (header « Correction ») :
**Appliquer** / **Ajuster** (l'utilisateur dit quoi, on repropose) / **Annuler**.

Annuler : proposer de reporter ou rejeter le constat (`session-analysis-feedback status <id>
reporté|rejeté --raison "…"`), et s'arrêter.

## 4. Corriger

Faire la correction et sa doc en suivant les consignes du dépôt (branche, message de commit,
tests). Lancer les tests concernés s'il y en a. Commiter (montrer le message) : l'accord
donné à **Appliquer** vaut pour ce commit, pas pour le push, qui reste à demander.

Puis :

```
session-analysis-feedback status <id> corrigé --commit <dépôt>@<sha court> --raison "<la correction en une ligne>" [--base <base>]
```

Une nouvelle occurrence rouvrira le constat (régression) et l'annoncera aussitôt.

Terminer par : correction faite, commit, push fait ou non, et constat passé à corrigé.
