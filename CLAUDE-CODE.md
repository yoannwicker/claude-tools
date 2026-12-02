# Claude Code

Configuration utilisateur de Claude Code et ses plugins. Les outils hors Claude (lanceur
`cl`, extension GNOME, herdr, mise) sont dans [TOOLS.md](TOOLS.md).

**Rôle** : agent de code en terminal ; ce repo porte sa configuration utilisateur
(`~/.claude`), pas la configuration des projets (`.claude/` dans chaque repo).

**Fichiers** : `home/.claude/settings.json` (le profil de référence), `profiles/*.json` (surcharges, voir [Profils](#profils)), `home/.claude/statusline-command.sh`, `statusline-ps1.sh` ;
plugins : `.claude-plugin/marketplace.json`,
`plugins/{intellij,profiles,git-nav,gh-watch,git-tidy,notify,herdr-session,build-brief,session-analysis,review}/` (avec
leur `setup.sh`, et leur surcharge Cursor `cursor/` pour certains), `install.sh plugin` (voir
[Installation des plugins](#installation-des-plugins) et [Avec Cursor](#avec-cursor)).

**Prérequis** : `claude` installé et connecté ; `jq` et `python3` (status line) ; `gh`
authentifié (plugins [`git-nav`](#git-nav), [`git-tidy`](#git-tidy) et [`review`](#review), badge PR de la status line) ; Linux + GNOME pour
les notifications (plugin [`notify`](#notify)) ;
IntelliJ ouvert avec son serveur MCP pour les outils IDE (voir [`intellij`](#intellij)) ;
`build-brief` dans le PATH pour Gradle (plugin [`build-brief`](#build-brief)) ;
AgentsView pour l'analyse des sessions (plugin [`session-analysis`](#session-analysis), qui
l'installe).

**Installation** : `./install.sh link`, puis `./install.sh plugin <nom>…` ou
`./install.sh plugin --all` pour les plugins (voir [Installation des plugins](#installation-des-plugins)). Les fichiers d'état et de secrets restent locaux
(`~/.claude.json`, `.credentials.json`, `projects/`, `plugins/`).

## `settings.json`

`home/.claude/settings.json`, lié à `~/.claude/settings.json`, est le **profil de référence** : le
`settings.json` complet, celui de `~/.claude` sans profil, dont les profils
reprennent tout sauf ce qu'ils surchargent (voir [Profils](#profils)). Un changement fait
hors profil (`/config`, `claude plugin enable`) l'écrit donc dans le dépôt. Réglages :

- Modèle par défaut `opus` ; niveaux d'effort par modèle (`modelSettings` : `high` pour
  `claude-fable-5-1`, `medium` pour `claude-opus-5-5`) ; thème `dark`.
- `worktree.baseRef = "fresh"` : les worktrees créés par Claude partent d'une base fraîche.
- Aucun hook : ils viennent des plugins ([`notify`](#notify),
  [`herdr-session`](#herdr-session), [`intellij`](#intellij)).
- `statusLine` → `statusline-command.sh`, rafraîchie toutes les 10 s.
- `autoContinueAtUsageLimit = false`, `inputNeededNotifEnabled = true`.
- Notifications desktop : plugin [`notify`](#notify), activé dans `enabledPlugins`.

## Profils

Un **profil** est une **surcharge** du profil de référence, versionnée dans `profiles/<nom>.json` :
`{ "description": …, "enabledPlugins": { … } }`, plus au besoin `deniedMcpServers` et
`disableClaudeAiConnectors` (MCP coupés). Son `settings.json` est le profil de référence dont
chacune de ces sections est **remplacée en entier** par celle du profil ; toute autre clé est
refusée. Le bouton de `/mcp` (`disabledMcpServers`, dans `.claude.json` commun à tous les
profils) ne distingue pas les profils : couper un MCP par profil passe par
`claude-profile mcp` ou `/profile show`. Une modification commune (un
réglage, la statusline) se fait donc une fois, dans le profil de référence.

Un profil peut aussi partir d'une **base** plutôt que du profil de référence : la config que
produit l'installeur d'un autre dépôt (section `base`, voir
[Profil avec base](#profil-avec-base)).

Profils versionnés : `vidal` (base [harnais](https://github.com/softwarevidal/harnais), la
config Claude Code de l'équipe VIDAL, telle quelle : ses plugins, hooks, `CLAUDE.md`, skills
et statusline, plus les plugins de ce dépôt [`profiles`](#profiles), [`git-nav`](#git-nav), [`git-tidy`](#git-tidy), [`gh-watch`](#gh-watch), [`review`](#review), [`notify`](#notify) et [`herdr-session`](#herdr-session) ; pas `build-brief`, que harnais fournit déjà) et `lean` (tous les plugins du dépôt sauf
[`review`](#review) et `superpowers`, mais seuls les MCP `claude.ai Atlassian MCP` et
`plugin:intellij:intellij` restent allumés, les autres connecteurs claude.ai étant coupés par
url dans `deniedMcpServers`). Aucun profil par défaut à l'installation : `claude` part sur le
profil de référence (tous les plugins du dépôt).

Passer d'un profil à l'autre demande le plugin [`profiles`](#profiles) (`/profile`,
`claude-profile`).

## Status line

`statusline-command.sh` (bash + Python, lit le JSON de session sur stdin) affiche :
modèle et niveau d'effort, dossier courant, branche git avec compteurs *staged/modifiés*
(détachée → SHA court), PR GitHub ouverte sur la branche via `gh` (cache dans `/tmp`),
nom du worktree, durée de session, et `🧩 <profil>` pour une session lancée sur un profil
(dossier de `CLAUDE_CONFIG_DIR` sous `~/.claude-profiles/`). `statusline-ps1.sh` est la variante minimale
`user@host:~/chemin` (ancien PS1), à brancher dans `statusLine.command` si besoin.

**Cursor** : `setup/40-cursor.sh` branche le même script dans `~/.cursor/cli-config.json`
(clé `statusLine`, rafraîchie toutes les 10 s ; le reste du fichier, état de Cursor, n'est pas
touché), avec `STATUSLINE_AGENT=cursor` : `🧩 <profil>` seulement pour une session lancée par
[`claude-profile cursor`](#cursor-sur-un-profil) (fonction `agent`), lu dans son `HOME`
(`~/.claude-profiles/.cursor-homes/<profil>`), pas dans `CLAUDE_CONFIG_DIR` que Cursor ignore. Cursor envoie les mêmes champs que Claude sauf coût, durée, lignes modifiées et
limites d'usage, qui ne s'affichent donc pas. Il lance la commande sans shell : `env` pour la
variable et chemin absolu (pas de `~`). Vérifié avec `cursor-agent` 2026.11.19.

## Notifications desktop

Portées par le plugin [`notify`](#notify).

## Skills

Les skills `/pr`, `/br`, `/worktree` (et `branch-cleanup`, lancé par Claude après un merge) sont dans le plugin [`git-nav`](#git-nav), `/git-tidy:commits`, `:pr-sync`, `:ready` et `:approved-auto` dans [`git-tidy`](#git-tidy), `/gh-watch:auto-status`, `:board` et `:board-auto` dans [`gh-watch`](#gh-watch), `/session-analysis:report`, `:session`, `:config`, `:analyze`, `:feedback` et `:improve` dans [`session-analysis`](#session-analysis), `/review:diff`, `:pr`, `:decisions`, `:manual`, `:feedback`, `:pr-auto` et `:feedback-auto` dans [`review`](#review). Un skill
qui n'a pas sa place dans un plugin va dans `home/.claude/skills/` (relié par
`./install.sh link`).

## Plugins

Les éléments activables (MCP, consignes, mods, skills de plugin) sont des plugins de la
marketplace locale `claude-tools` : ce dépôt, déclaré par `.claude-plugin/marketplace.json`.
Une consigne passe par un plugin (hook `SessionStart`, voir [`intellij`](#intellij),
[`build-brief`](#build-brief)) plutôt que par `~/.claude/rules/`, chargé dans tous les
profils sans moyen de l'éteindre.
Ils sont installés une fois et allumés ou éteints dans `enabledPlugins` du `settings.json`,
donc par profil (voir [Profils](#profils) ; `/profile show` du plugin
[`profiles`](#profiles) pour les (dés)activer).

Un plugin est lu directement depuis `plugins/<plugin>/` : une modification y prend effet
au démarrage de session suivant ou avec `/reload-plugins`. Tests :
`claude plugin test plugins/<plugin>`.

Même gabarit pour chaque plugin : **Rôle**, **Fichiers** et **Activé dans** (profils),
**Prérequis**, l'installation hors de ce dépôt s'il s'utilise seul, puis le fonctionnement.

### Installation des plugins

Un plugin à la fois, avec ce qu'il pose hors de lui :

```
./install.sh plugin <nom>…           installe, ou met à jour s'il l'est déjà
./install.sh plugin --all            tous ceux de marketplace.json (ce que fait ./install.sh)
./install.sh plugin --remove <nom>…  désinstalle (--remove --all : tous)
./install.sh plugin                  état des plugins (aussi dans ./install.sh status)
./install.sh plugin --cursor <nom>…  et sa surcharge Cursor (--cursor --remove : la surcharge seule)
```

`--all` et `./install.sh` ne font qu'appeler l'installation de chaque plugin l'une après
l'autre : pas d'étape globale en plus. Il n'y a besoin ni de `./install.sh link` ni de
`setup/` pour installer un plugin seul. Prérequis : `claude` ≥ 2.1.287, `jq`.

Déroulé d'un appel :

1. Ménage : les liens morts vers le dépôt (restes d'anciennes installations : fichier
   déplacé de `home/` dans un plugin, lien `~/.claude/rules/…`, `~/.claude/skills/…`) sont
   retirés de `~/.claude`, `~/.claude-profiles/*`, `~/.config/shell` et `~/.local/bin`,
   ainsi que le dossier de `~/.claude` qui les contenait s'il en reste vide. Seuls ces
   liens sont visés, jamais un fichier ordinaire ni un lien vers ailleurs
   (`./install.sh link` fait le même ménage).
2. Marketplace `claude-tools` déclarée (`claude plugin marketplace add`, sinon `update`).
3. Pour chaque plugin, précédé des plugins dont il dépend (`dependencies` de son
   `plugin.json`, une fois chacun) : `claude plugin install <p>@claude-tools`, ou `update`
   s'il est installé ; puis les liens déclarés dans son `setup.sh` (un fichier ordinaire différent
   déjà en place est sauvegardé en `*.bak.<date>`) ; puis son `on_install`. Au retrait :
   `on_remove`, liens retirés s'ils pointent bien vers le plugin (sinon laissés et
   signalés), `claude plugin uninstall`, et la liste des profils (référence comprise) qui
   l'activent encore, avec la commande pour l'y éteindre. Ses dépendances restent ; une
   dépendance dont plus aucun plugin installé n'a besoin est signalée (`note`).
4. Profil de référence remis tel qu'il était : `claude plugin` écrit dans
   `~/.claude/settings.json`, donc dans `home/.claude/settings.json` versionné
   (`extraKnownMarketplaces`, `model`, entrée `enabledPlugins` retirée par `uninstall`).
   Seule exception : un plugin installé qui n'a aucune entrée dans `enabledPlugins` y est
   mis à `true`. Activer ou éteindre un plugin dans un profil reste à
   [`/profile show`](#profile) et `claude-profile plugin`.
5. Si `profiles` est installé : `claude-profile generate --all`.

`./install.sh status` (et `./install.sh plugin` sans argument) donne pour chaque plugin de
`marketplace.json` : `absent` (pas une erreur, installation à la carte), `ok` ou `UPDATE`
(un commit a touché `plugins/<p>/` depuis la version installée, le SHA du dépôt à
l'install/update), une dépendance manquante (`MISSING … dépendance`), puis l'état de ses liens (`ok`, `MISSING`, `WRONG`, `DIFF`) et ce que
signale son `on_status` (`note` : avertissement ; échec : erreur). Les liens morts vers le
dépôt sortent en `ORPHAN`. Code retour 1 si quelque chose cloche.

#### `setup.sh` d'un plugin

Ce qu'un plugin pose ou vérifie hors de lui est déclaré dans `plugins/<p>/setup.sh`,
fichier facultatif sourcé par `install.sh` (Claude Code l'ignore) :

```bash
links=(                                  # <chemin dans le plugin>  <destination>
  "bin/gpr              ~/.local/bin/gpr"
  "shell/git-tools.sh   ~/.config/shell/git-tools.sh"
)
on_install() { …; }   # facultatifs et idempotents ; ils voient $repo, $plugin_dir
on_remove()  { …; }   # et note "<message>" (avertissement affiché par status)
on_status()  { …; }   # retour non nul = erreur
```

Les liens suffisent au cas courant : pose, contrôle et retrait sont faits par
`install.sh`. Les hooks ne servent qu'à ce qui ne se ramène pas à un lien (MCP à retirer,
outil à vérifier). Pas de `setup.sh` : le plugin n'a rien hors de lui.

Un plugin qui a besoin d'un autre plugin du dépôt le déclare dans son
`.claude-plugin/plugin.json` (`"dependencies": ["gh-watch"]`) : `claude plugin install`
l'installe et l'active avec lui, et `./install.sh plugin` l'installe d'abord, liens de son
`setup.sh` compris. Un hook qui touche à systemd utilisateur vérifie que l'unité est celle
de ce `HOME` (`systemctl --user show -p FragmentPath`) : sur un HOME de test, le
gestionnaire systemd reste celui de la session.

#### Avec Cursor

Cursor (le CLI `cursor-agent` comme l'IDE, si son réglage *Include third-party Plugins, Skills,
and other configs* est actif) reprend de lui-même les plugins Claude installés et activés dans
`~/.claude/settings.json` (le profil de référence, pas les autres profils : Cursor ne lit que
celui-là, sauf lancé par [`claude-profile cursor`](#cursor-sur-un-profil)), sans réglage pour s'en
passer dans le CLI. Constaté avec `cursor-agent` 2026.11.19 :

- repris : les skills (telles quelles), les hooks `PreToolUse`, `PostToolUse`, `SessionStart`,
  `SessionEnd`, lancés avec `CLAUDE_PLUGIN_ROOT` mais avec le JSON de Cursor en entrée
  (`hook_event_name: "sessionStart"`, `cwd` vide, `workspace_roots`), et `CURSOR_VERSION` dans
  l'environnement ;
- pas repris : la sortie texte de `SessionStart` (une consigne `cat`, ignorée ; seul le JSON
  `hookSpecificOutput.additionalContext` passe), le MCP du plugin, `bin/` dans le PATH ; `Stop`,
  `UserPromptSubmit` ne sont jamais lancés par le CLI ; les mods ne s'appliquent pas.

Un plugin installé pour Claude seulement est donc vu de Cursor : ses hooks restent corrects
sous Cursor (`herdr-session` n'y fait rien, `merge-watch` de `git-nav` prend le dossier du
workspace). Ce qui manque s'ajoute par une **surcharge Cursor**, `plugins/<nom>/cursor/`,
installée seulement par `./install.sh plugin --cursor <nom>…`, qui installe d'abord le plugin
pour Claude :

- les éléments d'un plugin Cursor de `cursor/` (`hooks/hooks.json` au format Cursor, `mcp.json`,
  `rules/`, `skills/`, `agents/`, `commands/`, `.cursor-plugin/plugin.json`, sinon généré)
  copiés dans `~/.cursor/plugins/local/<nom>-cursor/` (une copie : Cursor ne charge pas un
  plugin local qui est un lien ; nom distinct de celui du plugin Claude repris), où
  `${CLAUDE_PLUGIN_ROOT}` devient le dossier du plugin dans le dépôt : scripts et textes
  servent de là ;
- `cursor/setup.sh`, au format de `setup.sh` : liens (relatifs au plugin), `on_install`,
  `on_remove`, `on_status`.

`--cursor --remove <nom>` retire la surcharge seule ; retirer le plugin Claude la retire aussi.
`./install.sh status` donne pour chaque surcharge installée `ok cursor <nom>`, ou `UPDATE`
quand elle ne se reconstruit plus à l'identique, l'état des liens de `cursor/setup.sh`, et
`WARN` si le plugin est éteint dans `~/.claude/settings.json` (Cursor ne le reprend pas). Un
dossier `<nom>-cursor` qui ne vient pas d'ici (`.claude-tools-overlay`) n'est jamais remplacé.
Pour essayer une surcharge sans l'installer : `cursor-agent --plugin-dir <dossier>`.

<a id="cursor-sur-un-profil"></a>
**Sur un profil** : `claude-profile cursor [<profil>] [arguments cursor-agent…]` (plugin
[`profiles`](#claude-profile)) lance `cursor-agent` avec pour `HOME`
`~/.claude-profiles/.cursor-homes/<profil>/`, puisque Cursor ne lit que `$HOME/.claude/settings.json` :
un profil par session, CLI seulement. Ce HOME est le vrai, en liens, sauf :

- `.claude`, lien vers le dossier du profil (`~/.claude` pour `reference`) : Cursor reprend
  les plugins Claude du profil (vérifié avec `cursor-agent` 2026.11.19) ;
- `.cursor`, le vrai en liens, sauf `plugins/local` : y sont copiées les surcharges posées
  dans `~/.cursor/plugins/local` (`./install.sh plugin --cursor`) des seuls plugins actifs du
  profil, et telles quelles les autres plugins locaux. Une surcharge doit donc être installée
  pour qu'un profil l'ait.

Cursor réécrit certains fichiers par renommage (`~/.cursor/cli-config.json`), git aussi
(`~/.gitconfig`) : ce qui remplace un lien, ou est créé dans ce HOME ou dans son `.cursor`, est
rapatrié dans le vrai (s'il y est plus récent ou absent ; à travers un lien, sa cible est
réécrite) puis le lien est remis, à la sortie et au lancement suivant. Lancé depuis une telle
session, `claude-profile` repart du vrai HOME.

Dans le terminal, `shell/claude-profile.sh` (voir [Bascule depuis une session](#bascule-depuis-une-session))
fait passer `cursor-agent` et `agent` par `claude-profile cursor` : `agent lean …` part sur
lean, `agent …` sur le profil du projet ou par défaut. Les commandes de gestion (`login`,
`logout`, `update`, `plugin`, `mcp`, `status`, `models`, `about`, `persist`, `worker`…,
`--help`, `--version`) vont droit au vrai `cursor-agent`, dans le vrai HOME ; `command
cursor-agent` contourne la fonction.

**Bascule** : comme `claude-profile run`, `claude-profile cursor` lance `cursor-agent` en
boucle, avec `CURSOR_PROFILE_SWITCH_FILE` dans l'environnement. La skill `/profile <nom>` (surcharge
Cursor de `profiles` : `./install.sh plugin --cursor profiles`) appelle `claude-profile
cursor-switch <nom>`, qui y dépose `<nom> <conversation>` (`CURSOR_CONVERSATION_ID`, posé
par Cursor dans le shell de l'agent) puis quitte `cursor-agent` (SIGTERM, une seconde plus
tard) ; la boucle relance `cursor-agent --resume <conversation>` sur `<nom>`. La conversation
est gardée : Cursor l'enregistre au fil de l'eau (vérifié avec `cursor-agent` 2026.11.22).
`/profile` seul liste les profils et celui de la session (`claude-profile cursor-current`) ;
`/profile show [<nom>]`, `/profile default [<nom>|--unset]` et `/profile project
[<nom>|--unset]` passent à `claude-profile show`, `default`, `project` (pour les sessions
suivantes). Session lancée hors de la boucle (`command cursor-agent`, IDE, `agent` d'un shell
ouvert avant l'installation de la fonction) : `cursor-switch` donne la relance manuelle
(`agent <nom> --resume <conversation>`). Vérifié en interactif avec `cursor-agent` 2026.11.22.

Mise à jour d'un plugin : rien à refaire. Les plugins Claude (`plugins/` commun aux profils,
sauf profil avec base) et les scripts des surcharges (servis depuis le dépôt) valent dès la
session suivante ; une surcharge mise à jour (`./install.sh plugin --cursor <nom>`) est
recopiée au lancement suivant de chaque profil.

| Plugin | Surcharge Cursor |
|---|---|
| [`build-brief`](#build-brief), [`intellij`](#intellij) | consigne passée par `sessionStart` (`additional_context`) ; `intellij` : MCP (`mcp.json`) |
| [`notify`](#notify) | notifications sous herdr ([Avec Cursor](#notify-avec-cursor)) |
| [`git-nav`](#git-nav), [`review`](#review) | `cursor/setup.sh` : `worktree-scan`, `review-post`, `review-map-html` liés dans `~/.local/bin` |
| [`profiles`](#profiles) | skill `/profile` : bascule de la session Cursor ([Sur un profil](#cursor-sur-un-profil)) ; le mod `/profile` de Claude est sans effet dans Cursor |
| les autres | aucune : Cursor reprend le plugin Claude tel quel (skills) |

**Hors des plugins**, ce qui diffère sous Cursor, et ce qui a été décidé :

| Élément | Sous Cursor |
|---|---|
| Reprise des sessions par herdr | intégration de herdr pour Cursor (`herdr integration install cursor`, posée par `setup/20-herdr.sh` si Cursor est là), à la place de [`herdr-session`](#herdr-session) |
| [Status line](#status-line) | le même `statusline-command.sh`, branché par `setup/40-cursor.sh` dans `~/.cursor/cli-config.json` |
| JIRA dans `git-tidy` et `review` | pas de connecteur claude.ai dans Cursor : sans MCP Atlassian configuré dans Cursor, les skills passent par `acli` s'il est connecté, sinon le disent et continuent sans le ticket JIRA (issues GitHub inchangées) |
| Profils | Cursor ne lit que le profil de référence (`~/.claude/settings.json`), jamais `CLAUDE_CONFIG_DIR` |
| Réglages (`settings.json` : modèle, permissions…) | `~/.cursor/cli-config.json`, état de Cursor non versionné (seule sa clé `statusLine` est posée par `setup/40-cursor.sh`) |
| Lanceur `cl` | `claude` seulement, pas d'équivalent voulu |
| [`session-analysis`](#session-analysis) | sessions Claude seulement, laissé de côté |
| Modes auto (`review-watch`, `tidy-watch`, `/gh-watch:board-auto`) | restent sur Claude, par choix |

### `intellij`

**Rôle** : serveur MCP IntelliJ et consigne d'usage de ses outils, ensemble.

**Fichiers** : `plugins/intellij/`. **Activé dans** : le profil de référence et `lean` (pas `vidal`, profil harnais).

**Prérequis** : IntelliJ ouvert avec le serveur MCP actif, sinon `claude mcp list` le montre
déconnecté.

**Cursor** : ni la consigne ni le MCP ne sont repris par Cursor ; la surcharge
(`./install.sh plugin --cursor intellij`, voir [Avec Cursor](#avec-cursor)) passe la consigne
par `sessionStart`, suivie de `cursor/instructions.md` (les outils y sont ceux du serveur
`plugin-intellij-cursor-intellij`), et déclare le serveur dans son `mcp.json`. Consigne
vérifiée avec `cursor-agent` ; le MCP, pas encore (IntelliJ fermé pendant l'essai).

- `.mcp.json` : serveur `intellij`, transport SSE sur `http://127.0.0.1:64342/sse`
  (plugin MCP Server d'IntelliJ). Outils exposés sous `mcp__plugin_intellij_intellij__*`.
- `instructions.md` : ces outils sont obligatoires au lieu de `grep`/`find` pour la
  recherche, le refactoring et le diff, sauf MCP injoignable, projet non ouvert dans l'IDE
  ou agent sans outils `mcp__plugin_intellij_*` ; un outil cité par une skill projet y est lu comme une
  intention, pas une obligation. Injectée dans le contexte par un hook `SessionStart` du
  plugin (`hooks/hooks.json`, au démarrage, à la reprise, après `/clear` et `/compact`) :
  un plugin ne porte ni `CLAUDE.md` ni rules.

Couper seulement le serveur dans un profil (`plugin:intellij:intellij`, voir
[`claude-profile mcp`](#claude-profile)) laisse la consigne injectée, qui citerait des outils
absents : mieux vaut éteindre le plugin entier.

`setup.sh` : `on_install` retire l'ancien serveur `intellij` de scope user
(`~/.claude.json`, ex-`setup/40-mcp.sh`) — à même URL, Claude Code garderait celui-ci et
ignorerait celui du plugin — et `on_status` le signale en erreur s'il est encore là.

### `profiles`

**Rôle** : lancer Claude sur un profil et en changer en cours de session — commande
`claude-profile` et commande `/profile`.

**Fichiers** : `plugins/profiles/` (`bin/claude-profile`, mod `/profile` dans `hooks/`,
`shell/claude-profile.sh`, `tests/`, `setup.sh`, surcharge Cursor `cursor/skills/profile/SKILL.md`) ; hors du plugin, les liens
`~/.local/bin/claude-profile` et `~/.config/shell/claude-profile.sh` posés par
`./install.sh plugin profiles`. **Activé dans** : tous les profils
(`profiles@claude-tools` doit y rester activé, sinon pas de `/profile` ; `generate` prévient).

**Prérequis** : `jq` ; pour un profil avec base, `git` et ce que demande son installeur.
Tests : `claude plugin test plugins/profiles` (mod) et `bash plugins/profiles/tests/base.test.sh`
(profils avec base, hors ligne : faux dépôt de base, faux `claude`).

**Cursor** : `claude-profile cursor` (fonctions `agent`, `cursor-agent`) lance `cursor-agent`
sur un profil, et la surcharge (`./install.sh plugin --cursor profiles`) y ajoute la skill
`/profile` (bascule de la session, `show`, `default`, `project`) (voir [Sur un profil](#cursor-sur-un-profil)).

#### Installation hors de ce dépôt

Pour utiliser le plugin seul, sans le reste de la config. `claude-profile` cherche les
profils dans `profiles/` du dépôt d'où il est lancé : passer par un clone (marketplace
locale), pas par `claude plugin marketplace add yoannwicker/claude-tools`. Le profil de référence est
son propre `~/.claude/settings.json`, tel quel.

```bash
git clone https://github.com/yoannwicker/claude-tools.git ~/claude-tools
~/claude-tools/install.sh plugin profiles   # marketplace locale, plugin, claude-profile et claude-profile.sh liés

# Premier profil : les plugins du profil de référence (~/.claude/settings.json), à adapter
claude-profile new perso "ma config"
```

Les profils `vidal` et `lean` du dépôt sont ceux de l'auteur : à supprimer ou garder comme
exemples. Ensuite, `/profile show <nom>` pour choisir ses plugins, et au besoin
`claude-profile default <nom>`. Pour que `claude` tapé à la main permette
`/profile <nom>` sans relance manuelle, charger
`~/.config/shell/claude-profile.sh` (lien posé ci-dessus) depuis `~/.bashrc` (voir
[Bascule depuis une session](#bascule-depuis-une-session)).

#### Connexion (jeton longue durée)

`switch`/`run` (donc la fonction `claude`, `cl`, les sessions des watchers ouvertes dans herdr et la reprise herdr)
passent à claude le jeton longue durée de `~/.claude-profiles/.oauth-token`
(`CLAUDE_CODE_OAUTH_TOKEN`), s'il existe et si la variable n'est pas déjà posée. Ce jeton
(`claude setup-token`, valable un an, non versionné) n'a rien à renouveler : la connexion ne se
perd plus au redémarrage ni quand des sessions de profils différents renouvellent le jeton
`/login` chacune de leur côté (lien `.credentials.json` remplacé par un fichier, jeton invalidé
pour les autres). Le profil vidal charge avec lui les réglages de l'organisation comme avec
`/login`.

Contrepartie : pas de connecteurs claude.ai (Atlassian, Drive, Docs, Meetings…). JIRA passe
alors par la CLI Atlassian `acli` (skills de [`review`](#review) et [`git-tidy`](#git-tidy)).
Pour une session avec les connecteurs : `claude-login` (fonction de
`~/.config/shell/claude-profile.sh`, ou `CLAUDE_PROFILE_LOGIN=1 claude`), sur la connexion
`/login` (à refaire si son jeton a expiré). Sans le fichier, rien ne change.

Mise en place : `claude setup-token`, puis enregistrer le jeton affiché sans qu'il passe par
l'historique : `(umask 077; read -rs t && printf '%s' "$t" > ~/.claude-profiles/.oauth-token)`.
Le jeton est visible des commandes lancées par la session (variable d'environnement) ; le
révoquer depuis les réglages du compte claude.ai.

#### Dossiers de profil

Chaque profil est généré en un dossier de config, `~/.claude-profiles/<nom>/` (non
versionné), copie de `~/.claude` où **seul `settings.json` diffère** (un profil avec base
prend aussi la config de sa base, voir [Profil avec base](#profil-avec-base)), sur lequel Claude est
lancé avec `CLAUDE_CONFIG_DIR`. Le profil de référence n'a pas de dossier : c'est `~/.claude`, sans la
variable (nom réservé `reference`).

- Contenu : un lien par entrée de `~/.claude` (dossiers liés en entier : historique
  `projects/`, `plugins/`, rules, skills…), `.claude.json` lié à `~/.claude.json`,
  `settings.json` généré : le profil de référence (`~/.claude/settings.json`) avec les
  sections de `profiles/<nom>.json` (`enabledPlugins`, et `deniedMcpServers`,
  `disableClaudeAiConnectors` s'il les porte). Régénéré à chaque lancement par `switch`/`run`, il reprend
  donc une modification du profil de référence à la session suivante. Session
  connectée, sans onboarding ni confiance redemandée ; `--continue` reprend une
  conversation commencée dans un autre profil.
- Identifiants : `.credentials.json` est un lien, mais Claude Code réécrit ses fichiers
  par renommage, ce qui peut remplacer le lien par un fichier (jetons rafraîchis dans le
  profil). À chaque génération, un tel fichier plus récent que celui de `~/.claude` le
  remplace, puis le lien est reposé.
- Verrous : les verrous-dossiers de `~/.claude` (`*.lock` créés par `mkdir`, comme
  `.oauth_refresh.lock` pendant le renouvellement du jeton) ne sont jamais reliés, et un ancien
  lien est retiré. Claude libère un verrou par `rmdir`, qui échoue sur un lien ; et des
  générations simultanées (plusieurs sessions reprises au démarrage) écrivaient un lien dans le
  verrou lié. Le verrou restait alors pris pour toujours : le jeton expiré ne se renouvelait
  plus, et le profil vidal, qui doit charger les réglages de l'organisation au démarrage,
  bloquait sur « couldn't verify your sign-in » jusqu'au `/login`. Les liens sont posés avec
  `ln -sfn`, qui remplace un lien existant au lieu d'écrire dans le dossier qu'il vise.
- Un `settings.json` modifié dans un profil (`/config`, `claude plugin enable`) est
  écrasé à la génération suivante : reporter le changement dans le profil de référence, ou dans
  `profiles/<nom>.json` pour les plugins.
- Profil par défaut, facultatif (`claude-profile default <nom>`) : nommé dans
  `~/.claude-profiles/.default`, c'est celui des nouvelles sessions lancées par
  `claude-profile run` (fonction shell `claude`, `cl`) ; une reprise par `run`
  (`--continue`, `--resume`) part elle sur le dernier profil de la conversation ; sans lui, elles partent sur le
  profil de référence.
- Profil d'un projet, facultatif (`claude-profile project <nom>`, depuis le projet) : nommé
  dans `.claude/profile.local` à la racine du projet (dépôt git, sinon dossier courant), il
  passe avant le profil par défaut pour les nouvelles sessions de `run` lancées dans le
  projet (ou un de ses sous-dossiers ; les autres worktrees du dépôt reprennent celui du
  worktree principal). Non versionné : la commande génère `.claude/.gitignore` (qui ignore
  `profile.local` et s'ignore lui-même), ou complète celui du projet s'il existe. Un nom de
  profil qui n'existe plus est signalé et ignoré. `~/.claude/settings.json` reste le lien vers le profil de référence : une session
  lancée sans passer par `run` (IDE, lanceur graphique, `command claude`, herdr) part sur
  le profil de référence ; `/profile <nom>` reste possible, avec relance manuelle.
- Migration depuis l'ancien modèle (profils complets, `~/.claude/settings.json` lien vers
  un profil généré) : `./install.sh link` relie `~/.claude/settings.json` au profil de référence ;
  tant que ce n'est pas fait, `generate` le signale.

#### Profil avec base

Un profil peut partir de la config d'un autre dépôt, telle que son installeur la produit
(ex. `vidal` et harnais), au lieu du profil de référence :

```json
{
  "description": "…",
  "base": { "repo": "<url git>", "install": "install.sh", "disabledPlugins": ["<plugin>@<marketplace>"] },
  "enabledPlugins": { "<plugin>@<marketplace>": true }
}
```

- **Base** : `claude-profile base <nom> update` clone le dépôt (ou `git pull`) dans
  `~/.claude-profiles/.bases/<nom>/repo`, puis lance `bash <install>` avec
  `HOME=~/.claude-profiles/.bases/<nom>/home` : ce que l'installeur écrit dans `~/.claude`
  (plugins, hooks, `CLAUDE.md`, skills, statusline) va dans ce HOME à part, jamais dans
  `~/.claude`. Son `settings.json` est alors retenu comme base
  (`~/.claude-profiles/.bases/<nom>/settings.json`), et ce qui a changé est affiché (plugins
  ajoutés ou retirés, réglages modifiés). Relancer `update` pour suivre le dépôt ; ses plugins
  se mettent aussi à jour seuls, si leur marketplace a l'auto-update.
- **Outils de la machine** : dans ce HOME, `.local`, `.cache`, `.npm`, `.plannotator`,
  `.sonar` sont des liens vers ceux du vrai HOME (créés au besoin), comme `.gitconfig`,
  `.ssh`, `.volta`, `.config/gh` s'ils existent. L'installeur trouve donc les outils déjà
  installés, ou les installe une seule fois pour toute la machine (dans `~/.local/bin`, déjà
  dans le PATH) ; la base ne garde que sa config (~50 Mo pour harnais). Les dépôts GitHub en
  https passent par `gh auth git-credential` pendant `update`. Pour les mises à jour
  automatiques des plugins d'un dépôt privé pendant les sessions, git doit savoir s'identifier
  seul : `gh auth setup-git`, une fois.
- **Dossier du profil** : sa config vient de la base seule — `settings.json`, et `CLAUDE.md`,
  `skills/`, `plugins/`, `hooks/`, `rules/`, `agents/`, `commands/`, `output-styles/`,
  `dev-mods/` de la base s'ils y sont, jamais ceux de `~/.claude`, plus ce que la base est seule
  à avoir (ex. `RTK.md`, `harnais/`). Le reste de `~/.claude` reste commun : identifiants,
  `.claude.json`, transcripts (`projects/`), historique, état.
- **`plugins/` réparé** : c'est un lien vers celui de la base, où les sessions du profil
  écrivent (mises à jour des plugins). S'il est devenu un vrai dossier, base et profil
  divergent, et l'installeur de la base lit une version figée (ex. un fichier du plugin
  harnais introuvable). À chaque génération et avant l'installeur de `base <nom> update`, le
  plus récent des deux (date de `installed_plugins.json`) devient le `plugins/` de la base,
  l'autre est gardé dans `~/.claude-profiles/.bases/<nom>/plugins.old` (remplacé à la
  réparation suivante), puis le lien est reposé.
- **`settings.json`** : celui de la base, plus les marketplaces ajoutées depuis pour les
  plugins du profil, les sections du profil (`deniedMcpServers`, `disableClaudeAiConnectors`)
  et les plugins :
  - **plugins de la base** : ceux que l'installeur a activés, et leurs dépendances (lues dans
    le `plugin.json` installé : une dépendance ajoutée par une mise à jour est donc active
    d'elle-même), **actifs par défaut** ; `base.disabledPlugins` liste ceux à couper ;
  - **plugins du profil** : `enabledPlugins`, comme pour un autre profil, ajoutés à ceux de la
    base ; installés dans la base (`plugins/` à part) depuis la marketplace que `~/.claude`
    connaît pour eux, à l'activation ou au `update`.
- **Serveurs MCP de la base** : ceux que l'installeur ajoute à son `~/.claude.json` (portée
  utilisateur, ex. `sonar integrate` de harnais) sont repris dans `base-mcp.json` du dossier du
  profil, que `switch`/`run` chargent (`claude --mcp-config=<fichier>`) : le `.claude.json` du profil est
  celui du vrai HOME, commun à tous les profils, ils n'y sont donc pas. Une session lancée hors de
  `claude-profile` (`CLAUDE_CONFIG_DIR` posé à la main) ne les a pas. Ils tournent avec le PATH de
  la session, pas celui de l'installeur : une commande nue doit y désigner le bon programme.
  `claude-profile show` les liste sous *MCP*, et `claude-profile mcp` les coupe comme les autres.
  Même nom qu'un serveur de `~/.claude.json` (portée utilisateur, ou locale d'un projet) : celui
  de la base l'emporte (Claude Code garde celui de `--mcp-config`, vérifié avec la 2.1.328, aussi
  face à un `.mcp.json` de projet), et la génération le signale.
- **Avertissements** à la génération : plugin du profil déjà actif dans la base (à retirer de
  `enabledPlugins`) ou pas installé, plugin de `base.disabledPlugins` que la base n'a plus,
  dépendance coupée d'un plugin actif (il ne se chargera pas).
- Base absente (`update` jamais lancé) : `generate`, `switch` et `run` sur ce profil
  échouent, avec la commande à lancer.

#### `claude-profile`

Dans Claude, le `bin/` du plugin est dans le PATH de l'outil Bash ; pour le terminal,
`./install.sh plugin profiles` la lie dans `~/.local/bin`.

- `claude-profile list` : `reference` en tête, puis les profils ; `*` sur celui de la
  session, dossier généré ou non, `par défaut` sur le profil par défaut (le profil de référence s'il
  n'y en a pas), `projet` sur celui du projet courant ;
- `claude-profile current` : profil de la session (d'après `CLAUDE_CONFIG_DIR`, sinon
  `reference`) ;
- `claude-profile default [<nom>|--unset]` : affiche le profil par défaut (`reference` s'il
  n'y en a pas), ou en fait `<nom>` (il est généré) ; `reference` ou `--unset` le retire ;
  vaut pour les nouvelles sessions de `run` ;
- `claude-profile project [<nom>|--unset]` : affiche le profil du projet courant (avec son
  fichier), ou en fait `<nom>` (il est généré ; `.claude/profile.local` et son
  `.gitignore` écrits à la racine du projet) ; `--unset` retire le fichier (et le
  `.gitignore` s'il est resté tel que généré) ; refusé dans `$HOME` ;
- `claude-profile cursor [<nom>] [arguments cursor-agent…]` : lance `cursor-agent` sur le
  profil `<nom>`, sinon celui du projet, sinon le profil par défaut, sinon le profil de
  référence (voir [Sur un profil](#cursor-sur-un-profil)) ;
- `claude-profile cursor-switch <nom>` : depuis une session lancée par `claude-profile cursor`
  (skill `/profile` de Cursor), la relance sur `<nom>` en reprenant la conversation ;
  `claude-profile cursor-current` : profil de cette session ;
- `claude-profile show [<nom>]` : ce qui est actif sur un profil (celui de la session par
  défaut) — plugins activés (`+`) ou non (`-`, ou `?` pour un plugin installé que le profil
  ne mentionne pas), avec `(référence : activé|désactivé)` quand la référence diffère ; pour un
  profil avec base, la base (dépôt, version), `plugins de la base :` (`(dépendance)`,
  `(coupé par le profil)`), puis `plugins :` ceux du profil, sans comparaison à la référence ;
  MCP actifs (`+`) ou coupés (`-`), en tête `claude.ai` pour tous les connecteurs, avec
  `(référence : …)` quand la référence diffère (serveurs : cache de `mcp-scan`, plus ceux
  des `.mcp.json` des plugins activés) ; modèle, et la liste des plugins différents du
  profil de référence ;
- `claude-profile new <nom> [description…]` : crée `profiles/<nom>.json` avec les plugins
  du profil de référence (noms réservés : `reference`, `default`, `project`, `show`, `create`,
  `stop`, `cancel`, `base`) ;
- `claude-profile plugin <nom> <plugin>@<marketplace> on|off` : active ou désactive un plugin
  dans `enabledPlugins` du profil, puis le régénère ; `reference` l'écrit dans
  `~/.claude/settings.json`, à travers le lien (donc dans le dépôt). Profil avec base : un
  plugin de la base est retiré de `base.disabledPlugins` (`on`) ou y est ajouté (`off`) ; un
  autre va dans `enabledPlugins`, et `on` l'installe dans la base s'il n'y est pas ;
- `claude-profile base <nom> [update]` : la base d'un profil (dépôt, version, date, plugins),
  ou sa mise à jour (voir [Profil avec base](#profil-avec-base)) ;
- `claude-profile mcp <nom> <serveur|url|claude.ai> on|off` : coupe ou réactive un MCP
  dans le profil, puis le régénère ; vaut à la session suivante. Un nom donne une entrée
  `{serverName}` de `deniedMcpServers`, une url (`http(s)://…`, jokers `*` admis) une entrée
  `{serverUrl}`, `claude.ai` bascule `disableClaudeAiConnectors` (tous les connecteurs).
  Noms : ceux de `claude mcp list`, soit `plugin:<plugin>:<serveur>` pour un MCP de plugin
  (le nom seul du `.mcp.json` ne marche pas) et `claude.ai <Nom>` pour un connecteur (nom
  affiché, susceptible de changer : une url est plus robuste). `on` retire aussi les
  entrées `serverUrl` qui couvrent l'url connue du serveur. Un profil sans sa propre liste
  part de celle de la référence (section remplacée en entier) ;
- `claude-profile mcp-scan` : relève les MCP connus avec `claude mcp list` sur le profil de
  référence (~6 s : il contacte chaque serveur), fusionnés dans le cache
  `~/.claude-profiles/.mcp-servers.json` (un serveur coupé par la référence y reste) ; fait
  automatiquement par `show` si le cache manque, à relancer après l'ajout d'un connecteur.
  Ce cache est commun à tous les profils et n'est pas surchargeable (ce n'est pas un
  réglage, seulement la liste proposée par `show`) ; chaque relevé refait toutes les
  connexions, sans relevé incrémental ni par profil : pas utile pour l'instant, à ajouter
  plus tard si besoin ;
- `claude-profile check <nom>` : vérifie un profil (objet JSON, seulement des clés
  surchargeables, `base` bien formée) ;
- `claude-profile generate <nom>|--all` : (re)génère le dossier (liens à jour, orphelins
  retirés, `settings.json` refait depuis le profil de référence, ou la base, et le profil) ;
- `claude-profile switch <nom> [arguments claude…]` : régénère puis lance
  `CLAUDE_CONFIG_DIR=~/.claude-profiles/<nom> claude …` (`reference` : `claude` sans la
  variable) ; deux terminaux peuvent tourner sur deux profils ;
- `claude-profile run [arguments claude…]` : lance `claude` sur le profil du projet courant,
  sinon le profil par défaut, sinon le profil de référence, ou sans toucher au profil courant dans une session de profil ;
  une reprise (`--resume <id>`, ou `--continue` : la conversation la plus récente du
  dossier) part sur le dernier profil de la conversation, s'il est connu et existe encore ;
- `claude-profile remember <session>` : retient le profil courant pour la session, dans
  `~/.claude-profiles/.sessions` (1000 dernières) ; appelé par le plugin au démarrage de
  chaque session, dont les relances d'une bascule ;
- `claude-profile request <nom> <session>|--cancel` : demande de bascule, déposée (ou retirée)
  par `/profile` ; `claude-profile background` : code 0 dans une session d'arrière-plan.

#### Bascule depuis une session

Le dossier de config est fixé au lancement, il faut donc un nouveau processus. `switch` et
`run` lancent `claude` dans une boucle et exportent `CLAUDE_PROFILE_SWITCH_FILE` ;
`/profile <nom>` y écrit la demande (`claude-profile request`) puis quitte la session
(`/exit`) ; la boucle régénère `<nom>` et relance `claude --resume <session>` (session
neuve si la session quittée était encore vide), soit la même conversation dans le nouveau
profil. Pour que `claude` tapé à la main passe par la boucle,
`shell/claude-profile.sh` du plugin (lié dans `~/.config/shell/`, chargé par `~/.bash_aliases`) le définit comme
fonction appelant `claude-profile run` ; `cl` y passe aussi. Il fait de même pour
`cursor-agent` et `agent` avec `claude-profile cursor` (voir [Sur un profil](#cursor-sur-un-profil)). Lancé autrement (IDE, lanceur
graphique, `command claude`), `/profile` donne la relance manuelle : `/exit` puis
`claude-profile switch <nom> --continue`. Une session passée en arrière-plan (sous
`claude daemon`, reconnue à `CLAUDE_JOB_DIR`, variable non documentée) ne se quitte pas par
`/exit`, qui la détache seulement : le `claude` que la boucle attend continue. `/profile <nom>`
y dépose la demande et l'indique : `/profile stop` arrête la session (`claude stop`), et la
boucle la relance dans `<nom>` une fois le `claude` du terminal quitté (Ctrl+C) ;
`/profile cancel` annule la demande (`claude-profile request --cancel`), qui sinon
s'appliquerait à la fermeture de ce `claude`. Une session d'arrière-plan ne peut pas être
relancée en arrière-plan dans un autre profil : le daemon les démarre toutes avec son propre
environnement, donc son `CLAUDE_CONFIG_DIR`.

#### `/profile`

Mod (`hooks/register.tsx`) :

- sans argument : boîte de dialogue listant les profils (`claude-profile list`, l'actuel
  présélectionné) ; Entrée relance la conversation dans celui choisi, Échap annule ; là
  où elle ne peut s'afficher, la liste en texte ;
- `<nom>` : vérifie et génère le profil, dépose la demande de bascule puis quitte (voir
  [Bascule depuis une session](#bascule-depuis-une-session)) ; hors boucle, donne la
  relance manuelle ;
- `<nom>` vaut aussi `reference`, pour revenir au profil de référence ;
- `show [<nom>]` : vue d'un profil (`claude-profile show` : plugins, modèle, écarts avec
  le profil de référence), choisi dans la même liste sans `<nom>`, ouverte en lecture
  seule : `m` passe en édition, `b` bascule dans le profil, Échap ferme. En
  édition, chaque plugin et chaque MCP est un bouton `[x]`/`[ ]` qu'Entrée bascule dans
  un brouillon (`*` : modifié) ; `v` valide (`claude-profile plugin` ou `mcp` pour chaque
  changement, profil régénéré), `a` annule, Échap ferme sans appliquer. Une modification du profil de la
  session vaut à sa prochaine relance ;
- `default [<profil>]` : choisit le profil par défaut (`claude-profile default`) dans la
  même liste (le profil par défaut présélectionné ; `reference` pour n'en garder aucun) ou
  celui donné ;
- `project [<profil>|--unset]` : choisit le profil du projet de la session
  (`claude-profile project`, lancé dans son dossier) dans la même liste (celui du projet
  présélectionné) ou celui donné ; `--unset` le retire ;
- `create <nom> [description]` : crée le profil (`claude-profile new`, plugins du
  profil de référence), le génère et ouvre sa vue en édition pour choisir ses plugins ;
- `stop` / `cancel` : dans une session d'arrière-plan, l'arrêter pour que la bascule
  demandée se fasse, ou annuler cette demande (voir
  [Bascule depuis une session](#bascule-depuis-une-session)).

Logique pure (lecture de `list`/`show`, réponse à une bascule) dans `hooks/switch.ts`,
testée par `claude plugin test plugins/profiles` ; `types/index.d.ts` déclare l'état du
mod (brouillon de chaque vue en édition).

### `git-nav`

**Rôle** : naviguer entre PR, branches et worktrees git — skills `/pr`, `/br`,
`/worktree` et leurs scripts `gpr`, `gbr` (aussi pour le terminal, voir
[`gpr`, `gbr` dans le terminal](#gpr-gbr-dans-le-terminal)) — et faire le ménage d'une
branche après son merge ([ménage après un merge](#ménage-après-un-merge)).

**Fichiers** : `plugins/git-nav/` (`skills/{pr,br,worktree,branch-cleanup}/SKILL.md`,
`bin/{gpr,gbr,worktree-scan}`, `lib/git-tools.sh`, `shell/git-tools.sh`,
`hooks/{hooks.json,merge-watch.py}`, `tests/{merge-watch,gbr-cleanup}.test.sh`, `setup.sh`) ; hors
du plugin, les liens `~/.local/bin/{gpr,gbr}` et `~/.config/shell/git-tools.sh` (fonctions
shell `gpr`/`gbr`, alias) posés par `./install.sh plugin git-nav`. **Activé dans** : tous les profils.

**Prérequis** : `git` ; `gh` authentifié (`/pr`, ménage après un merge, facultatif pour
`/br`) ; Linux pour `/worktree` et le ménage après un merge (`/proc`) ; `python3` (hook).
Tests : `bash plugins/git-nav/tests/merge-watch.test.sh` et
`bash plugins/git-nav/tests/gbr-cleanup.test.sh` (hook commande et script, pas un mod :
`claude plugin test` ne s'applique pas).

**Cursor** : skills et hook `merge-watch` repris tels quels par Cursor (le hook prend le dossier
du workspace, Cursor envoyant un `cwd` vide) ; la surcharge (`./install.sh plugin --cursor
git-nav`, voir [Avec Cursor](#avec-cursor)) lie `worktree-scan`, appelé par `/worktree`, dans
`~/.local/bin`. Pas d'`EnterWorktree` dans Cursor : `/pr` et `/br` y travaillent par le chemin
du worktree.

`bin/` du plugin est dans le PATH de l'outil Bash : les skills appellent `gpr`, `gbr`,
`worktree-scan` par leur nom, et leurs `allowed-tools` (`Bash(gpr:*)`…) ne dépendent
d'aucun chemin. `gpr` et `gbr` chargent `lib/git-tools.sh` par un chemin relatif à leur
emplacement réel (`readlink -f`), valable depuis la copie du plugin comme depuis les liens
`~/.local/bin`. Les skills gardent leur `name:` : `/pr`, `/br`, `/worktree` s'invoquent sans
préfixe tant qu'aucune autre commande ne porte ce nom (sinon `/git-nav:pr`…).

Les anciens liens `~/.claude/skills/{pr,br,worktree}/` (d'avant le plugin), devenus morts,
sont retirés par le ménage de `./install.sh` (voir [Installation des plugins](#installation-des-plugins)).

#### Installation hors de ce dépôt

Le plugin ne dépend pas du reste de la config :

```bash
claude plugin marketplace add yoannwicker/claude-tools   # ou un clone local
claude plugin install git-nav@claude-tools
```

Pour `gpr`/`gbr` dans le terminal (facultatif), passer plutôt par un clone :
`./install.sh plugin git-nav` y installe le plugin et lie `gpr`, `gbr` dans `~/.local/bin`
et `git-tools.sh` (`cd` final, alias) dans `~/.config/shell/`, à charger depuis
`~/.bashrc` s'il ne charge pas `~/.bash_aliases`.

#### `/pr`

`/pr [numéro | mots-clés]` : trouve une PR GitHub (`gh pr list`/`view`, PR ouvertes
uniquement ; sans argument, les plus récemment modifiées d'abord) — une seule
correspondance est ouverte directement, plusieurs sont proposées dans un sélecteur (les 4
premières ; les 6 suivantes listées dans la question, à taper dans « Other », plus le
nombre de PR restantes) —, la charge en contexte (description, revue, checks,
commentaires), puis demande toujours où se placer : worktree dédié (recommandé s'il y a
du travail local non commité) ou branche courante. Les outils autorisés sont listés dans le frontmatter du
`SKILL.md`. Toutes les opérations passent par le script `gpr` (sous-commandes `list`,
`view`, `where`, `worktree`, `checkout`, voir [ci-dessous](#gpr-gbr-dans-le-terminal)).
Prérequis : `gh` authentifié sur le compte qui voit le repo.

#### `/br`

`/br [nom | mots-clés]` : même parcours que `/pr` pour une branche git, locale ou
`origin` (nom exact pris directement, sinon recherche dans le nom et sélecteur ; sans
argument, dernier commit d'abord), la charge en contexte (avance/retard sur la branche
par défaut, commits propres, fichiers, PR liée), puis demande toujours où se placer :
worktree dédié ou branche courante. Toutes les opérations passent par le script `gbr`
(voir [ci-dessous](#gpr-gbr-dans-le-terminal)). Prérequis : `gh`
facultatif (PR liée).

#### `/worktree`

`/worktree [list | clear | release]` : liste les worktrees du dépôt courant avec un verdict
(`worktree-scan`), et avec `clear` supprime après confirmation ceux qui sont libres. Libre =
ni dépôt principal, ni worktree de la session, ni verrouillé, sans modifications locales,
et sans aucun processus de l'utilisateur dont le cwd est dedans (lecture de
`/proc/*/cwd` : couvre les sessions Claude, les shells et les terminaux IDE). Suppression
par `git worktree remove` sans `--force`, branches conservées, puis `git worktree prune`.

`release` libère le worktree de la session (typiquement une fois la PR terminée, que
`clear` ignore) : refus s'il est verrouillé ou a des modifications non commitées,
confirmation s'il a des commits non poussés ou pas d'upstream ; la session le quitte
(`ExitWorktree` en mode `keep` — `remove` supprimerait aussi la branche — ou `cd` vers
le dépôt principal si elle a été lancée dedans), puis `git worktree remove` depuis le
dépôt principal. La branche est conservée ; si sa PR est mergée, Claude enchaîne sur le
[ménage après un merge](#ménage-après-un-merge).
Prérequis : Linux (`/proc`).

#### Ménage après un merge

Pas de commande : le skill `branch-cleanup` (`user-invocable: false`, absent du menu `/`)
est lancé par Claude dès qu'une branche ou une PR est mergée, pour proposer de supprimer
son worktree, la branche locale, ses sauvegardes et la branche distante :

- **après un merge fait par Claude** : le hook `PostToolUse` du plugin
  (`hooks/merge-watch.py`, sur `Bash`) repère un `gh pr merge`, un `git merge <branche>`
  ou un `git push <remote> <branche>:<branche par défaut>` (merge par avance rapide après
  un rebase ; `HEAD:main` désigne la branche extraite, `git -C` compris) réussi, lance
  `gbr cleanup --dry-run` sur la branche mergée et donne le plan à Claude (pas pour
  `gh pr merge --auto`, ni `git merge --abort`/`--continue`/`--quit`, ni
  `git push --delete`/`--dry-run`/`--all`/`--mirror`, un SHA ou la branche par défaut
  poussée sur elle-même ; non inspectés : `bash -c`, `eval`, scripts, ni le dossier d'un
  `cd` qui précède) ;
- **après un merge fait ailleurs** (GitHub, terminal) : quand l'utilisateur dit qu'une
  branche ou une PR est mergée, ou quand `/pr`, `/br` ou `/worktree release` tombent sur
  une PR à l'état `MERGED` (`/pr` et `/br` enchaînent alors au lieu de proposer le checkout).

Claude montre le plan et demande *Tout supprimer*, *Local seulement* ou *Annuler*, puis
lance `gbr cleanup --yes` ; s'il est dans le worktree de la branche, il en sort d'abord
(`ExitWorktree` en mode `keep`, comme `/worktree release`). Depuis la branche par défaut
sans branche désignée, les branches locales dont la PR est mergée sont proposées.

`gbr cleanup [--dry-run | --yes] [--local] [--pr <n>] [<branche>]` (aussi dans le
terminal, où il demande lui-même confirmation) fait tout le travail ; branche par défaut :
la branche courante, `--pr` prend celle de la PR.

- **Vérification** : la PR doit être mergée (sans PR : branche entièrement contenue dans
  la base, locale ou `origin`), et la branche locale ne doit pas avoir de commit absent du
  dernier commit de la PR (récupéré par `pull/<n>/head` si besoin) ; sinon rien n'est
  supprimé. C'est ce contrôle qui autorise `git branch -D` (`-d` échoue après un squash
  ou un rebase merge).
- **Worktree** : la branche ne peut pas être supprimée tant qu'elle y est checkoutée, donc
  son worktree est supprimé d'abord (`git worktree remove` sans `--force`, puis `prune`),
  s'il est libre pour `worktree-scan` ; `dirty`, `busy` (un processus y a son dossier
  courant) ou `locked` → tout s'arrête et le worktree est gardé.
- **Ensuite** : bascule sur la base à jour (`git switch`, `git pull --ff-only`) si c'était
  la branche courante du dépôt principal (arrêt si elle a des modifications : jamais de
  stash), branche locale, sauvegardes `backup/<branche>-*` de `/git-tidy:commits` (`/` du
  nom gardé ou remplacé par `-`), puis branche distante si GitHub ne l'a pas déjà
  supprimée et sans `--local`.
- `--dry-run` affiche le plan, ou `bloqué : <raison>` avec le code 1.
- Prérequis : `gh` authentifié (état de la PR ; sans `gh`, seule la règle « contenue dans
  la base » s'applique), Linux (`/proc`, via `worktree-scan`).

#### `gpr`, `gbr` dans le terminal

Les skills reposent sur `gpr` (PR) et `gbr` (branches), qui servent aussi dans le
terminal (liens `~/.local/bin`) : même parcours — trouver, afficher, se placer dessus —
et code partagé dans `lib/git-tools.sh`. `shell/git-tools.sh` (lié dans `~/.config/shell/` par
`./install.sh plugin git-nav`, chargé par `~/.bash_aliases`, voir
[TOOLS.md](TOOLS.md#chargement-du-shell)) les enveloppe dans des fonctions shell et
ajoute des alias.

- **Où se placer** : après l'affichage, le mode interactif demande toujours : branche
  courante, worktree ou rester ici. Rien n'est demandé si l'on est déjà sur la branche.
  S'il y a du travail non commité, il est affiché et le worktree proposé en premier
  (jamais de stash). Un worktree déjà ouvert sur la branche est proposé à la place d'un
  nouveau.
- **Worktree** (sous-commande `worktree`) : réutilise le worktree déjà ouvert sur la
  branche, sinon le crée dans `<racine du dépôt principal>/.claude/worktrees/<dossier>`
  (fetch si la branche existe sur origin, `.claude/worktrees/` dans `.git/info/exclude`
  s'il n'est pas ignoré, branche locale suivie, `mise trust` si `mise.toml`) ; n'écrit que
  le chemin sur la sortie standard. Même emplacement que les worktrees de Claude, donc
  visible par `/worktree` et accepté par `EnterWorktree`.
- **Sous-commandes** `list`, `view`, `where`, `worktree`, `checkout` : non interactives, à
  sortie stable, utilisées par les skills `/pr` et `/br` ; `--help` les liste.
  `gbr cleanup` : voir [ménage après un merge](#ménage-après-un-merge).
- **Le `cd` final** : un script ne peut pas changer le dossier de son appelant ; les
  fonctions `gpr`/`gbr` passent un fichier dans `GIT_TOOLS_CD_FILE`, le script y écrit le
  worktree choisi et la fonction y fait le `cd`. Appelé directement (sans la fonction),
  le script affiche `cd <dossier>`.
- **Dans Claude**, utiliser `/pr` et `/br` plutôt que `! gpr` / `! gbr` : pas de
  clavier pour les menus, et le `cd` ne déplacerait pas la session.

`gpr` — PR GitHub (`gh` authentifié sur le compte qui voit le repo) :

- `gpr [-c] [numéro | mots-clés]` : interactif. Sans argument, PR ouvertes les plus
  récemment modifiées d'abord ; une seule correspondance est prise directement, sinon
  menu. Affiche la PR (`-c` : avec les commentaires) et ses checks, puis où se placer.
- `gpr list [recherche]` : une PR par ligne, `n titre branche auteur draft date` séparés
  par des tabulations, 50 au plus.
- `gpr view [-c] <n>` : `gh pr view` puis `gh pr checks`.
- `gpr where <n>` : `branch`, `local_branch`, `fork`, `current`, `worktree`, `dirty` en
  `clé=valeur`.
- `gpr worktree <n>` : worktree `pr-<n>`.
- `gpr checkout <n>` : `gh pr checkout` puis `git status -sb`.
- PR de fork : branche locale `pr-<n>` (fetch de `pull/<n>/head`).
- Alias : `gprs` (PR ouvertes, récentes d'abord), `gprr` (relecture demandée).

`gbr` — branches git (`gh` facultatif : PR liée dans `view`) :

- `gbr [nom | mots-clés]` : interactif. Un nom de branche existant (avec ou sans
  `origin/`) est pris directement ; sinon recherche dans le nom, une seule
  correspondance est prise directement, sinon menu. Affiche la branche, puis où se
  placer.
- `gbr list [recherche]` : `git fetch --prune` puis branches locales et `origin`
  dédoublonnées, hors branche par défaut (`origin/HEAD`, sinon `main`/`master`), dernier
  commit d'abord, filtre insensible à la casse ; une par ligne,
  `nom où date auteur suivi` séparés par des tabulations (`où` : `local`, `origin` ou
  `local+origin`), 50 au plus.
- `gbr view <branche>` : où elle existe, suivi, dernier commit, avance/retard sur la
  branche par défaut, PR liée (`gh pr list --head`, tous états), 30 derniers commits
  propres, résumé des fichiers touchés.
- `gbr where <branche>` : `branch`, `local`, `remote`, `current`, `worktree`, `dirty` en
  `clé=valeur`.
- `gbr worktree <branche>` : worktree nommé d'après la branche, `/` remplacés par `-`
  (`feat/x` → `feat-x`) ; une branche seulement locale n'est pas fetchée.
- `gbr checkout <branche>` : `git switch` (crée la branche locale suivie si elle n'existe
  que sur origin) puis `git status -sb`.
- `gbr cleanup [--dry-run | --yes] [--local] [--pr <n>] [<branche>]` : supprime une
  branche mergée, son worktree, ses sauvegardes et sa branche distante, après
  vérification ; sans `--dry-run` ni `--yes`, demande (voir
  [ménage après un merge](#ménage-après-un-merge)).
- Alias : `gbrs` (= `gbr list`).

### `gh-watch`

**Rôle** : base des watchers GitHub de claude-tools ([`review-watch`](#review) du plugin
`review`, [`tidy-watch`](#git-tidy) du plugin `git-tidy`) — la mécanique qu'ils partagent
(config et état, clone et worktree, lancement d'une session Claude dans herdr ou en fond
reprise au clic, notifications, timer systemd, commandes communes ; « herdr » y désigne
l'[app Herdr](TOOLS.md#app-herdr) si sa fenêtre est ouverte, sinon herdr en terminal s'il
tourne) — leur supervision
(`gh-watch status` en terminal, `/gh-watch:auto-status` dans Claude) et le point sur les PR
ouvertes qui me concernent (`gh-watch board`, `/gh-watch:board`), avec un rattrapage
quotidien des actions manquées (`/gh-watch:board-auto`). Dépendance déclarée de
`review` et `git-tidy` : installé avec eux.

**Fichiers** : `plugins/gh-watch/` (`lib/watchlib.py`, `lib/board.py`, `lib/tui.py`, `bin/gh-watch`,
`skills/{auto-status,board,board-auto}/SKILL.md`, `tests/{gh-watch.test.sh,board.test.py}`, `setup.sh`) ;
hors du plugin, le lien `~/.local/bin/gh-watch` posé par `setup.sh`, la config
`~/.config/claude-tools/gh-watch.json` (réglages de `board`, `board_auto`, écrite par
`gh-watch set`) et l'état `~/.local/state/claude-tools/gh-watch/` (`state.json` : lignes
écartées ; `catchup.json` : dernier rattrapage). Les watchers se déclarent dans
`~/.config/claude-tools/watchers.d/<nom>` (lien vers leur script, posé par le `setup.sh` de
leur plugin). **Activé dans** : tous les profils, avec `review` ou `git-tidy`.

**Prérequis** : `python3` ; systemd utilisateur (`systemctl --user list-timers -o json`,
systemd ≥ 248) pour le prochain passage ; `gh` authentifié pour `board`. Tests :
`bash plugins/gh-watch/tests/gh-watch.test.sh` (faux watchers, faux `gh`, rien n'est lancé ;
le déclenchement du rattrapage est testé par `plugins/git-tidy/tests/tidy-watch.test.sh`)
et `python3 plugins/gh-watch/tests/board.test.py` (classement des PR, et mêmes événements
que le `poll` de `review-watch` et `tidy-watch`, sans réseau).

#### Installation hors de ce dépôt

Installé d'office avec `review` ou `git-tidy` (`claude plugin install` suit les
`dependencies` de leur `plugin.json`), ou seul :

```bash
claude plugin marketplace add yoannwicker/claude-tools   # ou un clone local
claude plugin install gh-watch@claude-tools
```

Les watchers et la commande `gh-watch` ne tournent que depuis un clone (liens posés par
`./install.sh plugin <plugin>` ; les watchers importent `watchlib` depuis
`plugins/gh-watch/lib/` du même clone).

Hors watcher (sans `configure`), `watchlib` sert aussi à
[`session-analysis`](#feedback-de-session) : `open_claude(chemin, libellé, argv)` ouvre une
session Claude dans l'app Herdr ou herdr s'ils tournent, sinon dans un terminal, et
`notify` attend le clic dans `python3 watchlib.py _notify` (tests : `WATCHLIB_NOTIFY_LOG`).

#### Supervision

- `gh-watch status` (défaut) : un bloc par watcher déclaré — timer actif ou non, intervalle,
  dernier et prochain passage, « ⚠ arrêté » si un dépôt est en auto avec le timer arrêté,
  modes de `*` (tous les dépôts sans réglage plus précis), dépôts et modes (avec leurs réglages : `approvals`,
  `validation_status`…), sessions (herdr ouverte/fermée, analyse en fond `running`, `ready`
  ou `failed`, lancée quand, avec la commande `resume` et le journal en cas d'échec), puis
  les 5 derniers déclenchements (`--since <D>` : tous ceux depuis `D`). Un watcher en
  erreur ou un lien mort est signalé sans cacher les autres. En dernière ligne, le
  rattrapage quotidien (voir [plus bas](#rattrapage-quotidien--board-auto)) : réglage,
  dernier passage, et ses manquées qui attendent depuis plus d'un jour ouvré.
- `gh-watch history [--since <D>] [--json]` : déclenchements de tous les watchers, du plus
  récent au plus ancien — `lancé` (session herdr ou analyse en fond, ou message à une
  session déjà ouverte), `notifié`, `ignoré` (mode off, ou déjà là à l'activation),
  `en attente` (ex. `tidy-watch` : fil de review en attente de ma réponse ; noté une fois
  tant que rien ne change), `échec`. `D` : `30m`, `24h`, `7d` ou une date ISO. Chaque
  watcher garde ses 300 derniers déclenchements dans son état (`history`,
  `watchlib.record`).
- `gh-watch status --dry-run` : ajoute ce qu'un passage de chaque watcher ferait
  maintenant (`<watcher> poll --dry-run`). `--json` : la même chose pour un programme.
- `gh-watch list [--json]` : les watchers déclarés.
- `gh-watch board` : le point sur les PR, voir [plus bas](#point-sur-les-pr--board).
- `/gh-watch:auto-status [--history] [--since <D>] [--dry-run]` : la même vue dans Claude,
  en tableaux, et ce qui cloche en fin de réponse (timer arrêté, analyse ou déclenchement
  en échec depuis `D`, session prête oubliée, rattrapage en échec ou sans timer, manquées
  qui attendent depuis plus d'un jour ouvré). L'historique des déclenchements et les
  sessions herdr fermées ne sont affichés qu'avec `--history` (ou `--since`, qui
  l'implique ; `D` : 24 h par défaut).
  Lecture seule.

Chaque watcher donne son état par `<watcher> status --json` (`watchlib.status_data`).

#### Rattrapage quotidien : `board-auto`

Ce que les watchers ont manqué (événement jamais vu, échec, notifiée sans session lancée…,
voir `--missed` [plus bas](#point-sur-les-pr--board)) remonte une fois par jour, sans
y penser.

- `/gh-watch:board-auto [on|off]` (ou `gh-watch set board_auto [on | off | default]`) :
  `board_auto` dans `gh-watch.json` (`GH_WATCH_CONFIG`), off par défaut. Sans argument,
  le skill montre le dernier rattrapage et demande.
- À la fin du premier `poll` de la journée (date locale) de l'un des watchers, verrou du
  watcher relâché, `watchlib` retient la journée dans `catchup.json` (sous verrou : l'autre
  watcher ne le relance pas le même jour) et lance en détaché `<watcher> _catchup` :
  `gh-watch board --all --missed --json` (le `bin/gh-watch` du plugin, le `PATH` du timer
  n'ayant pas `~/.local/bin`), limité aux dépôts où un watcher est en `auto`. Résultat retenu (fin, nombre, lignes, erreur) ; s'il y a des
  lignes, **une** notification « N actions manquées » (les 4 premières dans le texte).
- Son clic (`<watcher> _catchup_open`) ouvre `gh-watch board --all --missed -i` : dans un
  nouvel espace de l'app Herdr (« manquées », fenêtre ramenée au premier plan), sinon un
  nouveau workspace herdr (« manquées ») s'il tourne, sinon dans un terminal (`terminal` de
  la config du watcher, sinon `gnome-terminal`). Rien n'est lancé sans choix dans la liste.
- `gh-watch catchup [--json]` (aussi en fin de `gh-watch status`, et dans
  `/gh-watch:auto-status`) : réglage, dernier rattrapage (quand, par quel watcher, nombre de
  manquées ou erreur ; « ⚠ aucun timer de watcher actif » si `board_auto` est à on sans
  timer), et ses manquées qui le sont encore d'après le suivi actuel des watchers
  (`board.follow`, sans appel GitHub), non écartées, depuis plus d'un jour ouvré, avec la
  commande `gh-watch launch`.

#### Point sur les PR : `board`

`gh-watch board [<owner/repo> | --all] [--full | --auto | --missed [--launch
[--background]]] [--skipped] [--json | -i]`, et `/gh-watch:board` avec les mêmes options dans Claude (mêmes données en
tableaux ; lecture seule, sauf les lignes choisies avec `--missed`). Sans argument : le dépôt courant, ou tous hors d'un clone GitHub (signalé).
Ne lit que l'état actuel de GitHub, jamais les notifications : une demande de revue que je
me fais moi-même y apparaît.

Fait pour tenir sur un écran : une ligne par PR, à la largeur du terminal
(`#n  état  âge  action  titre`, gitmoji de tête retiré, titre coupé), rangée selon qui doit
agir :

- **À toi** — retours à traiter (changements demandés, fil non résolu dont le dernier
  message n'est pas de moi, ou message de review qui demande une réponse — voir plus bas),
  approuvée (au moins `approvals` approbations, aucun changement demandé ni retour en
  attente de moi), à faire relire (aucun relecteur en attente), à relire
  ou redemandée (relecture demandée à moi ou à une de mes équipes : « via @équipe » ;
  redemandée : après une review de moi), PR que j'ai relue où l'auteur a bougé — réponse
  dans un de mes fils, commentaire de la PR après mon dernier passage, ou fil où j'ai le
  dernier mot mais devenu obsolète (code modifié depuis : « code modifié (N fils
  obsolètes) ») — (état `answered`), et mes PR en attente des autres mais avec CI en échec ou en conflit.
- **En attente des autres** — mes PR en relecture (qui est attendu) ou en attente du
  relecteur (fils où j'ai répondu en dernier), les PR des autres que j'ai relues (fils en
  attente de l'auteur, approuvée par moi…).
- **Le reste**, en une ligne : brouillons, mentions, et `sans demande` pour les dépôts
  réglés en `others = open` (PR d'un autre, hors brouillon, sans toutes ses approbations,
  pas relue par moi).

L'état d'une PR commence par une coche par approbation (d'humains autres que son auteur) :
☑ pour la mienne, ✓ pour chacune des autres — `☑✓ réponse de l'auteur (3 fils)`,
`✓✓ approuvée 2/2` ; dans *le reste*, les coches suivent le numéro (`brouillon #204 ✓`).
Champs `checks`, `approved` (toutes les approbations attendues) et `approved_by_me` en
`--json`.

Message de review à traiter : le corps d'une review d'un humain (approbation comprise),
sauf s'il ne contient que des mots d'approbation (`LGTM`, `ok`, `merci`, `ça me va`, emoji…
liste `TRIVIAL` de `lib/board.py` ; dans le doute, à traiter) ; traité dès que je commente
ou fais une review après, ou que le relecteur donne un avis plus récent (approbation,
changements demandés, autre message).

**Un seul calcul** : `review-watch` (événement `feedback_received`) et `tidy-watch` (`pr_approved`)
tirent leurs événements de ce même classement (`board.watched`, une requête sur mes PR),
à la même date (feedback : dernière review d'un autre, robots compris ; approved : N-ième
approbation) : le tableau et leur `poll` ne divergent pas.

Alertes sur mes PR, à la suite de l'état : CI ✗, conflit, en retard (sur sa base,
comparaison par l'API REST). Avec `--all` : seulement ce sur quoi j'ai à agir (ce qui est
à moi, et les mentions), par dépôt (le plus de lignes à moi d'abord), puis le nombre de PR
non montrées ; `--full` : tout, comme pour un dépôt.

Suivi par les watchers : `--auto` ne garde que les PR dont un watcher gère l'état (dépôt
en `auto` ou `notify` : à relire, redemandée, retours pour `review-watch`, approuvée pour
`tidy-watch`), avec leur mode et leur suivi — session herdr ouverte, analyse en cours ou
prête à reprendre (avec la commande `resume`), lancée, notifiée, traitée, au prochain
passage (événement plus récent que l'intervalle du watcher + 5 min). `--missed` ne garde
que les **manquées** — seulement en mode `auto` : en `notify`, la notification du watcher
suffit —, avec la commande pour les lancer (`gh-watch launch <repo#n>`) : événement jamais vu par le watcher (date traitée antérieure, ex. une
revue que je me demande moi-même, sans notification), lancement ou analyse en échec,
ignorée (déjà là à l'activation), notifiée sans session lancée depuis. Le watcher expose
pour cela ses dates traitées dans `status --json` (`handled`). Sur tous les dépôts (`--all`, ou
hors d'un clone), `--missed` ne cherche que dans les dépôts où un watcher est en `auto`
(par le dépôt, son propriétaire `owner/*`, ou `default` : alors tous), à la place du filtre
`gh-watch set board`.

Agir sur une ligne :

- `gh-watch launch <owner/repo#n | n> [--background]` : lance la PR par le watcher qui
  gère son état (`<watcher> launch <repo#n> <événement> --at <date>` : herdr, sinon
  analyse en fond), et retient l'événement comme traité, comme `poll` ; un lancement à
  la main est noté dans l'historique (`lancé`, « à la main »). `--background` : préparer
  sans question jusqu'à ce qu'il faille valider (`/<skill> <n> --prepare`) — dans herdr
  s'il tourne (onglet sans focus, la session y reste ouverte : « Reprends à la
  validation » pour continuer), sinon analyse en fond (`claude -p`) puis notification
  dont le clic reprend la session. Une ligne dont
  aucun watcher ne gère l'état n'a rien à lancer : son action proposée (ex.
  `/git-tidy:pr-sync` pour une PR en retard) se lance à la main. `board --missed --launch
  [--background]` : toutes les manquées.
- `gh-watch skip <owner/repo#n | n> [--until-closed]` : écarte la ligne du tableau
  jusqu'au prochain événement sur cet état (nouvelle demande, nouvelle review…), ou
  jusqu'à la fermeture de la PR. Si un watcher gère l'état, `<watcher> skip <repo#n>
  <événement> --at <date>` retient l'événement (historique `refusé`) : `poll` ne la
  lancera pas non plus. Les lignes écartées sont comptées en bas du tableau, montrées
  avec `--skipped` ; `gh-watch unskip` les réintègre (sans relancer : `gh-watch launch`).
  Gardé dans `~/.local/state/claude-tools/gh-watch/state.json` (`GH_WATCH_STATE`), oublié
  quand la PR est fermée ou qu'un nouvel événement arrive.
- `/gh-watch:board --missed` : une question par ligne manquée — lancer, écarter, écarter
  jusqu'à la fermeture, plus tard (rien d'enregistré) ; `--launch` : tout sans demander.
- `gh-watch board … -i` : **liste interactive** dans le terminal (curses, `lib/tui.py`),
  avec les mêmes filtres (dépôt, `--all`, `--full`, `--auto`, `--missed`, `--skipped`),
  regroupée par dépôt puis « À toi » / « En attente des autres » / « Le reste », une ligne
  par PR. Touches : `↑`/`↓` ou `z`/`s` naviguer, `Entrée` lancer, `f` préparer (`--background` :
  sans question jusqu'à la validation, dans herdr s'il tourne, sinon en fond),
  `x` écarter, `X` écarter jusqu'à la fermeture, `u` réintégrer, `r` rafraîchir (nouvel
  appel GitHub), `q`/`Échap` quitter. Le résultat s'affiche en bas et la ligne est
  annotée (lancée, préparée, écartée). Refusé avec `--json`. Sans terminal (lancé par
  une session Claude) : ouverte sous la session, dans l'app Herdr (`HC_TERMINAL_ID` :
  `herdr-app do pane.split` sous son pane ; le pane garde un shell après la liste), sinon
  dans un pane herdr (`HERDR_PANE_ID`), qui se ferme en quittant la liste ; sans eux, refusé.
- `/gh-watch:board … -i` : la liste interactive depuis Claude — dans un pane herdr sous
  la session ; sans herdr, le tableau puis une question par ligne sur laquelle agir (à
  moi, mentionnée, ou les lignes de `--auto`/`--missed`) : lancer (en fond, notification),
  écarter, écarter jusqu'à la fermeture, plus tard.

Dépôts pris par `--all` (et hors d'un clone) : `gh-watch set board <owner | owner/repo | .>
on | off | default` (sans argument : les réglages). Rien d'activé : tous les dépôts sauf
ceux en `off` ; dès qu'un propriétaire ou un dépôt est activé, seulement ce qui est activé.
Le réglage d'un dépôt l'emporte sur celui de son propriétaire. Filtré dès la recherche
légère : un dépôt écarté ne coûte pas son détail. Un dépôt donné, ou le dépôt courant,
n'est jamais filtré.

Chaque ligne dit depuis quand (dernière demande, premier retour sans réponse, N-ième
approbation…), avec ⚠ quand quelqu'un attend une action depuis plus de `stale_days` jours
ouvrés (2 par défaut, week-ends exclus ; pas sur un brouillon, une mention ou une PR
relue en attente de l'auteur), et l'action proposée : le skill du watcher qui
prend l'état en charge (`board` de `watchlib.configure` : `review-watch` pour à relire,
redemandée, relue où l'auteur a réagi (`/review:pr`) et retours ; `tidy-watch` pour approuvée), celui qu'un watcher propose pour un
état ou une alerte (`suggest` : `/git-tidy:pr-sync` pour une PR en retard), sinon un texte
(relancer, demander une relecture). Le `--json` donne aussi le libellé long (`detail`) et
qui doit agir (`bucket`). Watcher absent : l'état s'affiche sans action. Seuil
d'approbations : celui de `tidy-watch` (`approvals` du dépôt ou par défaut), sinon 2.

Coût : une recherche (identifiants seulement) puis le détail par `nodes(ids:)`, une
vingtaine de points GraphQL pour une dizaine de PR, plus un appel REST par PR à moi.

Réglages (`~/.config/claude-tools/gh-watch.json`, `GH_WATCH_CONFIG`) :
`gh-watch set stale_days [<n> | default]`, `gh-watch set board …` (ci-dessus) et
`gh-watch set others <owner/repo | .> [open | requested | default]`.

### `git-tidy`

**Rôle** : remettre une branche au propre avant relecture ou avant merge — réécrire ses commits
(`/git-tidy:commits`), puis rebaser sa PR sur sa base et aligner sa description et le ticket
lié sur ce qui a changé (`/git-tidy:pr-sync`), ou les deux d'affilée (`/git-tidy:ready`),
lancé d'office quand la PR a ses approbations (`/git-tidy:approved-auto`). Les skills ne se
lancent qu'à la demande (`disable-model-invocation`, ou par `tidy-watch` pour le mode
auto) et n'écrivent rien hors du dépôt local sans accord.

**Fichiers** : `plugins/git-tidy/` (`skills/{commits,pr-sync,ready,approved-auto}/SKILL.md`,
`bin/tidy-watch`, `systemd/tidy-watch.{service,timer}`, `tests/tidy-watch.test.sh`,
`setup.sh`) ; hors du plugin, les liens `~/.local/bin/tidy-watch`,
`~/.config/systemd/user/tidy-watch.{service,timer}` et
`~/.config/claude-tools/watchers.d/tidy-watch` (déclaration auprès de
[`gh-watch`](#gh-watch)) posés par `setup.sh`, le drop-in
`tidy-watch.timer.d/interval.conf` écrit par `tidy-watch interval`, les réglages par dépôt
`~/.config/claude-tools/git-tidy.json` (non versionnés : approbations, relecteurs, statut
JIRA de validation, environnement de test, et la section `watcher` de `tidy-watch` ; écrits
par `tidy-watch`, `/git-tidy:approved-auto` et `/git-tidy:ready` sur accord) et l'état
`~/.local/state/claude-tools/tidy-watch/`. **Activé dans** : tous les profils.

**Prérequis** : `git` ; `gh` authentifié (base de la PR, `/git-tidy:pr-sync`) ; pour JIRA, un
MCP Atlassian connecté (`claude.ai Atlassian Rovo` ou `claude.ai Atlassian MCP`), sinon la CLI
Atlassian `acli` connectée (`acli jira auth status` ; sessions sur le
[jeton longue durée](#connexion-jeton-longue-durée), qui n'ont pas les connecteurs claude.ai) :
lecture, commentaire, description, passage de statut ; sans l'un ni l'autre,
seules la PR et les issues GitHub sont traitées (et aucun ticket n'est passé en
validation). Plugin [`gh-watch`](#gh-watch) (dépendance déclarée, installé
automatiquement : mécanique commune des watchers et supervision). Mode auto (`tidy-watch`) :
`python3`, systemd utilisateur ; app Herdr ou herdr facultatifs (sinon analyse en fond, reprise dans
`gnome-terminal`) ; `python3-gi` avec `Notify 0.7` pour le clic des notifications (sinon
`notify-send`, sans clic). Tests : `bash plugins/git-tidy/tests/tidy-watch.test.sh` (faux
`gh`, `claude`, `herdr`, `herdr-app`).

#### Installation hors de ce dépôt

Le plugin ne dépend que de [`gh-watch`](#gh-watch), installé avec lui :

```bash
claude plugin marketplace add yoannwicker/claude-tools   # ou un clone local
claude plugin install git-tidy@claude-tools
```

Le mode auto (`tidy-watch`) demande en plus ses liens hors du plugin (commande dans
`~/.local/bin`, unités systemd) : passer par un clone, `./install.sh plugin git-tidy`, puis
`tidy-watch enable` (ou `/git-tidy:approved-auto`, qui le propose).

#### `/git-tidy:commits`

`/git-tidy:commits [n] [--base <base>]` : réécrit les commits de la branche de la PR `n`,
sinon de la PR ou branche en contexte (`/git-nav:pr`, `/git-nav:br`…), sinon de la branche
courante, depuis sa base (`--base`, sinon la base de sa PR, sinon la branche par défaut
d'`origin`) sans changer le code final. Tout autre argument est refusé avec l'usage.
Refuse de partir s'il y a des modifications non commitées ou une opération git en cours.

- **Autre branche que la courante** : travaille sans changer le dossier de la session
  (`git -C`), dans le worktree déjà ouvert sur la branche s'il y en a un ; sinon passe le
  worktree principal sur la branche (retour à l'ancienne, ou au commit détaché, proposé à
  la fin), ou, s'il a du travail en cours, crée un worktree dédié
  `.claude/worktrees/pr-<n>` (ou `<branche>` sans PR), gardé à la fin — par `gpr worktree`
  ou `gbr worktree` si `git-nav` est installé, sinon à la main.
  Pas pour une PR de fork : `/git-nav:pr` d'abord. Dossier occupé par un autre processus
  (session Claude, shell, IDE ; `worktree-scan` de `git-nav` s'il est installé, sinon
  `/proc`) : *Continuer quand même*, *Worktree dédié* ou *Annuler*.
- **À jour avec `origin`** : `git rebase origin/<branche>` avant tout, pour partir de ce
  qui a été poussé ; conflit → abandon et arrêt.
- **Base introuvable** : si la base de la PR contient le texte de `--base` (`dev` →
  `develop`), elle est prise sans question ; sinon les branches d'`origin` qui le
  contiennent sont proposées.

- **Plan** : un commit par changement logique (refactoring séparé et avant le changement de
  comportement, correction d'un bug déjà présent sur la base et réglage technique —
  configuration, dépendance, build, CI — chacun dans son commit, séparés de la
  fonctionnalité, tests et doc avec leur code, commits de correction du code de la branche
  fondus), messages à la
  convention du dépôt (consignes, puis derniers commits de la base). Montré avant/après, puis
  *Appliquer*, *Ajuster* ou *Annuler* ; rien n'est proposé si l'historique est déjà propre.
  Les consignes du dépôt règlent la forme des commits, pas la décision de réécrire : un
  `fixup!` ou commit de correction restant est toujours fondu, même si le dépôt les garde
  jusqu'au merge ou déconseille le push forcé en revue (rappelé seulement avant le push).
- **Réécriture** : sauvegarde `backup/<branche>-<date>`, puis rebase non interactif (todo
  écrite par Claude, `GIT_SEQUENCE_EDITOR`) ou, pour redécouper un fichier, `reset --soft`
  et commits reconstruits par `git add`/`git apply --cached`. L'arbre final doit être
  identique à celui d'avant (`git diff` vide), sinon retour à la sauvegarde. Les commits
  de merge disparaissent (historique linéaire).
- **Push** : toujours demandé, par `--force-with-lease` sur le SHA distant connu ; pas
  proposé si quelqu'un a poussé sur la branche entre-temps.
- Propose ensuite de vérifier que chaque commit compile (`git rebase --exec`), de supprimer
  la sauvegarde, et `/git-tidy:pr-sync` si la branche a une PR (sauf lancé par `ready`).

#### `/git-tidy:pr-sync`

`/git-tidy:pr-sync [numéro]` : PR passée en argument, sinon la PR ou la branche en contexte
dans la conversation (`/git-nav:pr`, `/git-nav:br`, worktree, PR dont on vient de parler),
sinon celle de la branche courante — jamais la branche par défaut (`main`…) : demandée s'il
n'y a rien d'autre ou plusieurs candidats (sans PR : propose d'en créer une en brouillon).

- **Rebase** (avant tout le reste) : détecte la pile de PR (de base en base jusqu'à la
  base racine, puis les PR posées dessus ; pas une pile en arbre). Si la PR est en retard
  sur `origin/<base>` ou qu'une PR de la pile est décalée (son parent a été réécrit ou
  rebasé), le dit avec les conflits prévisibles (`git merge-tree`), puis *Rebaser sur
  `origin/<base>`*, *Rebaser la pile* (recommandé dans une pile), *Rebaser sur une autre
  branche* (la branche par défaut, les branches longues ou un nom libre ;
  `rebase --onto` pour n'emporter que les commits de la PR, puis base de la PR changée
  par `gh pr edit --base` une fois poussée) ou *Ne pas rebaser*. La pile se rebase de bas
  en haut, chaque PR par `rebase --onto` sur son parent tout juste rebasé (ancien sommet du
  parent : sa sauvegarde, sinon `--fork-point`, sinon demandé). Chaque branche dans son
  dossier (même choix que `commits`), refus s'il y a des modifications non commitées ou une
  opération git en cours. Sauvegarde `backup/<branche>-<date>` de chaque branche,
  historique linéaire, conflits résolus avec l'utilisateur (*Appliquer*, *Ajuster*,
  *Abandonner le rebase*), build/test proposé, puis *Pousser* ou *Plus tard* :
  `--force-with-lease` par branche sur le SHA distant noté, pas pour une branche qui a
  divergé d'`origin` (réécriture locale non poussée, ou push d'un autre). Pas pour une PR
  de fork.
- **Ticket** : cherché dans les issues que la PR ferme, puis le nom de branche, le titre, la
  description et les commits (clé JIRA `ABC-123`, issue `#123`) ; demandé s'il y en a
  plusieurs ou aucun. Lu par le MCP Atlassian ou `acli` (JIRA) ou `gh issue view`, puis comparé à la
  PR : critères couverts ou non, ajouts, décisions qui s'en écartent.
- **PR** : titre et description réécrits au format du dépôt (modèle de PR, consignes,
  dernières PR mergées) — pourquoi, lien vers le ticket, changements par thème, points de
  relecture, hors périmètre — en gardant ce qu'un humain y a mis et qui reste vrai. Les
  choix assumés notés par [`/review:decisions`](#reviewdecisions) avant que la PR existe
  (`$(git rev-parse --git-common-dir)/review-choices/<branche>.md`) y entrent dans une
  section `## Choix assumés`, et le fichier est supprimé une fois publié.
- **Ticket** : un commentaire par défaut (lien, ce qui est livré, ce qui ne l'est pas,
  écarts) ; une modification de sa description seulement si une décision de la PR l'a
  rendue fausse ; jamais de changement de statut, d'assigné ni de sprint sans demande.
- Brouillons montrés, puis *PR et ticket*, *PR seulement*, *Ajuster* ou *Annuler* ; les
  écritures (`gh pr edit`, commentaire ou édition JIRA, `gh issue comment`/`edit`) ne sont
  pas pré-autorisées dans le skill. La description porte sur l'historique rebasé.

#### `/git-tidy:ready`

`/git-tidy:ready [numéro] [--prepare]` : enchaîne obligatoirement `/git-tidy:commits` (base :
celle de la PR) puis `/git-tidy:pr-sync` (dont le rebase sur la base, après la réécriture),
en suivant leurs `SKILL.md` (les deux skills ne sont pas invocables par Claude). PR choisie comme pour `pr-sync` (argument, puis PR ou branche en
contexte, puis branche courante, jamais la branche par défaut). Il prépare le **merge** :
l'historique sort dans sa forme finale, sans `fixup!` restant.

- Refuse de partir sur une PR fermée ou mergée.
- La branche de la PR peut ne pas être la branche courante : `commits` (lancé avec
  `<n> --base <base de la PR>`) travaille dans son worktree.
- Sans PR : propose d'en créer une en brouillon (*Créer en brouillon* ou *Annuler*) ; elle
  est créée après `commits` (branche poussée d'abord si besoin), puis `pr-sync` continue
  sur elle.
- Si `commits` s'arrête (modifications non commitées, opération git en cours, *Annuler*,
  retour à la sauvegarde…), `ready` s'arrête aussi ; seul un historique déjà propre laisse
  passer à `pr-sync`.
- **Relecture** (après `pr-sync`) : rien si la PR a déjà ses `<N>` approbations valides
  (`approvals` du dépôt dans `~/.config/claude-tools/git-tidy.json`, sinon 2). Sinon re-demande
  d'abord à ceux dont l'approbation a sauté au push, puis complète, sans confondre le
  seuil `<N>` avec le nombre de relecteurs : tous ceux qui connaissent les fichiers
  touchés, au moins `<N>` + 1 pour la marge, une personne par zone touchée, moins que
  `<N>` (en le disant) s'il n'y a pas assez de candidats cohérents ; candidats : membres
  de la liste du dépôt (`reviewers` de
  `~/.config/claude-tools/git-tidy.json`), sinon tout l'historique, classés par
  l'historique des 30 dernières PR mergées (connaissance des fichiers touchés, puis nombre
  de relectures), jamais l'auteur ni un bot. Proposition avec la raison de chacun, puis
  *Demander à …*, *Choisir* ou *Plus tard* ; brouillon passé en *Ready for review*
  (`gh pr ready`), puis `gh pr edit --add-reviewer`. Sans liste pour le dépôt, propose de
  retenir les relecteurs choisis.
- **Passage en validation** (PR approuvée : ses `<N>` approbations valides, et celles de
  chaque PR de la pile) : tickets JIRA des PR passés au statut `validation_status` du
  dépôt (`En validation` par défaut) par la transition qui y mène (rien si le ticket y est
  déjà, ni si une de ses PR n'est pas approuvée ; pas de transition possible → le dit, ne
  force rien). Message Slack rédigé pour le testeur, à copier : « Le ticket <lien> passe
  en validation » (« Les tickets … passent », ou « La PR <lien> » sans ticket), une ligne
  « PRs : <liens> » seulement pour une pile, « Env de test : … » (`test_env` du dépôt, `{pr}`/`{branch}`/`{ticket}` remplacés ;
  sinon dernier déploiement GitHub de la branche ; sinon demandé, et retenu sur accord).
  *Passer en « … » et garder le message*, *Message seulement*, *Ajuster* ou *Plus tard* ;
  presse-papiers proposé si `wl-copy` ou `xclip` existe.
- Réglages par dépôt, `~/.config/claude-tools/git-tidy.json` :
  `{"default": {"validation_status": "En validation"}, "repos": {"owner/repo":
  {"approvals": 2, "reviewers": ["login", "org/équipe"], "validation_status": "…",
  "test_env": "https://recette/{branch}"}}}` (la clé du dépôt l'emporte sur `default` ;
  même fichier que la config de `tidy-watch`, dans sa section `watcher`).
- Mêmes accords que les deux skills (plan, rebase, push, publication), plus la demande de
  relecture et le passage en validation ; finit par un résumé : commits réécrits, rebase,
  sauvegardes, push, relecteurs demandés, tickets passés, liens publiés, message Slack.
- `--prepare` (préparation lancée par `tidy-watch` : analyse en fond, ou session herdr de
  `launch --background`, sans personne pour répondre au départ) :
  aucune question ni écriture (ni réécriture, ni rebase, ni push, ni publication) ; plan de
  commits, retard sur la base, pile et conflits prévisibles, brouillons de PR et de ticket,
  relecteurs proposés ou tickets à passer en validation et message Slack, puis
  « Prêt pour la validation ». À la reprise, la session repart de la question du plan.

#### `/git-tidy:approved-auto`, `tidy-watch`

Lancer `/git-tidy:ready <n>` d'office quand une de mes PR a ses approbations, dépôt par
dépôt : la PR étant approuvée, `ready` va jusqu'au passage du ticket en validation et au
message Slack. Rien n'est réécrit, poussé ni publié sans validation dans la session lancée.

**Événement** `pr_approved`, cherché par `tidy-watch poll` (timer systemd utilisateur
`tidy-watch.timer`, toutes les 5 min par défaut) : une de mes PR ouvertes est à l'état
« approuvée » de [`gh-watch board`](#gh-watch) (même calcul, `board.watched`) : hors
brouillon, au moins `approvals` approbations (2 par défaut, réglable par dépôt), d'après le
dernier avis de chaque relecteur humain autre que moi (`latestOpinionatedReviews`), et
aucun changement demandé. Prise `feedback_delay` (300 s) après la dernière review reçue.
Elle attend tant qu'un retour est en attente de ma réponse (fil non résolu dont le dernier
message est d'un autre, ou message de review à traiter), le temps qu'il soit traité.
La date retenue est celle de la N-ième approbation : une approbation de plus ou un push ne
relancent pas ; une nouvelle série d'approbations (après qu'elles ont été écartées)
relance.

**Modes**, par dépôt (clé `on_pr_approved`) : `auto` (session lancée), `notify`
(notification, dont le clic lance la session) ou `off` (rien ; aussi quand rien n'est
réglé). Réglables aussi pour tous les dépôts d'un propriétaire (`owner/*`, ex.
`softwarevidal/*`) ou pour tous (`*`) ; le plus précis l'emporte : dépôt, puis `owner/*`,
puis `*`.

- `/git-tidy:approved-auto [on|off|interval <min>|approvals <n|default>|status <statut|default>|env <texte|default>]` :
  avec `on`/`off [<cible>]`, le dépôt courant ou la cible donnée (`owner/repo`, `owner/*`,
  `*`) (`tidy-watch auto <cible> on|off` ; `off` remet le niveau au-dessus et garde les
  autres réglages) ; sans argument, choix parmi les
  dépôts connus (ceux de la config et les clones GitHub des espaces de travail de
  [`cl`](TOOLS.md#lanceur-cl), actifs en premier), puis récapitulatif. `approvals` :
  approbations attendues ; `status` : statut JIRA de validation (`validation_status`,
  `En validation` par défaut) ; `env` : environnement de test du message Slack
  (`test_env`) ; sans valeur, affiche le réglage et sa provenance. Surveillance arrêtée :
  propose `tidy-watch enable`. Sans `tidy-watch` dans le `PATH` : dit d'installer le plugin
  et s'arrête.
- En terminal : `tidy-watch auto <owner/repo|owner/*|*|.> on|off`, `add <cible>
  [--on-pr-approved M] [--path <clone> | --path <dossier>/*]`, `remove <cible>`,
  `approvals <repo|*|.> [<n>|default]`, `set <repo|*|.> validation_status|test_env
  [<valeur>|default]`, `repos [--json]`, `status`, `enable` (enregistre d'abord ce qui est
  déjà là, sans rien lancer) / `disable`, `poll [--dry-run]`, `interval [<minutes>]`
  (drop-in `~/.config/systemd/user/tidy-watch.timer.d/interval.conf`), `launch`, `resume`.

**Lancement**, comme `review-watch` pour un feedback (même mécanique, `lib/watchlib.py` du
plugin [`gh-watch`](#gh-watch), qui supervise aussi `tidy-watch` : `gh-watch status`) :
app Herdr ouverte, sinon herdr en terminal qui tourne → la branche de la PR (son dossier si
elle est déjà extraite, sinon un worktree sous `~/.herdr/worktrees/`), onglet « merge #n »
(dans l'espace ou le workspace déjà ouvert sur ce dossier, sinon un nouveau, sans changer ce qui
est affiché), `claude '/git-tidy:ready <n>'` ;
sinon analyse en fond `claude -p '/git-tidy:ready <n> --prepare'` (outils en lecture
seule) dans un worktree sous `~/.cache/claude-tools/tidy-worktrees/`, puis notification
« prête à valider » dont le clic lance `tidy-watch resume`. Session herdr déjà ouverte sur
la PR : message dans son onglet (`hc send` dans l'app, `herdr agent prompt` en terminal). Journal : `~/.local/state/claude-tools/tidy-watch/logs/`.
Le profil lancé (réglage `claude`) doit activer le plugin `git-tidy`.

Config : section `watcher` de `~/.config/claude-tools/git-tidy.json` (le reste du fichier :
réglages de `/git-tidy:ready`, dont `approvals`, `approvals '*'` écrivant `default`) :
`{"watcher": {"repos": {"*": {"on_pr_approved": "off", "path": "~/workspace/*"},
"owner/repo": {"on_pr_approved": "auto", "path": "…"}}, "interval": 5, "feedback_delay":
300, "claude": "claude", "terminal": null}}`. Clone : comme pour
[`review-watch`](#review). Une ancienne config (réglages du watcher au premier niveau,
`approved`, `default`) est convertie au premier lancement (copie dans `git-tidy.json.bak`).

Installation : `./install.sh plugin git-tidy` relie `tidy-watch` dans `~/.local/bin` et les
unités dans `~/.config/systemd/user/` ; le timer n'est activé que par `tidy-watch enable`.
`--remove` l'arrête et retire le drop-in d'intervalle, et `status` signale un dépôt en auto
avec un timer arrêté.

### `notify`

**Rôle** : notifications desktop GNOME aux événements de Claude Code (fin de tour, erreur,
permission, question) ; un clic ramène la session au premier plan (app Herdr, pane herdr ou
onglet gnome-terminal).

**Fichiers** : `plugins/notify/` (`hooks/hooks.json`,
`scripts/{notify.sh,notify-click.sh,claude-notify.py}`, `setup.sh`, surcharge Cursor
`cursor/` : `hooks/hooks.json`, `scripts/cursor-watch.sh` ; `tests/cursor-watch.test.sh`) ; hors du plugin, le lien
`~/.local/bin/claude-notify-click` posé par `./install.sh plugin notify` pour l'extension GNOME
`claude-notify@ywicker` ([TOOLS.md](TOOLS.md#extension-gnome-claude-notifyywicker)).
**Activé dans** : tous les profils.

**Prérequis** : GNOME Shell + gnome-terminal (X11 : `xprop`), `python3-gi` avec
`Notify 0.7`, `gdbus`, `jq` ; app Herdr et herdr facultatifs (voir [Sans et avec herdr](#sans-et-avec-herdr)). `setup/30-gnome.sh` signale ce qui manque.
Tests : `bash plugins/notify/tests/cursor-watch.test.sh` (surcharge Cursor ; faux herdr).

**Cursor** : surcharge (`./install.sh plugin --cursor notify`), pour `cursor-agent` lancé dans
herdr seulement (voir [Avec Cursor](#notify-avec-cursor)).

#### Installation hors de ce dépôt

Le plugin ne dépend pas du reste de la config (les scripts se trouvent entre eux par
chemin relatif) :

```bash
claude plugin marketplace add yoannwicker/claude-tools   # ou un clone local
claude plugin install notify@claude-tools
```

Pour la pastille GNOME (facultative), passer plutôt par un clone : `./install.sh plugin
notify` (plugin et lien `~/.local/bin/claude-notify-click`), lier
`home/.local/share/gnome-shell/extensions/claude-notify@ywicker/` dans
`~/.local/share/gnome-shell/extensions/`, puis `gnome-extensions enable
claude-notify@ywicker` (au premier lien, GNOME Shell ne la voit qu'après une
déconnexion/reconnexion).

#### Fonctionnement

Hooks du plugin (`hooks/hooks.json`), tous sur `bash "${CLAUDE_PLUGIN_ROOT}/scripts/notify.sh"` :
`Stop`, `StopFailure`, `Notification` (notification desktop), `UserPromptSubmit` (efface
les notifications en attente de la session). Plugin à `false` dans un profil : aucune
notification.

Chaîne : `notify.sh` (lit le JSON de l'événement, construit titre et corps — titre de la
session, dossier, espace de l'app Herdr ou workspace herdr, branche — et rend la main tout de suite) →
`claude-notify.py` (libnotify via `gi`, affiche, mémorise la notification comme *en
attente* dans `~/.local/state/claude-notify/`, suit le clic) → `notify-click.sh` (`--open`
ramène la session au premier plan : terminal de l'app Herdr, sinon onglet gnome-terminal,
`--clear-session` / `--clear-all` ferment les notifications en attente). Permission et
question restent à l'écran (urgence critique) ; `idle_prompt` et `auth_success` sont
ignorées.

L'extension GNOME lit le même état et appelle `notify-click.sh` via
`~/.local/bin/claude-notify-click` : hors de Claude, pas de `${CLAUDE_PLUGIN_ROOT}`, et
l'emplacement du plugin installé dépend de sa source (dossier du clone ou
`~/.claude/plugins/cache/…/<version>/`) ; le lien donne un chemin fixe.

Les anciens liens `notify.sh`, `notify-click.sh`, `claude-notify.py` de `~/.claude` et de
`~/.claude-profiles/*/` (d'avant le plugin), devenus morts, sont retirés par le ménage de
`./install.sh`. `status` note une extension GNOME inactive (`on_status`).

#### Sans et avec herdr

Le plugin marche seul. Dans un terminal de l'[app Herdr](TOOLS.md#app-herdr) (`HC_TERMINAL_ID`
posé et terminal trouvé par `herdr-app ls`), ou à défaut dans un pane herdr en terminal
(`HERDR_PANE_ID` posé), les scripts demandent en plus le contexte de la session et l'utilisent
au clic. Binaire herdr : `HERDR_BIN_PATH`, sinon `herdr` du PATH ; chaque appel est borné par
`timeout 2`, une app ou un herdr injoignable ne bloque pas le hook (on retombe sur ce qu'il sait
sans eux).

| | Sans herdr | App Herdr | herdr (terminal) |
|---|---|---|---|
| Titre : nom de la session | `customTitle` ou `aiTitle` du transcript, sinon nom du dossier | idem | idem, sinon agent et titre du pane (`herdr pane get`) |
| Corps : lieu | nom du dossier (`cwd`) | « espace / onglet » (`herdr-app ls`) ; onglet omis s'il n'a qu'un numéro | « label (#n) » du workspace (`herdr workspace get`) ; dossier s'il n'a pas de label |
| Corps : branche | `git rev-parse` dans `cwd` (repli : transcript) | idem | idem |
| Silence | jamais | pane focalisé dans l'app (`herdr-app status`) et fenêtre X active = l'app (`WM_CLASS` `herdr-app`) | pane focalisé dans herdr et fenêtre X active = un terminal (`xprop` ne dit pas lequel) |
| Gardé pour le clic (`~/.local/state/claude-notify/<id>.json`) | `tty` de l'onglet (plus haut ancêtre qui en a un), `where` | `app_terminal` | `pane_id`, `herdr`, `ws_label`, `ws_id`, `session_id` |
| Clic : 1. se placer dans la session | — | `herdr-app do agent.focus --terminal <t>`, puis `herdr-app` (sans argument : ramène la fenêtre ouverte) ; s'arrête là | `herdr agent focus <pane_id>` : workspace, onglet et pane ; pane disparu : le pane où tourne la session (`agent_session` de `herdr pane list`, session reprise ailleurs), sinon `herdr workspace focus <ws_id>` |
| Clic : 2. trouver l'onglet gnome-terminal | titre marqueur `Claude Code · <dossier> (pts/N)` écrit sur le tty (OSC 2), onglet cherché par ce titre | — (app fermée : étape 3) | onglet titré `*: <label du workspace atteint>`, titre écrit par herdr (`ui.window_title`) avec ~100 ms de retard après le focus, attendu jusqu'à 1 s avant de parcourir les onglets ; workspace sans label : étape sautée |
| Clic : 3. repli | première fenêtre gnome-terminal | idem | idem |
| Événements, urgence, effacement, extension GNOME | identiques | identiques | identiques |

Les toasts de herdr en terminal (`ui.toast.delivery`) restent coupés, pour ne pas doubler ces
notifications.

Le titre d'onglet que cherche le clic sous herdr vient de `ui.window_title`, fixé à
`"{hostname}: {workspace}"` dans `home/.config/herdr/config.toml` (voir
[TOOLS.md](TOOLS.md#herdr)) : à garder tel quel, la recherche en dépend.

<a id="notify-avec-cursor"></a>
#### Avec Cursor

`./install.sh plugin --cursor notify` (voir [Avec Cursor](#avec-cursor)).
Le CLI `cursor-agent` ne lance ni `stop` ni `beforeSubmitPrompt`, et ses notifications
intégrées (réglage `notifications`) ne visent que certains terminaux (Ghostty, kitty, iTerm2,
Warp, VS Code, Terminal macOS) : rien sous gnome-terminal ni herdr. La surcharge suit donc
l'agent par herdr, qui reconnaît `cursor-agent` en lisant son écran : ses hooks `sessionStart`
et `sessionEnd` (`cursor/hooks/hooks.json`) démarrent et arrêtent
`cursor/scripts/cursor-watch.sh`. Les hooks du plugin Claude repris par Cursor (`Stop`,
`Notification`…) ne sont pas lancés par le CLI.

- Démarrage (`sessionStart`) : sous herdr (`HERDR_PANE_ID` posé) seulement, un observateur
  détaché par pane (`~/.local/state/claude-notify/cursor-watch-<pane>.pid`, un nouveau remplace
  l'ancien) ; hors herdr (IDE, autre terminal), rien.
- Il attend que herdr reconnaisse l'agent `cursor` du pane (30 s au plus), puis suit ses
  changements d'état (`herdr agent wait`) et passe à `notify.sh` l'événement Claude qui
  correspond : passage à `working` → `UserPromptSubmit` (efface ce qui est en attente pour la
  session) ; `blocked` → `Notification` `permission_prompt` (« 🔐 Permission demandée »,
  critique) ; `working` → `idle` ou `done` → `Stop` (« ✅ Travail terminé »), seulement si
  l'état tient encore 2 s (herdr voit parfois un `idle` bref pendant le travail).
- Titre, corps, silence quand le pane est regardé, clic : ceux de `notify.sh` sous herdr
  (tableau ci-dessus), avec la session Cursor (`conversation_id`).
- Arrêt : `sessionEnd` (fin de `cursor-agent`), ou quand le pane n'a plus d'agent `cursor`.
- Pas d'équivalent à `StopFailure`, ni aux questions (`elicitation_dialog`) : herdr ne
  distingue pas une question d'une validation, les deux donnent `blocked`.

Le plugin [`herdr-session`](#herdr-session) ne change rien à ce tableau : herdr reconnaît
Claude et son état en lisant l'écran du pane (dans l'app Herdr, par la séquence OSC 7501 que
Claude émet lui-même), l'intégration ne lui transmet que l'identifiant de session, pour la
reprise après un redémarrage. Cursor dans l'app Herdr : pas suivi (la surcharge ne connaît que
herdr en terminal). `notify` n'utilise pas non
plus les notifications propres à herdr (`ui.toast.delivery`, `off` par défaut : à laisser ainsi, sinon doublons).

### `herdr-session`

**Rôle** : faire reprendre la session Claude (`claude --resume`) après un redémarrage, dans
l'[app Herdr](TOOLS.md#app-herdr) comme dans herdr en terminal.

**Fichiers** : `plugins/herdr-session/` (`hooks/hooks.json`, `scripts/herdr-session.sh`,
`shell/herdr-session.sh`, `setup.sh`) ; hors du plugin, le lien
`~/.config/shell/herdr-session.sh` posé par `setup.sh` (chargé par `~/.bash_aliases`), les
notes de session `~/.local/state/herdr-session/<core>/<terminal>.json` (app), le script
`~/.claude/hooks/herdr-agent-state.sh`, généré et réécrit par herdr (non versionné), et le
ménage de `setup/20-herdr.sh`. **Activé dans** : tous les profils.

**Prérequis** : app Herdr (`hc`, et `jq`), ou herdr en terminal avec son intégration Claude
(`herdr integration install claude`, version ≥ 6 pour la reprise ; `herdr integration status`
→ `claude: current`) ; bash pour la reprise dans l'app. Hors des deux, le hook ne fait rien.
Pas de tests automatiques (reprise vérifiée à la main sur un herdr-core isolé : terminal tué,
shell redonné, `claude --resume` relancé).

**Cursor** : repris par Cursor, le hook n'y fait rien (`CURSOR_VERSION` posé) : il signalerait
la session Cursor comme une session Claude. Pour Cursor dans herdr en terminal, l'intégration de
herdr : `herdr integration install cursor` (posée par `setup/20-herdr.sh` quand `cursor-agent` ou
`cursor` est là : hook `sessionStart` dans `~/.cursor/hooks.json`, script
`~/.cursor/herdr-agent-state.sh`). Pas de reprise de Cursor dans l'app.

#### Installation hors de ce dépôt

Le plugin ne dépend pas du reste de la config ; la reprise dans l'app demande le lien du
script shell, d'où le clone :

```bash
./install.sh plugin herdr-session        # plugin + ~/.config/shell/herdr-session.sh
herdr integration install claude         # herdr en terminal seulement
```

Sans le dépôt : `claude plugin install herdr-session@claude-tools`, puis faire charger
`plugins/herdr-session/shell/herdr-session.sh` par le `~/.bashrc` (après la fonction `claude`
du plugin [`profiles`](#profiles), s'il est là). `herdr integration install claude` ajoute
aussi son propre hook `SessionStart` (chemin absolu) dans `~/.claude/settings.json` : le
retirer, sinon la session est signalée deux fois (à refaire après chaque réinstallation de
l'intégration, ce que fait ici `setup/20-herdr.sh`).

#### Fonctionnement

Hooks `SessionStart` (démarrage, reprise, `/clear`, compaction, fork) et `SessionEnd`
(`timeout` 10 s) : `scripts/herdr-session.sh start|end`, rien sous Cursor ni pour un
sous-agent.

**App Herdr** (terminal de herdr-core : `HC_TERMINAL_ID` posé ; passe avant herdr en terminal).
herdr-core garde ses terminaux (`keep`), mais un terminal perdu (redémarrage, plantage du core,
déconnexion) revient avec la même adresse et **un simple shell** dans son dernier dossier : sa
commande n'est jamais relancée, et l'app n'a pas de reprise d'agent.
- `start` note la session du terminal dans
  `~/.local/state/herdr-session/<core>/<terminal>.json` : `session_id`, `cwd`, et
  `created_ms` du terminal (`hc get`), qui distingue le même terminal revenu d'un nouveau
  terminal ayant repris son adresse. `<core>` : nom du socket (`HC_TERMINAL_SOCKET`, `default`).
- `end` efface la note seulement sur une sortie voulue (`reason` du hook : `prompt_input_exit`
  — `/exit`, ctrl+d — ou `logout`) : rien à reprendre. Sinon la note reste : à l'extinction de
  la machine, Claude reçoit `SIGTERM`/`SIGHUP` et lance son `SessionEnd` (`reason` : `other`)
  avant que herdr-core ne perde le terminal ; l'effacer ferait manquer la reprise. Après
  `/clear` ou `/resume`, le `SessionStart` qui suit réécrit la note.
- `~/.config/shell/herdr-session.sh`, au démarrage d'un bash interactif avec
  `HC_TERMINAL_ID` : s'il y a une note, que ce shell est le programme racine du terminal
  (`hc get` : `pid` = `$$`), lancé seul (`argv` réduit au shell, ce que donne herdr-core à
  un terminal perdu, pas l'app à un onglet qui lance `claude`), et que `created_ms`
  correspond, il retire la note, se place dans `cwd` et lance `claude --resume <id>` — par la
  fonction `claude` du plugin [`profiles`](#profiles) s'il est là, qui reprend sur le dernier
  profil de la conversation.
- Claude planté sans `SessionEnd` : la note reste ; le shell racine n'est pas relancé pour
  autant (il ne redémarre qu'avec le terminal), donc pas de reprise intempestive.

**herdr en terminal** (`HERDR_PANE_ID` posé) : `start` passe le JSON du hook à
`~/.claude/hooks/herdr-agent-state.sh session` s'il existe. Le script de herdr ne fait rien
hors d'un pane herdr (`HERDR_ENV`, `HERDR_PANE_ID`, `HERDR_SOCKET_PATH`) ni pour un
sous-agent ; sinon il envoie au socket herdr `pane.report_agent_session` : agent `claude`,
identifiant de session, chemin du transcript. herdr garde cette référence dans la session
sauvegardée. Après un redémarrage du serveur herdr (ou de la machine), il restaure workspaces,
onglets et panes, puis relance `claude --resume <id>` dans chaque pane signalé, une fois un
client attaché (`[session] resume_agents_on_restore = true`, fixé dans
`home/.config/herdr/config.toml` ; `startup_per_agent_delay_ms`, 100 ms par défaut, espace les
relances). Non vérifié : herdr relance `claude` sans `CLAUDE_CONFIG_DIR`, donc a priori sur le
profil de référence ; la conversation est retrouvée (`projects/` est partagé entre profils).

Plugin à `false` dans un profil : ses sessions ne sont pas signalées, elles reviennent en simple
shell.

Ménage par `setup/20-herdr.sh` (rejoué par `dot` après `herdr update`), seulement si ce
plugin est installé : tout hook `herdr-agent-state.sh` de `~/.claude/settings.json` (celui
que herdr ajoute à chaque installation, ou l'ancienne variante portable des profils) est
retiré, en écrivant à travers le lien. Sans le plugin, ce hook est gardé : c'est alors le
seul branchement herdr (`./install.sh plugin --remove herdr-session` le rappelle).
`./install.sh` installe les plugins avant de lancer `setup/`, pour que ce ménage voie le plugin.

### `build-brief`

**Rôle** : faire passer toute commande Gradle de Claude par `build-brief` (sortie de build
réduite) — consigne d'usage et garde-fou qui refuse un Gradle brut.

**Fichiers** : `plugins/build-brief/` (`instructions.md`, `hooks/hooks.json`,
`hooks/gradle-guard.py`, `tests/gradle-guard.test.sh`, `setup.sh` : `status` note
`build-brief` absent du PATH). **Activé dans** : le profil de référence et `lean` (pas `vidal`, profil harnais).

**Cursor** : le garde-fou marche tel quel (hook repris par Cursor, sur l'outil `Shell`) ; la
consigne demande la surcharge (`./install.sh plugin --cursor build-brief`, voir
[Avec Cursor](#avec-cursor)), qui la passe par `sessionStart` ; vérifié avec `cursor-agent`.

**Prérequis** : `build-brief` dans le PATH, installé par mise (`./setup/10-mise.sh`, voir
[TOOLS.md](TOOLS.md#mise)) ; sans lui, le garde-fou laisse tout passer ;
`python3`. Tests : `bash plugins/build-brief/tests/gradle-guard.test.sh` (hook commande,
pas un mod : `claude plugin test` ne s'applique pas).

#### Installation hors de ce dépôt

Le plugin ne dépend pas du reste de la config :

```bash
claude plugin marketplace add yoannwicker/claude-tools   # ou un clone local
claude plugin install build-brief@claude-tools
```

Retirer une éventuelle consigne build-brief déjà présente ailleurs (`~/.claude/rules/`,
`CLAUDE.md`, bloc posé par `build-brief --global`), sinon elle est chargée deux fois.

#### Consigne

`instructions.md`, injectée par un hook `SessionStart` (démarrage, reprise, `/clear`,
compaction) comme celle d'[`intellij`](#intellij) : `build-brief gradle|./gradlew …`
pour toute commande Gradle, chaque segment d'une commande enchaînée réécrit. Pour plus de
détail, sans quitter build-brief : `--stacktrace`, puis le log brut dont il donne le
chemin, puis `build-brief --mode raw` (sortie intégrale) ; rapports de tests dans
`build/test-results/`, `build/reports/tests/`. Gradle brut seulement si `build-brief`
manque, pour `--stop`/`--status`/`--version`, ou en dernier recours avec le préfixe
`BUILD_BRIEF_BYPASS=1`. Ex-règle `~/.claude/rules/build-brief.md`, reprise de
`~/.copilot/instructions/`.

#### Garde-fou

Hook `PreToolUse` sur `Bash` (`hooks/gradle-guard.py`) : la commande est découpée en
segments (`&&`, `||`, `;`, `|`, `&`, parenthèses, `$( )`, retours à la ligne ; guillemets
respectés, corps des heredocs ignorés). Un segment dont le premier mot (après les
`VAR=…` et `time`/`nohup`/`exec`/`command`/`env`) est `gradle`, `gradlew` ou un chemin
qui finit par l'un d'eux est refusé (`permissionDecision: "deny"`). Le message donne la
commande corrigée (`build-brief rewrite`) et l'escalade ci-dessus.

Laissés passer : `build-brief` absent du PATH, segment préfixé par `BUILD_BRIEF_BYPASS=1`,
appel dont toutes les options sont `--stop`, `--status`, `--version` ou `-v`, commande
illisible (guillemet non fermé). Non inspectés : `bash -c '…'`, `eval`, scripts, builds
lancés par l'IDE.

L'ancien lien `~/.claude/rules/build-brief.md`, devenu mort, est retiré par le ménage de
`./install.sh`, puis `~/.claude/rules/` s'il est vide ; les liens `rules` des dossiers de
profil, devenus morts, disparaissent à la régénération qui suit.

### `session-analysis`

**Rôle** : analyser l'usage des agents avec [AgentsView](https://agentsview.io) — rapport
sur les 30 derniers jours (`/session-analysis:report`) et bilan de la session en cours
(`/session-analysis:session`), avec ce qui s'est amélioré ou dégradé et des pistes
d'amélioration ; et [feedback de session](#feedback-de-session) : les problèmes sur les
skills, plugins, hooks et consignes sont classés seuls en fin de session dans une base de
constats, et l'utilisateur n'est sollicité qu'au 3ᵉ cas identique. Les skills ne se lancent
qu'à la demande (`disable-model-invocation`) ; le feedback est désactivé tant qu'il n'est pas
réglé.

**Fichiers** : `plugins/session-analysis/` (`skills/{report,session,config,analyze,feedback,improve}/SKILL.md`,
`bin/agentsview-up`, `bin/session-analysis-collect`, `bin/session-analysis-feedback`,
`bin/session-analysis-hook`, `lib/feedback.py`, `hooks/hooks.json`,
`tests/feedback.test.py`, `setup.sh` : installe AgentsView, `status` note s'il manque ou ne
tourne pas) ; hors du plugin, le binaire `agentsview` (`~/.local/bin`, ou `/usr/local/bin`
s'il est inscriptible) et ses données (`~/.agentsview/`), les réglages du feedback
(`.session-analysis.json` dans `~` et les projets) et son état
(`~/.local/state/session-analysis/`). **Dépend de** : [`gh-watch`](#gh-watch) (ouverture
de session et notification du feedback). **Activé dans** : le profil de référence et `lean`
(pas `vidal`, profil harnais).

**Prérequis** : `python3`, `curl` (installation d'AgentsView), `git` ; Linux ou macOS. Les
transcripts lus sont ceux de Claude Code ; les autres agents (Copilot…) ne sont vus qu'à
travers AgentsView. **Cursor** : les hooks du feedback n'y font rien (`CURSOR_VERSION`).

Tests : `python3 plugins/session-analysis/tests/feedback.test.py` (HOME de test, faux
`claude`, notifications dans un fichier).

#### Installation hors de ce dépôt

Le plugin ne dépend que de `gh-watch`, installé avec lui :

```bash
claude plugin marketplace add yoannwicker/claude-tools   # ou un clone local
claude plugin install session-analysis@claude-tools
curl -fsSL https://agentsview.io/install.sh | bash        # AgentsView, si absent
```

Depuis un clone, `./install.sh plugin session-analysis` fait les deux (AgentsView n'est
installé que s'il manque ; `agentsview update` le met à jour). Au retrait, AgentsView reste
installé : `status` le signale avec la commande pour l'enlever.

#### AgentsView

`agentsview-up` (dans le PATH de l'outil Bash) lance le serveur en arrière-plan
(`agentsview daemon start`) s'il ne tourne pas, attend qu'il réponde et écrit son URL
(par défaut `http://127.0.0.1:8080`, interface web comprise). Les deux skills passent par
lui.

#### Collecte

`session-analysis-collect` fixe la méthode, pour que deux rapports restent comparables :

- `report --out <dossier> [--days 30] [--top 4] [--project <p>]…` : API AgentsView
  (`/api/v1/analytics/*`, `from`/`to` explicites) en global puis pour chaque projet suivi
  — les 4 plus gros de la période en messages, ou ceux passés par `--project` (nom
  AgentsView : `claude_tools`) — et transcripts des sessions de la période
  (`agentsview session list --include-source`, dédoublonnés par `uuid`). Écrit les réponses
  brutes, `transcripts.json` et `indicators.json`, le tableau d'indicateurs (mêmes clés à
  chaque fois), dont le bloc `feedback` tiré de la [base de constats](#feedback-de-session)
  (constats vus sur la période par statut et angle, au seuil, régressions, cibles les plus
  citées), en global et par projet.
- `session --out <dossier> [<id>]` : resynchronise une session (par défaut la plus récente
  du dossier courant) et écrit `session.json`, `health.json` (note, pénalités) et
  `transcript.json`.

Compteurs des transcripts : outils appelés, premiers mots des commandes Bash de lecture
(`sed`, `grep`, `cat`, `find`, `python3`…), appels MCP IntelliJ, appels `gh`/`gpr`
(seulement quand ils sont la commande, pas un mot d'un chemin), erreurs d'outils par type
(refus d'isolation worktree, hook `[nom]`, refus de l'utilisateur par outil, classifieur
du mode auto, projet inconnu du MCP IntelliJ, échec `gh`/`gpr`), modèles.

#### `/session-analysis:report`

`/session-analysis:report [projet…] [--days N]` : collecte, puis rapport en français —
méthode, vue d'ensemble, vue par projet, évolution (amélioré / dégradé / stable),
constats avec un tableau par projet et une colonne *Concerné*, retours de la base de
constats (au seuil, reportés, rejetés, corrigés, régressions), synthèse constats × projets, pistes d'amélioration avec l'indicateur qui dira si elles ont marché. Le skill
porte les règles d'analyse (vérifier une cause dans les transcripts : l'extrait de
`signal-sessions` est le premier message de la session, pas l'appel en échec ; « trop peu
pour conclure » sous 5 sessions notées…). Ce qui est propre au dépôt — où ranger le
rapport et ses indicateurs bruts, avec quel rapport précédent le comparer, que faire des pistes — vient de ses
consignes (`AGENTS.md`, `CLAUDE.md`) ; sans consigne, le rapport est rendu dans la
conversation. Pour ce dépôt : [docs/README.md](docs/README.md).

#### `/session-analysis:session`

`/session-analysis:session [id]` : bilan court de la session en cours (identifiant donné au
skill par `${CLAUDE_SESSION_ID}`) ou de celle passée en argument — note et pénalités,
volume, échecs et refus avec leur cause, allers-retours, qualité des prompts, respect des
consignes chargées —, puis 3 pistes au plus, un conseil pour la suite et les constats déjà
connus des cibles en cause. Rendu dans la conversation, rien n'est écrit.

#### Feedback de session

Recueillir sans effort ni coût par tour les problèmes de la config (skills, plugins, hooks,
consignes, MCP), reconnaître ceux qui reviennent, et ne solliciter l'utilisateur que sur un
problème avéré : **3 sessions** avec le même constat. Conception :
[docs/pistes-amelioration/1-feedback-sessions.md](docs/pistes-amelioration/1-feedback-sessions.md).

```
session ─ événement notable sur une cible observée ? ── non ──→ rien n'est écrit
              │ oui (à la fermeture)
              ▼
   ~/.local/state/session-analysis/sessions/<id>.json   état local, temporaire
              │ claude -p /session-analysis:analyze, en arrière-plan
              ▼
   base de constats : occurrence ajoutée à un constat, ou nouveau constat
              │ 3 sessions sur un constat ouvert, ou régression
              ▼
   notification (clic) + rappel au démarrage → /session-analysis:feedback
   Ouvrir (→ /session-analysis:improve) │ Reporter │ Rejeter │ Séparer
```

**Réglages** (`/session-analysis:config`, ou `session-analysis-feedback config …`) :
`.session-analysis.json` à la racine du projet (dépôt principal, même depuis un worktree ;
commitable) et dans `~`. Désactivé par défaut ; le fichier du projet l'emporte sur celui de
`~`, et dans un fichier la clé la plus précise (cible exacte > plugin > `"*"`).

```json
{ "feedback": { "enabled": "on",
                "targets": { "*": "off", "plugin:git-nav": "on", "hook:build-brief": "on" },
                "base": "docs/feedback", "model": "sonnet", "notes": "on" } }
```

`enabled` : projet observé (dans `~` : défaut pour tous, et `projects` : `{"*": "off",
"claude_tools": "on"}`, nom AgentsView). `targets` : cibles observées, `skill:<nom>`,
`plugin:<nom>`, `hook:<nom>`, `consigne:<fichier>`, `mcp:<nom>`, `session`, `"*"` ; une
cible de plugin (`skill:git-nav:pr`, `hook:build-brief`) suit son `plugin:<nom>` sauf
réglage exact. `base` : emplacement de la base, relatif au dossier du fichier (défaut
`~/.local/state/session-analysis/`). `model` : modèle de l'analyse (`sonnet`). `notes` :
notes de Claude pendant la session (`off` ; voir plus bas). Dans `~`
seulement, `claude` : commande lancée pour l'analyse (`claude`).

**Hooks** (`hooks/hooks.json` → `bin/session-analysis-hook`, sans LLM, jamais bloquants) :

- `SessionStart` : rappel des constats au seuil sans décision
  (« N constat(s) récurrent(s) à décider … : /session-analysis:feedback ») ; purge des
  états de plus de 30 jours ; si `notes` est `on` pour le projet, consigne courte donnée à
  Claude (contexte ajouté, rien ailleurs).
- `UserPromptSubmit` : un message `fb: …` est noté dans l'état de la session sans être
  envoyé à Claude (refusé, avec une ligne d'explication, si le projet n'est pas observé).
- `SessionEnd` : relit le transcript (dédoublonné par `uuid` ; reprise d'une session : la
  suite seulement) et en tire les événements notables — erreurs et refus d'outils, refus de
  hook, refus du mode auto, interruptions — avec leurs cibles : skill en cours (lancé par
  `Skill` ou en commande), plugin d'un MCP (`mcp__plugin_<p>_…`) ou d'une commande de son
  `bin/`, hook nommé dans le message de refus. Aucun événement sur une cible observée et
  aucune note (`fb:` ou de Claude) : rien n'est écrit. Sinon l'état est écrit (événements, compteurs,
  messages de l'utilisateur et commits de la session, coupés et masqués) et l'analyse lancée,
  détachée : `claude -p --no-session-persistence --model <model> "/session-analysis:analyze
  <id>"`, journal dans `~/.local/state/session-analysis/logs/`.

Pas de hook à chaque tour : le transcript contient déjà tout, relu une fois à la fermeture.

**Notes de Claude** (`notes: on`) : le transcript ne montre que les traces (erreurs, refus,
corrections) ; ce qui coince sans erreur — consigne ambiguë ou contradictoire, étape d'un
skill devinée ou contournée, skill ou outil qui manquait — seul Claude le voit. La consigne
donnée au démarrage lui fait lancer `session-analysis-feedback note "<ce qui a coincé>"
--cible <type>:<nom>` (session : `$CLAUDE_CODE_SESSION_ID`), sans interrompre le travail.
La note rejoint l'état de la session (source `claude`) et suffit à lancer l'analyse, qui la
vérifie dans la session avant de la classer. Désactivées, ou sous la session d'analyse, la
commande ne note rien. En mode auto, elle passe sans demande ; sinon, l'autoriser une fois
(`Bash(session-analysis-feedback note:*)`).
Anti-boucle : la session d'analyse porte `SESSION_ANALYSIS_ANALYZING=1`, qui fait sortir
tous les hooks du plugin, et ne laisse pas de transcript ; une analyse en cours n'est pas
relancée.

**Base de constats** (`index.md` généré, `constats/<id>-<slug>.md`, verrou `.lock`) : un
constat par problème, front matter (`id`, `cible`, `angle` parmi déclenchement, résultat,
friction, consignes, outillage, manques, `description` d'une ligne qui sert à le
reconnaître, `statut` ouvert / reporté / rejeté / corrigé, `depot` où vit la cible,
`notifie`, `regression`), puis ses **occurrences** (date, projet, session, source
`claude` ou `utilisateur`, extrait de 300 caractères au plus, secrets masqués : en-têtes
`Authorization`, `token=`, identifiants d'URL, jetons GitHub, OpenAI, Slack, AWS, JWT) et
ses **décisions**. Une occurrence par session ; une occurrence sur un constat corrigé le
rouvre (régression). L'état des sessions reste toujours local ; la base se déplace par
`base`, et peut être commitée.

**Base synchronisée par git** : `base` peut être un dossier ou l'URL d'un dépôt git (GitHub,
GitLab : `git@github.com:yoannwicker/session-feedback.git`, `https://…`, `file://…`).
Une URL est clonée au premier usage dans `~/.local/state/session-analysis/repos/<hôte>/<chemin>`
(clone géré par l'outil). La synchronisation se détecte seule :

| `base` | Git |
|---|---|
| URL, ou dossier racine d'un dépôt git qui a un dépôt distant | pull avant chaque lecture ou écriture, commit et push après chaque écriture |
| Dossier à l'intérieur d'un dépôt (ex. `docs/feedback` d'un projet) | rien : jamais de commit sur la branche de travail, l'utilisateur commite |
| Dossier hors git | rien |

Dans une base synchronisée : message de commit parlant (`Constat 0007 (hook:build-brief) :
…`), `.gitignore` posé au premier commit (`index.md`, `.lock` : `index.md` est régénéré après
chaque pull, jamais de conflit dessus), pull et push en échec (hors ligne, conflit) sans
bloquer l'écriture locale (avertissement ; le push suivant emporte tout), pull en arrière-plan
au démarrage des sessions (`session-analysis-feedback sync --all`). Dépôt à garder privé : les
extraits viennent des conversations. Deux machines qui créent un constat au même moment
peuvent lui donner le même id ; rare, à corriger à la main.

Les bases utilisées sont listées dans `~/.local/state/session-analysis/bases` : seuil, rappel
et rapport les lisent toutes, et deux clones du même dépôt n'y comptent qu'une fois.

**`session-analysis-feedback`**, seul à écrire dans la base : `config`, `list [--due]
[--all] [--json]`, `show`, `new`, `occur`, `status`, `split`, `due`, `note`, `extract <session>`
(matière de l'analyse), `done <session>`, `notify-due`, `sync [--all]`, `locate <cible>` (dépôt de la
cible : clone du marketplace d'un plugin installé depuis un dossier, sinon le projet),
`open <id>` ; `--base` sinon la base du dossier courant, un id introuvable est cherché dans
toutes les bases.

**Skills** :

- `/session-analysis:analyze <session>` — en arrière-plan, sans question : lit l'extrait,
  garde au plus 6 problèmes sur des cibles observées (et les notes `fb:` et de Claude,
  vérifiées dans la session), les rattache à un
  constat de l'index (même cible et même cause) ou en crée un, puis `done` et `notify-due`.
- `/session-analysis:feedback [id]` — constats au seuil, un par un : **Ouvrir** (dans le
  dépôt de la cible : suit `improve` sur place, sinon `open` ouvre une session sur ce dépôt),
  **Reporter** (reproposé au prochain rapport), **Rejeter** (raison notée ; les occurrences
  suivantes s'ajoutent et le rapport les montre), **Séparer** (occurrences mal classées
  vers un nouveau constat). Lancé par la notification (une par constat), le rappel au
  démarrage, ou à la main.
- `/session-analysis:improve <id>` — dans le dépôt de la cible : cause, correction proposée,
  **Appliquer** / **Ajuster** / **Annuler**, commit (le push reste à demander), constat
  passé à corrigé avec le commit.
- `/session-analysis:config` — règle projets, cibles, base, modèle et notes de Claude.

### `review`

**Rôle** : revue de code par un agent dédié (contexte isolé, regard non ancré sur la
session) — relire son propre diff (`/review:diff`), relire la PR d'un collègue, ou plusieurs
PR liées ensemble (pile de PR, même sujet), et y poster les commentaires retenus
(`/review:pr`), remettre en question les décisions d'une PR ou de son propre travail —
architecture, fonctionnel, ticket — (`/review:decisions`, aussi proposée par les deux
premiers), relire soi-même une PR à l'aide d'une carte et de vues à la demande, dans une
session séparée (`/review:manual`), traiter les retours reçus sur sa PR (`/review:feedback`). Chaque point est priorisé avec un conseil et validé avant d'être
envoyé ou traité. Les skills ne se lancent qu'à la demande (`disable-model-invocation`),
y compris par [`review-watch`](#review-watch-reviewpr-auto-reviewfeedback-auto), qui les lance d'office à la demande de review
(`/review:pr-auto`) ou au retour de revue reçu sur mes PR (`/review:feedback-auto`).

**Fichiers** : `plugins/review/` (`agents/{reviewer,challenger,mapper}.md`,
`skills/{diff,pr,decisions,manual,feedback,pr-auto,feedback-auto}/SKILL.md`, `pr-expectations.md`, `validation.md` et
`ticket.md` communs aux skills, `decisions.md` commun à `decisions`, `pr` et `diff`, `auto.md` commun à `pr-auto` et `feedback-auto`,
`bin/{review-post,review-watch,review-map-html}`, `systemd/review-watch.{service,timer}`,
`tests/{review-post,review-watch,review-map-html}.test.sh`, `setup.sh`) ;
hors du plugin, les liens `~/.local/bin/review-watch`,
`~/.config/systemd/user/review-watch.{service,timer}` et
`~/.config/claude-tools/watchers.d/review-watch` (déclaration auprès de
[`gh-watch`](#gh-watch)) posés par `setup.sh`, le drop-in
`review-watch.timer.d/interval.conf` écrit par `review-watch interval`, la config
`~/.config/claude-tools/review.json` (section `watcher`) et l'état `~/.local/state/claude-tools/review-watch/`
(non versionnés). **Activé dans** :
le profil de référence et `vidal` (pas `lean`).

**Prérequis** : `git`, `python3` ; `gh` authentifié (`/review:pr`, `/review:feedback`) ;
plugin [`gh-watch`](#gh-watch) (dépendance déclarée, installé automatiquement : mécanique
commune des watchers et supervision) ; plugin [`git-nav`](#git-nav) pour chercher une PR par mots-clés dans `/review:pr` (`gpr`).
Lecture du ticket : MCP Atlassian (`getJiraIssue`) pour JIRA, sinon la CLI Atlassian `acli`
connectée (`acli jira workitem view --fields '*all'`, `comment list` ; sessions sur le
[jeton longue durée](#connexion-jeton-longue-durée)), `gh` pour une issue GitHub ; sans eux,
la revue se fait sans le ticket. Outils IntelliJ utilisés par l'agent s'ils répondent (plugin [`intellij`](#intellij)),
sinon recherche classique. Mode auto (`review-watch`) : systemd utilisateur ; app Herdr ou herdr
facultatifs (sinon analyse en fond, reprise dans `gnome-terminal`) ; `python3-gi` avec
`Notify 0.7` pour le clic des notifications (sinon `notify-send`, sans clic). Tests :
`bash plugins/review/tests/review-post.test.sh`, `bash plugins/review/tests/review-watch.test.sh` et
`bash plugins/review/tests/review-map-html.test.sh`
(faux `gh`, `claude`, `herdr`, `herdr-app`, `hc`, rien n'est publié ni lancé) ; pas de mod : `claude plugin test` ne s'applique pas.

**Cursor** : skills et agents (`reviewer`, `challenger`, `mapper`) repris tels quels par Cursor
(`/review:pr` y est la skill `pr`, les agents des sous-agents) ; la surcharge
(`./install.sh plugin --cursor review`, voir [Avec Cursor](#avec-cursor)) lie `review-post`
(`/review:pr`) et `review-map-html` (`/review:manual`) dans `~/.local/bin`. Le
mode auto reste à Claude (`review-watch` lance `claude`).

#### Installation hors de ce dépôt

Le plugin ne dépend que de [`gh-watch`](#gh-watch), installé avec lui (`git-nav` en plus
seulement pour la recherche de PR par mots-clés) :

```bash
claude plugin marketplace add yoannwicker/claude-tools   # ou un clone local
claude plugin install review@claude-tools
```

Le mode auto (`review-watch`) demande en plus ses liens hors du plugin (commande dans
`~/.local/bin`, unités systemd) : passer par un clone, `./install.sh plugin review`, puis
`review-watch enable` (ou `/review:pr-auto`, qui le propose).

#### PR expectations

Ce qu'on attend d'une PR, commun aux trois skills (`pr-expectations.md`) : conforme à la
demande, conforme aux normes en vigueur (code, tests, commits, PR), sûre, et en un seul
sujet. Le skill rassemble les normes du dépôt et de la session, sans viser un outil
particulier, et les transmet à l'agent ; le dépôt l'emporte. La branche est jugée comme du
travail en cours : diff d'ensemble, commits `fixup!` acceptés.

**Niveau d'exigence** : le dépôt déclare dans ses instructions, critère par critère
(fiabilité des données, contrat, réversibilité, sécurité, robustesse, performance,
traçabilité, maintenabilité, tests, UX, documentation), un niveau `faible`, `normal` ou
`élevé`, avec son pourquoi et des surcharges par chemin. Un critère non déclaré est
déduit du reste du contexte (README, instructions, glossaire, ADR, ticket, session) sur un
fait écrit, source citée, sinon `normal` ; les niveaux déduits sont montrés à la
validation, et la revue propose le texte qui les déclarerait. Chaque constat porte son
critère : en `faible`, seul un défaut avéré compte (pas de `[nit]`) ; en `élevé`, l'agent
cherche activement et tout manque de garde-fou est indispensable. Ce que la CI garantit
déjà n'est pas relu.

**Criticité** : ce que coûterait une erreur une fois mergée, `basse`, `moyenne`, `haute`
ou *contexte manquant* (infrastructure ou système externe flou, données ou environnement
invisibles, fichiers non lus) ; elle donne les zones à relire et le retour arrière.
Relecture humaine requise si `haute` ou contexte manquant. D'où elle vient : déjà donnée
par la PR ou un message (repris, rien de plus n'est publié) ; sinon un skill de la session
qui évalue le risque d'une PR, lancé à la publication ; sinon l'évaluation de l'agent.
`/review:pr` la met en tête de la validation (alerte de relecture humaine) et, si la PR
n'en donnait pas et sans skill, en tête du corps de la review ; `/review:diff`, si rien
ne la donnait, quel que soit le niveau, demande une fois les retours traités s'il faut
évaluer le risque de la PR : par le skill de la session s'il y en a un, sinon par le
plugin, avec le paragraphe « Criticité » tiré de l'évaluation de l'agent mise à jour des
corrections (niveau, zones, retour arrière, et « relecture humaine conseillée » quand
elle est haute ou le contexte manquant), à mettre dans la description de la PR.

**Suivi des points** : chaque point posté par `/review:pr` a un statut — ⏳ ouvert,
✅ corrigé (vérifié dans le code), 💬 justifié, ☑️ accepté tel quel (optionnel ou
discutable décliné), 📌 reporté (seulement avec le lien d'un ticket ou d'une issue),
🗨️ en discussion —, tenu dans un commentaire de la PR par relecteur
(`<!-- review:suivi -->`), avec ce qui reste par conseil. Le relecteur fait foi : il le
crée à sa première relecture et le maintient à chacune des suivantes ; l'auteur annonce ses statuts dans ses réponses de
fil (`/review:feedback`), que la reprise vérifie.

**Suivi de la relecture manuelle** : `/review:manual` tient le sien, séparé
(`<!-- review:suivi-manuel -->`), avec un état en plus — ⏳ en cours (posé dès le
lancement), ✔️ terminée (remarques et statuts, ce qui reste), ✖️ abandonnée (`--cancel`).
Tant qu'il est en cours, ou qu'un point indispensable ou recommandé y reste ouvert,
l'approbation est bloquée (voir [`/review:manual`](#reviewmanual)).

#### Agent `reviewer`

Lancé par `/review:diff` et `/review:pr` (`review:reviewer`), en lecture seule (Bash
limité par consigne à `git`/`gh` en lecture). Rend du JSON : résumé, proposition de
découpage éventuelle, conformité au ticket, écarts aux normes de commit et de PR, constats
(`fichier:ligne` côté nouveau, conseil, gravité, critère d'exigence, catégorie `bug`/`securite`/`tests`/`conformite`/`lisibilite`/`refactoring`/`coherence`, scénario d'échec,
suggestion, à approfondir ou non), remarques non ancrées. Chaque constat est revérifié
contre le code par le skill avant d'être montré. Juge contre [les PR expectations](#pr-expectations), avec
le bloc « Normes » transmis par le skill.

- **Périmètre** : seulement les lignes ajoutées ou modifiées ; le code autour sert à
  comprendre, jamais de cible.
- **Normes en vigueur** : le bloc « Normes », complété par les `AGENTS.md`, `CLAUDE.md`,
  `CONTRIBUTING*` des dossiers touchés ; une règle explicite enfreinte (doc à mettre à
  jour, fichier à ne jamais versionner, convention) est un constat `conformite`
  indispensable.
- **Sûr** : comportement ajouté ou modifié sans test (ou test affaibli) → constat
  `tests` ; contrat, données ou vérification de CI touchés sans précaution.
- **Commits et PR** : écarts aux normes de commit et de PR, rendus dans `messages` et
  montrés comme des points (`commit <sha>` ou `PR`), conseil recommandé au plus, jamais
  bloquant pour l'approbation.
- **Conformité au ticket** : si `/review:diff` ou `/review:pr` a trouvé un ticket
  (`ticket.md` : clé JIRA ou issue GitHub dans la branche, le titre, la description de la
  PR ou les commits ; lu avec ses commentaires et l'US parente), le diff est comparé à la
  demande — les décisions prises dans les commentaires primant sur la description. Chaque
  écart (`ajout` hors périmètre, `retrait` d'une partie demandée, `changement` de
  direction) doit être justifié (ce qui change et pourquoi) dans la description de la PR,
  un commentaire du ticket ou un message de commit : justifié, il est montré pour
  information avec sa source ; sinon c'est un point `🔎`, indispensable si un critère
  d'acceptation n'est pas tenu ou est contredit, recommandé sinon. Pas de ticket trouvé
  ou lisible : dit en une ligne, la revue continue sans.
- **Refactoring, exceptionnel (3 au plus par revue)**, dans quatre cas seulement :
  - **A.** piste soumise par le lanceur (`--refacto "<piste>"`) : évaluée (faisabilité,
    périmètre, risques) ;
  - **B.** le code ajouté tord trop l'existant (booléen ajouté pour un cas particulier,
    branche greffée au milieu d'une fonction, contrat contourné) : extension propre la
    plus petite ;
  - **C.** doublon d'un flux métier existant : même opération sur les mêmes objets
    métier, existant nommé (`fichier:ligne`) et atteignable sans nouvelle dépendance,
    proposition « utiliser `X` au lieu de ce bloc », écart de comportement explicité ;
  - **D.** renommage hors du diff pour un concept métier : clarifier un concept existant
    que le nouveau rend ambigu, ou finir un remplacement que la PR ne fait qu'en partie
    (occurrences restantes listées).

  Toujours ancré sur la ligne ajoutée, conseil au plus « recommandé ». Jamais de
  renommage hors cas D, de style ni d'« amélioration » de code non touché.
- **Découpage** : diff qui mêle plusieurs sujets fonctionnels (hors corrections de bug)
  dont l'un amène une notion très différente ou dépasse ~300 lignes ajoutées → découpage
  proposé (sujets, fichiers, ordre, dépendances), avec une forme par partie :
  - **commits ou PR** si elle est relativement proche du reste et en dépend, plus une
    **tâche à ajouter sur l'US** si le projet suit ses US dans un outil de tickets (JIRA,
    issues GitHub… : clé ou numéro dans la branche, le titre ou les commits) ;
  - **US séparée** si elle est très séparée du reste, et/ou s'il reste des points
    métier à trancher qui peuvent l'être plus tard (titre, description, points ouverts).
- **Lot de PR** (`/review:pr` sur plusieurs PR) : un agent relit chaque PR sur son seul
  diff (dans une pile, son incrément sur la PR d'en dessous ; un défaut corrigé plus haut
  dans la pile n'est qu'une remarque), les autres servant de contexte ; un agent de plus
  relit **le croisement** : seulement les constats `coherence` entre PR — contradiction
  (comportement, contrat ou règle métier changés de façon incompatible, toujours `🔎`),
  doublon, conflit de merge, et pour une pile : PR qui s'appuie sur ce que celle d'en
  dessous ne fait pas, PR qui ne marche pas mergée seule dans l'ordre, changement dans la
  mauvaise PR. Ancré sur la ligne d'une PR, l'autre côté cité (`autre`).

#### Priorisation et validation

Commune aux trois skills (`validation.md`). Conseil par point : **indispensable** (bug,
faille, règle explicite enfreinte), **recommandé**, **optionnel**, **discutable** (gain
incertain, se défend dans les deux sens), **très contestable** (goût, doute, coût
supérieur au gain) ; tri par conseil puis gravité.

- Par défaut, **en liste** : tableau numéroté puis une question — *Tout sauf « très
  contestable »* (recommandé), *Indispensables seulement*, *Tout*, ou numéros et
  reformulations en texte libre.
- **Un par un** seulement pour les points `🔎` (arbitrage métier, plusieurs solutions,
  refactoring, découpage, écart au ticket non justifié, désaccord probable) : explication,
  extrait, options, question dédiée.
- Rien n'est envoyé ni modifié avant la fin de la validation.

#### `/review:diff`

`/review:diff [base] [--refacto "<piste>"]` : commits de la branche depuis sa base
(l'argument, sinon la base de sa PR, sinon la branche par défaut d'`origin`) plus le
working tree et les fichiers non suivis. Après validation, les corrections retenues sont
appliquées dans le working tree, **sans commit ni `git add`** ; un découpage accepté donne
un plan de commits à appliquer avec [`/git-tidy:commits`](#git-tidycommits), les branches
des PR à créer, la partie à sortir pour une US séparée, et les brouillons de tâche ou
d'US à reporter dans l'outil de tickets. Un écart au ticket non justifié est soit corrigé
dans le code, soit justifié : le texte est rédigé, avec où le mettre (description de la
PR, commentaire du ticket, message de commit), rien n'est posté. `--decisions` (sinon une
question au départ, *Code et décisions* recommandé s'il y a un ticket ou plus de 300
lignes ajoutées) ajoute la [revue des décisions](#reviewdecisions) en mode auteur : agent
`challenger` en parallèle, décisions présentées après la validation, corrections et
choix assumés. Relecture humaine requise sur la PR de la branche (même règle que
`/review:pr`) : la fin propose une [relecture guidée](#reviewmanual) de la branche dans une session
séparée (`review-watch open`).

#### `/review:pr`

`/review:pr <numéro… | recherche> [--refacto "<piste>"] [--decisions]` : PR d'un collègue (recherche par
`gpr list`), relue sans s'y placer. `--decisions` (sinon une question au départ, *Code et
décisions* recommandé s'il y a un ticket ou plus de 300 lignes ajoutées ; pas en
`--prepare` ni en reprise sans le flag) ajoute la [revue des décisions](#reviewdecisions) :
agent `challenger` par PR en parallèle des `reviewer`, décisions présentées après la
validation des points, commentaires gardés postés dans la même review et comptés pour
l'approbation et le suivi. Chaque point est montré **tel qu'il sera posté**
(langue de la PR, préfixe `[bloquant]`, `[nit]` ou `[question]` selon le conseil, bloc
`suggestion` pour un remplacement exact). Un écart au ticket non justifié devient une
demande de justification à l'auteur (sur sa ligne, sinon dans le corps de la review). Les
commentaires validés sont **postés
directement**, en une review `COMMENT` (jamais de demande de changements), par
`review-post`.

**Approbation** : quand plus aucun point gardé n'est indispensable ni recommandé (ni
découpage gardé, ni point de mon suivi encore ouvert ou en discussion sur un tel point à
la reprise, ni retour d'un autre relecteur encore ouvert et bloquant, indispensable ou
recommandé — fils non résolus, suivis, demande de changements non suivie), que la PR
n'est pas en brouillon, que la relecture humaine requise, s'il y en a une, est faite,
et qu'aucune [relecture manuelle](#reviewmanual) n'est en cours ni ne laisse de point
indispensable ou recommandé ouvert, le skill propose d'approuver (CI citée ; rouge, il
recommande de commenter seulement). Bloquée par la relecture manuelle, la review commence
par « ⏳ En attente de la relecture manuelle » et le suivi le dit. Les
points optionnels et les questions partent avec l'approbation ; rien de retenu donne une
approbation sans commentaire. Les points sur le contenu des commits ou de la PR (message,
titre, description) sont au plus recommandés et **ne bloquent pas** l'approbation (ni les
miens, ni ceux des autres relecteurs, même marqués `[bloquant]`) : approuvée malgré
eux, son message les rappelle (« à reprendre avant merge si possible »), et le suivi les
compte à part comme non bloquants.

**Relecture humaine** : si la [criticité](#pr-expectations) — donnée par la PR (bot ou
humain, dans sa description ou un commentaire), sinon évaluée par l'agent — demande une
relecture humaine et qu'aucun humain autre que l'auteur ne l'a encore faite (review approuvée ou avec demande de
changements, ou commentaire qui le dit ; hors bots et hors mes reviews faites avec ce
skill), la validation commence par une alerte (niveau, source, zones du diff à regarder
d'abord, ce qui manque pour un contexte manquant) et demande de relire soi-même : faite,
relecture guidée (lancée dans une session séparée, voir [`/review:manual`](#reviewmanual)),
à faire après (rappel en fin de publication) ou arrêter sans rien poster. En `--prepare`, l'alerte est seulement affichée.

Plusieurs PR (`/review:pr 83 84 85`, ou plusieurs choisies parmi les résultats de la
recherche) forment un **lot** relu ensemble : une **pile** (base de l'une = tête d'une
autre, rangée de bas en haut) ou des PR sur un **même sujet**, peut-être contradictoires.
Pour une seule PR comme pour un lot, les PR ouvertes de la même pile qui n'y sont pas
(`gh pr list`, de proche en proche, hors les miennes) sont proposées en plus. PR fermées,
mergées ou à moi retirées du lot ; toutes dans le dépôt courant. Un agent par PR plus un
pour le croisement (voir [Agent `reviewer`](#agent-reviewer)), lancés en parallèle ; un
seul tableau de validation (colonne `PR`, constats de croisement à la fin) ; puis une
review par PR, de bas en haut de la pile, dont le corps cite les autres PR du lot. Un
constat de croisement est posté sur la PR de sa ligne en citant l'autre côté, et la review
de l'autre PR y renvoie. Le ménage final couvre les worktrees et branches de chaque PR.

**Reprise** d'une PR déjà relue (lancée par `review-watch` quand l'auteur a réagi, ou
redemandée) : l'agent ne rapporte que ce qui a changé depuis le commit de ma dernière
review, et la validation commence par mes fils non résolus — réponse de l'auteur ou code
modifié, avec pour chacun le statut proposé et l'action qui va avec : **résoudre**
(statut réglé), **répondre** (texte tel qu'il sera posté ; en discussion) ou **laisser**
(ouvert) ; les points de mon suivi sans fil suivent la même règle. Après validation,
réponses (`addPullRequestReviewThreadReply`) et résolutions (`resolveReviewThread`) sont
faites en plus de la review des nouveaux points.

**Retours des autres** : les fils non résolus et suivis des autres relecteurs sont lus
à chaque relecture, avec leur conseil (celui de leur suivi, sinon leur préfixe, sinon
évalué) ; montrés pour information à la validation, donnés à l'agent pour ne pas les
redire, et pris en compte pour l'approbation.

**Suivi** : après chacune de mes relectures qui publie quelque chose (review,
approbation, réponses ou résolutions), le commentaire de [suivi](#pr-expectations) est
créé (`addComment`) ou mis à jour (`updateIssueComment`) : anciens points avec leurs
statuts validés, nouveaux points ouverts, chacun relié à son fil, et ce qui reste (une
approbation sans point le dit). Le compte rendu donne son lien.

`review-post <pr> <review.json> [--approve] [--replace-pending] [--dry-run]` (`bin/`, dans le PATH de
l'outil Bash) évite les deux échecs vus en publiant par `gh api` (constat 2 de
[l'analyse du 23/10](docs/analyses-sessions/2026-10-23.md)) :

- un commentaire dont la ligne n'est dans aucun hunk du diff (lignes ajoutées ou de
  contexte, côté nouveau) passe dans le corps de la review (`chemin:ligne` — texte) au lieu
  de faire échouer la publication (`Line could not be resolved`) ;
- une review en attente à soi sur la PR (qui bloque toute nouvelle review) arrête le
  script (code 3, avec son lien) ; le skill demande alors de la garder ou de la supprimer
  (`--replace-pending`).

`--approve` publie une approbation (`APPROVE`) au lieu d'un commentaire, corps et
commentaires facultatifs.

Dernière étape, seulement si un worktree ou une branche a été créé pour la revue (par
l'app Herdr, `review-watch`, [`/git-nav:pr`](#git-nav), `gh pr checkout`, à la main…) : un worktree lié à la
tête de la PR, ouvert dans la conversation ou à la branche au nom de revue
(`agent/review-<n>-…`, `pr-<n>`…), sinon le skill demande ; et les branches de revue de
cette PR restées sans worktree. Si le worktree est propre et que le commit de chaque
branche est sur `origin`, le skill propose de supprimer le worktree et sa branche locale
ensemble (`git worktree remove` sans `--force`, `git branch -D`), en sortant d'abord la
session s'il y tourne. Un worktree ouvert dans Herdr est retiré par `herdr worktree remove`,
qui ferme son workspace mais garde la branche, supprimée juste après : si la session y
tourne, les deux sont lancés détachés en dernier (échecs dans
`~/.cache/claude-tools/review-cleanup.log`).

#### `/review:decisions`

`/review:decisions [numéro | recherche]` : revue des **décisions** d'un diff, pas de ses
bugs — seule, ou proposée par `/review:pr` et `/review:diff` en même temps que leur revue
(déroulé commun : `decisions.md`). L'agent `review:challenger` (lecture seule, mêmes
outils que `reviewer`, `agents/challenger.md`) relève les décisions en cinq familles :
architecture, fonctionnel, écart au ticket, contrat et données, non-décisions (choix
implicites jamais tranchés). Pour chacune : le choix fait, ce que demande le ticket ou la
norme, les alternatives, l'enjeu, et son verdict — **conforme** (une ligne, repliée) ou
**sujet** (au plus 10). Le skill vérifie chaque sujet (doublon d'un constat de `reviewer`
écarté) et demande mon avis **point par point** sur les sujets seulement (« Autre » pour
en discuter : code, appelants, historique). Rien qui fasse sujet : une ligne.

- **PR d'un collègue** (mode revue) : *D'accord avec le choix* (rien de posté), *À
  challenger*, *Question à l'auteur*, *Hors périmètre* (brouillon de ticket de suite).
  Les commentaires, préfixés par leur famille (`[architecture]`, `[fonctionnel]`,
  `[ticket]`, `[contrat]`, `[implicite]`), sont postés en une review `COMMENT` (seul :
  par `review-post`, sans jamais approuver ; depuis `/review:pr` : dans sa review) et
  suivis dans le même [suivi](#pr-expectations) que les autres points.
- **Mon propre travail** (ma PR, ou ma branche sans PR) : chaque point est traité sur
  place — *À corriger* (dans le working tree, sans commit), *Choix assumé*
  (justification), *Hors périmètre* (ticket de suite, justification qui y renvoie), *D'accord*.
  Les justifications vont dans une section `## Choix assumés` de la description de ma
  PR (`gh pr edit`, après accord), pour qu'aucun relecteur ne refasse le retour
  (`reviewer` et `challenger` en tiennent compte) ; sans PR, dans
  `$(git rev-parse --git-common-dir)/review-choices/<branche>.md`, que
  [`/git-tidy:pr-sync`](#git-tidypr-sync) et `/git-tidy:ready` reprennent dans la
  description à la création de la PR, puis suppriment.

#### `/review:manual`

`/review:manual [numéro | recherche] [--cancel]` : relecture humaine guidée, dans une
**session séparée et indépendante** — de la PR d'un collègue (mode revue) ou de mon
propre travail (mode auteur : ma PR ou ma branche). Lancée à la main, ou proposée
**seulement quand une relecture humaine est requise sur la PR** : par `/review:pr`
(question de relecture humaine, et ligne de fin si elle n'a été ni faite ni lancée) et
par `/review:diff` (branche avec une PR, même règle). Elle décrit sans juger — le maximum d'information,
concise et fidèle, pour que je repère moi-même ce qui ne va pas — et ne propose que ce
qui a lieu d'être.

- **La carte**, calculée une fois par l'agent `review:mapper` (lecture seule,
  `agents/mapper.md`) : résumé (besoin, livré, pas fait, en plus), endpoints ajoutés ou
  modifiés, base (migrations, colonnes, requêtes) et infra (entités, repositories,
  config, services externes) ajoutées ou modifiées, fonctionnalités touchées triées par
  risque — fonctionnel avant → après avec un exemple concret, technique, contrats, use
  case (point d'entrée et chaîne des symboles modifiés), tests qui le couvrent et ce qui
  n'est pas couvert, lignes, risques en faits, plages à lire, angles morts —,
  refactorings (quoi, pourquoi et sa source, ce qu'ils touchent, ce qui montre que le
  comportement est préservé), changements Hibernate / JPA par entité, chaque hunk classé
  par nature (comportement, refactoring, déplacement, renommage, généré, format…) et par
  couche (dont `sql` et `infra`), et la correspondance avec le ticket. Le skill vérifie le
  bruit (`git diff -w -M`, `--color-moved`, `difft` s'il est installé) : au moindre
  doute, un hunk reste visible.
- **Le résumé** d'abord (taille, lignes à vraiment relire, endpoints, base, infra,
  fonctionnalités par risque, ticket), suivi du **diff condensé** pour une petite PR
  (moins de 150 lignes à relire), sinon des **axes d'analyse** qui ont lieu d'être.
- **Le menu**, après chaque étape (`AskUserQuestion`) : 2 axes recommandés, *Autre axe*,
  *Terminer*, et la case « Autre » pour **mes retours** — remarque notée avec
  `fichier:ligne`, question à laquelle la session répond, ou numéro d'axe —, le menu
  revenant après chacun.
- **Les axes**, seulement s'ils ont du contenu : *Diff condensé* (code tel quel, bruit et
  refactoring repliés), *une fonctionnalité* (la fiche), *Use case et tests* (chaîne
  d'appels et tests, sans le code), *Refactoring* (quoi, pourquoi, ce que ça touche),
  *Hors refactoring* (seulement ce qui change le comportement, diff algorithmique),
  *SQL* (diff complet des migrations et requêtes, effet sur les données, réversibilité),
  *Hibernate / infra* (diff simplifié : par entité, champ, colonne, `nullable`, relation,
  `fetch`, `cascade`… avant → après ; repositories ; config), *Ticket*, *Exporter la carte
  en HTML* (grosse PR : page locale ouverte par `xdg-open`, générée par
  `bin/review-map-html <carte.json> <diff.patch> <sortie.html>` — page segmentée, une section
  à la fois choisie dans un sommaire latéral ou avec ←/→ (j/k) : résumé, fiche et diff de
  chaque fonctionnalité rendus par diff2html chargé depuis cdn.jsdelivr.net, refactoring,
  SQL, Hibernate, ticket, bruit replié ; rien n'est publié, les retours restent dans le
  menu).
- **Terminer** : en mode revue, mes remarques rédigées pour l'auteur, validées en liste,
  postées en une review `COMMENT` (`review-post`), puis le suivi manuel « terminé » ; si
  la revue de code est faite et que rien d'indispensable ni de recommandé ne reste, il
  propose d'approuver. Relancé sur un suivi terminé avec des points ouverts : reprise de
  ses fils (résoudre, répondre, laisser), que `/review:pr` lui laisse. `--cancel`
  abandonne le suivi. En mode auteur : corrections dans le working tree (sans commit) ou
  liste gardée.

**Ouvrir la session** : `review-watch open [<owner/repo#n | n>] [--worktree]` lance
`claude '/review:manual <n>'` dans l'app Herdr si sa fenêtre est ouverte, sinon dans un pane
herdr s'il tourne (onglet « manuelle #n » de l'espace ou du workspace du clone), sinon dans un terminal (réglage `terminal`, sinon `gnome-terminal`),
dans le dépôt courant s'il est celui de la PR, sinon dans son clone (comme `launch`). Sans
PR : `/review:manual` sur la branche du dossier courant. Pas de worktree par défaut (la
relecture lit le diff et l'API) ; `--worktree` en crée un, détaché sur la tête de la PR
(`agent/review-<n>-…`, retrouvé par le ménage), pour naviguer dans l'IDE.

#### `/review:feedback`

`/review:feedback [numéro]` : une de mes PR, par défaut celle de la branche courante. Fils de
review non résolus (GraphQL `reviewThreads`), chacun
analysé avec son code (fils obsolètes revérifiés) et classé par conseil selon
[les PR expectations](#pr-expectations) et les normes rassemblées, avec une suite :
**solution** (correctif précis), **options** (2-3, compromis, recommandation), **à
discuter** (arbitrage métier, désaccord, impact large : ce qui fait hésiter et une
réponse proposée) ou **déjà fait**, plus la réponse prévue sur le fil. Options et « à
discuter » sont validés un par un. Un retour sur le contenu des commits ou de la PR
(message, titre, description) est recommandé au plus, même marqué `[bloquant]` par le
relecteur.

Puis, au choix : *Corriger, répondre et pousser* (recommandé), *Corriger et répondre, sans
pousser*, *Corriger seulement*. Corrections seulement sur la branche de la PR (sinon
proposé : `/git-nav:pr <n>`), en un commit `--fixup` par commit visé (commit normal pour
un ajout), `git push` simple (à fondre plus tard avec `/git-tidy:commits`), puis réponses
sur les fils (`addPullRequestReviewThreadReply`). Les fils **traités** sont ensuite
résolus (`resolveReviewThread`) : corrigés et poussés, ou déjà faits. Ceux où l'on
conteste, explique sans changer le code ou pose une question restent ouverts pour le
relecteur, comme tous les fils si rien n'a été poussé. Une norme du dépôt qui réserve la
résolution au relecteur l'emporte.

Les **suivis** des relecteurs (commentaires `<!-- review:suivi -->`, voir
[PR expectations](#pr-expectations)) donnent le conseil de chaque fil, et leurs points
sans fil encore ouverts sont traités comme des fils (réponse groupée en commentaire de la
PR). Chaque réponse commence par le statut annoncé : « ✅ Corrigé dans `<sha>` », « 💬 »
et la justification, ou « 📌 Reporté : <lien> » — reporter exige le lien d'un ticket ou
d'une issue (le brouillon du ticket est proposé, le lien demandé à la validation) ; un
fil reporté avec son lien est résolu.

Retours arrivés en cours de session (une deuxième review après l'analyse) : les fils sont
relus au début de l'exécution puis juste avant la relance. Un fil absent de l'analyse (ou
un fil analysé qui a reçu un nouveau commentaire d'un relecteur) arrête l'exécution, qui
propose de l'analyser d'abord ; juste avant la relance, il l'empêche. Un message de
`review-watch` dans le pane fait relire les fils tout de suite.

Relance automatique : avec *Corriger, répondre et pousser*, une fois **tous** les fils non
résolus pris en compte (corrigés ou répondus, aucun laissé de côté, aucun échec), la review
est redemandée (`gh pr edit --add-reviewer`) aux relecteurs dont la dernière review n'est
pas une approbation (changements demandés, commentaires, review écartée), hors bots et hors
demandes déjà en attente. Sinon, aucune relance, et le compte rendu dit pourquoi. Les
points de suivi sans fil comptent comme des fils : tous traités, sinon pas de relance.

Compte rendu : un tableau lisible par un humain, une ligne par sujet — conseil, statut
(✅ corrigé, ✔️ déjà fait, 📌 reporté avec le lien du ticket ou de l'issue, 💬 répondu,
❌ rejeté, ⏸️ laissé de côté, 🆕 nouveau), comment (ce qui a changé et le commit,
l'argument, fil résolu ou laissé ouvert) —, puis les liens des réponses et la relance (ou
pourquoi aucune).

#### `review-watch`, `/review:pr-auto`, `/review:feedback-auto`

Lancer les skills d'office depuis GitHub, dépôt par dépôt : `/review:pr` à la demande de
review, `/review:feedback` (le plan de traitement) au retour de revue reçu sur mes PR.
Rien n'est posté ni répondu sans validation dans la session lancée.

**Événements**, cherchés par `review-watch poll` (timer systemd utilisateur
`review-watch.timer`, toutes les 5 min par défaut) :

- **review_requested** : notification GitHub `review_requested` sur la PR ouverte d'un autre (API
  `notifications`, lues comprises, depuis le passage précédent). La date de la demande vient
  de la timeline de la PR (dernier `ReviewRequestedEvent` pour moi ou une équipe) : une
  nouvelle demande (re-request) relance, une revue de ma part postée depuis la demande
  l'écarte. L'auteur d'une PR que j'ai relue a réagi (état `answered` de
  [`gh-watch board`](#gh-watch) : réponse dans un de mes fils, commentaire de la PR après
  mon dernier passage, fil de moi devenu obsolète) : même événement, mais **par le
  rattrapage seulement** (`gh-watch board --missed`, `/gh-watch:board-auto`), jamais
  cherché par `poll` ;
- **feedback_received** : review d'un autre que moi (robots compris) sur une de mes PR ouvertes,
  plus récente que la dernière traitée, classée par [`gh-watch board`](#gh-watch) (même
  calcul, `board.watched`). Elle lance `/review:feedback` si la PR a des retours à traiter
  arrivés depuis (changements demandés, fil non résolu dont le dernier message n'est pas de
  moi, message de review qui demande une réponse, même avec une approbation) ; sinon
  (approbation sans message ou « LGTM 👍 », approbation de plus sur des retours déjà vus),
  une simple notification. Elle n'est prise que 5 min après la dernière review reçue
  (`feedback_delay` en secondes dans la config), le temps que le relecteur finisse. Un
  brouillon attend d'être prêt.

**Modes**, par dépôt et par événement (clés `on_review_requested`, `on_feedback_received`) :
`auto` (session lancée), `notify` (notification, dont le clic lance la session) ou `off`
(rien ; aussi quand rien n'est réglé). Réglables aussi pour tous les dépôts d'un
propriétaire (`owner/*`, ex. `softwarevidal/*`) ou pour tous (`*`) ; le plus précis
l'emporte : dépôt, puis `owner/*`, puis `*`. Pour exclure un dépôt d'un `owner/*` ou `*` en
auto : `review-watch add <repo> --on-review-requested notify`.

- `/review:pr-auto [on|off [<cible>]|interval <min>]` règle `review_requested`, `/review:feedback-auto [on|off [<cible>]|interval <min>]` règle
  `feedback_received` (procédure commune : `auto.md`). Avec `on`/`off` : le dépôt courant, ou la
  cible donnée (`owner/repo`, `owner/*`, `*`) (`off` remet le niveau au-dessus, au bout
  `off`). Sans argument : choix parmi les dépôts connus, c'est-à-dire
  ceux de la config et les clones GitHub des espaces de travail de [`cl`](TOOLS.md#lanceur-cl).
  Si la surveillance est arrêtée, le skill propose `review-watch enable`.
- En terminal : `review-watch auto <owner/repo|owner/*|*|.> on|off [review_requested|feedback_received]`,
  `add <owner/repo|owner/*|*|.> [--on-review-requested M] [--on-feedback-received M]
  [--path <clone> | --path <dossier>/*]` (sans mode ni `--path` : auto pour les deux),
  `remove <cible>`, `repos`, `status` (`--json` : pour
  [`gh-watch`](#gh-watch), qui supervise tous les watchers : `gh-watch status`, `/gh-watch:auto-status`).
- `review-watch enable` : enregistre d'abord ce qui est déjà en attente, sans rien lancer
  (listé, avec la commande `launch` pour le faire), puis active le timer ; `disable`
  l'arrête. `poll --dry-run` montre ce qu'un passage ferait.
- `review-watch interval [<minutes>]` (ou `/review:pr-auto interval <minutes>`, idem avec
  `feedback-auto`) : fréquence du scan (5 par défaut, commune aux deux événements), gardée
  dans la config (`interval`, éditable à la main : `review-watch interval` sans argument
  l'affiche et l'applique) et appliquée au timer par un drop-in
  `~/.config/systemd/user/review-watch.timer.d/interval.conf` (retiré si on revient à 5 ;
  timer relancé s'il tourne).

**Lancement** (`review-watch launch <owner/repo#n | n> [review_requested|feedback_received] [--at <date>]
[--background]`, appelé aussi par le mode auto, par le clic d'une notification et par
[`gh-watch launch`](#gh-watch) ; `--background` : préparer sans question (`--prepare`),
dans herdr s'il tourne (la session y reste ouverte pour la validation), sinon en fond ;
`--at` : date de l'événement, retenue comme traitée ; `review-watch skip … --at` écarte un
événement). Clone du dépôt : `path` du dépôt (sans étoile : le clone), sinon celui déjà
trouvé, sinon cherché dans le dossier du `path` en `dossier/*` de l'entrée la plus précise
qui en a un (dépôt, `owner/*`, `*`), puis dans les espaces de travail de `cl`, et retenu ;
introuvable : notification « Clone introuvable ». `auto … off` qui retire l'entrée d'un
dépôt garde son clone en mémoire.

- **app Herdr ouverte** (`herdr-app status` répond), **sinon herdr tourne** (`herdr status
  server`) : worktree de la PR sous `~/.herdr/worktrees/<dépôt>/`. Pour une revue, branche
  `agent/review-<n>-<titre>` sur la tête de la PR (`pull/<n>/head`), ce qui permet à l'étape
  de ménage de `/review:pr` de la retrouver. Pour un feedback, la branche de la PR (son
  dossier si elle est déjà extraite quelque part, sinon un worktree qui suit `origin`).
  Ouvert sans changer ce qui est affiché, dans un nouvel espace de l'app (`herdr-app do
  space.new`, ou `tab.new` dans l'espace déjà sur ce dossier ; l'app lance `claude` par un shell
  interactif, qui reste après) ou un workspace herdr (ou un nouvel onglet de celui qui l'a
  déjà) ; il lance `claude '/review:pr <n>'` (ou `/review:feedback`) en interactif. La
  session est notée (`mode` `app` et `terminal`, ou `herdr` et `pane`). Une notification
  l'annonce (clic : `herdr-app do agent.focus` puis la fenêtre de l'app, ou `herdr agent
  focus`), puis le plugin [`notify`](#notify) signale la question de validation.
- **Sinon, analyse en fond** : `claude -p '/review:… <n> --prepare' --session-id <uuid>`,
  détaché. Une revue tourne dans le clone (`/review:pr` ne s'y place pas) ; un feedback
  tourne là où la branche est extraite, sinon dans un worktree sous
  `~/.cache/claude-tools/review-worktrees/`. Outils limités à la lecture (`--allowedTools` :
  `git`/`gh` en lecture, `gh api graphql` compris, Agent, Read/Grep/Glob, outils de lecture
  IntelliJ et JIRA). Une fois l'analyse finie, la notification « prête à valider » (critique)
  lance au clic `review-watch resume`, qui ouvre `gnome-terminal` (réglage `terminal`
  sinon) sur `claude --resume <uuid> "Reprends à la validation…"`. `review-watch resume`
  sans argument liste les sessions prêtes ; dans un terminal, il reprend sur place.
  Journal : `~/.local/state/claude-tools/review-watch/logs/`.
- `--prepare` (argument de `/review:pr` et `/review:feedback`, pour cette analyse en fond,
  ou dans herdr avec `launch --background`) :
  aucune question, rien de posté ni corrigé ; le tableau de validation est préparé et la
  session s'arrête sur « Prêt pour la validation ». À la reprise, elle continue à la
  validation (dans herdr : « Reprends à la validation » dans le pane).
- Une session herdr encore ouverte (Claude présent : `hc get` → `status.app = claude-code`
  dans l'app, `herdr agent get` en terminal) ou une analyse en cours pour la même PR n'est
  pas doublée. Une session herdr ouverte reçoit un message (`hc send` dans l'app, `herdr
  agent prompt` en terminal : « nouveaux retours sur la PR #n (HH:MM) », ou review
  redemandée), mis en file si Claude travaille. L'un et l'autre refusent si
  Claude attend une réponse (question, permission) : rien n'est alors tapé dans la question,
  et la notification « Nouvelle activité » le dit (critique). L'événement est marqué traité
  dans les deux cas : `/review:feedback` relit de toute façon les fils avant d'agir.
- `claude` (réglage `claude` de la config, ex. `"claude-profile switch reference"`) : le profil
  utilisé doit activer le plugin `review` (profil de référence ; pas `lean` ni `vidal`).

Config : section `watcher` de `~/.config/claude-tools/review.json` (un fichier par plugin ; le
reste est libre pour les skills) : `{"watcher": {"repos": {"*": {"on_review_requested": "off",
"path": "~/workspace/*"}, "owner/*": {…}, "owner/repo": {"on_review_requested": "auto",
"on_feedback_received": "notify", "path": "…"}}, "interval": 5, "feedback_delay": 300,
"claude": "claude", "terminal": null}}`. Les noms de dépôt ne tiennent pas compte de la
casse. Une ancienne config (`review-watch.json` : `review`, `feedback`, `default`) est
convertie au premier lancement (copie dans `review-watch.json.bak`), l'état aussi
(événements renommés).

Installation : `./install.sh plugin review` relie `review-watch` dans `~/.local/bin`
(chemin fixe pour systemd et les clics) et les unités dans `~/.config/systemd/user/`. Le
timer n'est activé que par `review-watch enable`. `--remove` l'arrête et retire le drop-in d'intervalle (`on_remove`), et
`status` signale une config présente avec un timer arrêté. Le service tourne avec
`KillMode=process`, pour que les analyses en fond et les notifications en attente de clic
lui survivent. Il lui faut l'environnement de la session graphique (D-Bus), que GNOME donne
au gestionnaire systemd utilisateur.

## Gabarit pour un nouveau plugin

```
### <plugin>
**Rôle** : …
**Fichiers** : plugins/<plugin>/ (dont setup.sh s'il pose ou vérifie quelque chose hors de lui) ;
  hors du plugin, ce que setup.sh y pose. **Activé dans** : <profils>
**Prérequis** : … Tests : claude plugin test plugins/<plugin>
#### Installation hors de ce dépôt   (si le plugin s'utilise seul ; ./install.sh plugin <plugin> depuis un clone)
Fonctionnement, commandes, touches, configuration spécifique
(#### par partie si la section est longue).
```

Nouveau skill (`home/.claude/skills/`) : un sous-titre dans [Skills](#skills), même gabarit
(déclencheur, ce qu'il fait, prérequis).
