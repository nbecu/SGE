# DEV_NOTES.md
# Suivi de d├®veloppement SGE

## Objectif
Ce fichier documente l'├®tat actuel du d├®veloppement SGE, les probl├¿mes en cours, les solutions trouv├®es et les prochaines ├®tapes. Il sert de journal de bord pour maintenir la continuit├® entre les sessions de travail et les diff├®rents ordinateurs.

---

## ├ëtat actuel du d├®veloppement

### Date de dernière mise à jour : 2026-06-30
### Dernier chat utilisé : Claude Haiku 4.5 (Claude Code VSCode)
### Ordinateur de travail : Windows 11 (nbecu)
### Branche actuelle : dev_june_2026
### Dernier chantier : Symbology Groups Example Refinement

---

## Travail en cours

### Juin 2026 - Symbology Groups Example Refinement (✅ COMPLETED)
- **Statut** : ✅ Terminé
- **Date** : 2026-06-30
- **Description** : Correction d'exStep2_2_3.py pour démontrer correctement l'utilisation des SGSymbologyGroups en combinant plusieurs symbologies indépendantes (landUse colors + protection level borders)
- **Fichiers modifiés** : 
  - `examples/A_to_Z_examples/exStep2_2_3.py` (ajout de symbology groups)
- **Changements clés** :
  - Création de 3 symbologies indépendantes : `LandUse` (couleurs de fond), `ProtectionLevel_Magenta` (bordures magenta), `ProtectionLevel_Red` (bordures rouges)
  - Création de 2 groupes : `LandUse_WithMagentaProtection`, `LandUse_WithRedProtection`
  - Chaque groupe combine une symbologie landUse avec un style de protection différent
  - Activation du groupe 1 par défaut avec `group1.activate(myModel)`
- **Concept clé** : Symbologies indépendantes + groupes manuels = composition flexible de perspectives visuelles multiples
- **Commit** : `3011c3f`

### Juin 2026 - Phase 3 Symbology Final Refinements (✅ READY TO MERGE)
- **Statut** : ✅ Terminé, testé et prêt à merger
- **Branche** : `dev_aspect_system`
- **Date** : 2026-06-28
- **Description** : Refinements finaux et bug fixes pour Phase 3 Symbology system (auto-display feature, menu icon fixes, label positioning)
- **11 Commits** :
  - Feature: Auto-display first symbology per attribute (`7706f9d`)
  - Fix: generateCellsForGrid() method call (`c63ef39`)
  - Clean: Remove unused newCell() wrapper (`c22e8ef`)
  - Fix: Label positioning in examples (`4fee2ac`)
  - Fix: Label border removal (`368d530`, `b1c3743`)
  - Fix: Menu bar height and icon preservation (`8fbd81b`, `dc8d780`, `602cc5d`, `2e32bad`, `91cbdfe`)
- **Problèmes résolus** :
  1. **Auto-display feature** — First symbology per attribute now auto-displays without explicit displaySymbology()
  2. **Method bug** — generateCellsForGrid() calling non-existent newCell(), fixed to newCellWithModelView()
  3. **Label styling** — Off-screen labels repositioned to top (y=20-40)
  4. **Label borders** — Solution: use `border: 0px solid transparent;`
  5. **Menu icons** — Fixed with stylesheet and space-only text to prevent text replacement
- **Tests** : 20/20 passing ✅
- **Examples** : All tested and working
- **Documentation** : 7 obsolete phase docs removed, 3 technical references retained
- **Result** : Phase 3 production-ready, all examples functional

### Juin 2026 - Background Image UI Features A+B - Finalization (✅ RELEASED)
- **Statut** : ✅ Terminé, validé et mergé sur main
- **Branche** : `dev_background_image_ui` (merged into main)
- **Description** : Items A (scaling modes stretch/cover/contain) et B (zoom integration) complètement implémentés. Refactorisation avec helper fonction pour éliminer la duplication de code.
- **Fichiers modifiés** :
  - `mainClasses/SGGameSpace.py` (nouveau helper `_calculateBackgroundImageViewport()`, fix cover mode offsets)
  - `mainClasses/SGGrid.py` (utilisation du helper, code simplifié)
  - `mainClasses/SGCellView.py` (utilisation du helper pour transparent cells)
  - `tests/test_background_images.py` (19 nouveaux tests)
  - `FUTURE_PLAN.md` et `DEV_NOTES.md` (documentation finalisée)
- **Problèmes résolus** :
  - **Transparent cells alignment** : Reproduire la logique SGGrid exactement pour assurer l'alignment parfait au zoom
  - **Cover mode shift** : Offsets peuvent être négatifs (ex: scaled_h < widget_h), corrigé avec max(0, offset)
  - **Code duplication** : Viewport calculation maintenant en un seul endroit (`_calculateBackgroundImageViewport()`)
- **Commits finaux** (6 commits) :
  - `f98a908` — Refactor: Rewrite _drawBackgroundImagePortion
  - `ea9c972` — Refactor: Extract viewport calculation helper
  - `e09d3fb` — Fix: Background image shift in cover mode
  - `52603ff` — Test: Add 19 comprehensive background image tests
  - `e2b234e` — Doc: Update FUTURE_PLAN and DEV_NOTES
  - `488eb03` — Fix: Cover mode offset issue
- **Validation** : 
  - ✅ `ex_transparent_cells.py` — transparent cells align parfaitement
  - ✅ `ex_background_image_modes.py` — tous les 3 modes (stretch/cover/contain) working
  - ✅ `exStep2_1_5.py` — background image displays correctement
  - ✅ 19/19 tests pass
- **Notes** : 
  - Sea_Zones: zoom behavior en magnifier mode avec zoom_enabled=False deferred (complexité dépassant scope initial)
  - Contain mode zoom a des artefacts mineurs (documenté comme known limitation)
- **Durée** : 3 sessions (Juin 2026)

### Mai 2026 - Refactoring graph + Features 1-4 (TERMINÉ)
- **Statut** : ✅ Terminé et validé (59 nouveaux tests passent)
- **Branche** : `dev_Graph_corrections` (basée sur `dev_simvar_cell_api`)
- **Description** : Refactoring complet du sous-système graph, implémentation de 4 features UX, réorganisation en sous-package `mainClasses/graph/`.
- **Fichiers principaux** :
  - `mainClasses/graph/` (nouveau sous-package — 7 fichiers actifs déplacés)
  - `mainClasses/graph/SGBaseGraphWindow.py` (fenêtre unifiée linear/hist/pie/stackplot)
  - `mainClasses/graph/SGGraphController.py` (toolbar matplotlib + logique de rendu)
  - `mainClasses/graph/SGGraphDataProvider.py` (chargement données, calcul axe X)
  - `mainClasses/graph/SGIndicatorSpec.py` (parsing clés indicateurs, labels, styles)
  - `mainClasses/graph/SGIndicatorSelectorPanel.py` (panneau sélection indicateurs)
  - `mainClasses/graph/SGMultiGraphWindow.py` (Feature 4 — fenêtre multi-panels)
  - `mainClasses/SGModel.py` (addGraphPreset, hideDefaultGraphMenuItems, newMultiGraphWindow)
  - `examples/syntax_examples/syntax_graphPreset.py` (nouvel exemple)
  - `examples/syntax_examples/syntax_multiGraphWindow.py` (nouvel exemple)
  - `tests/test_graph_data.py` (38 tests unitaires purs Python)
  - `tests/test_graph_api.py` (21 tests avec Qt)
- **Nouvelles fonctionnalités modeler** :
  1. `myModel.addGraphPreset(graph_type, name, indicators, x_axis, x_axis_phase)` — preset nommé dans le menu Graphs, avec titre matplotlib automatique
  2. `myModel.hideDefaultGraphMenuItems(*graph_types)` — masquer les entrées par défaut du menu
  3. `myModel.newMultiGraphWindow(title)` + `.addPanel(graph_type, indicators, x_axis)` — fenêtre multi-panels auto-rafraîchie
- **Améliorations UX graph** :
  - Combobox groupes dynamique (Cells/Agents/Tiles séparément selon données présentes)
  - `single_select` pour pie, stackplot, hist
  - Bouton "Hide flat indicators" corrigé (ne plante plus sur pie/stackplot)
  - Histogramme : source de données corrigée (quantiAttributes, pas qualiAttributes)
  - Stackplot : plus d'erreur à l'ouverture
  - Axe X : combobox "Rounds / Rounds & Phases / Specified phase"
- **Refactoring** : 7 fichiers legacy supprimés (SGGraphLinear, SGGraphHistogram, SGGraphCircular, SGGraphStackPlot, SGMultiGraph, SGMultiGraphMixte, SGMultiGraphMultiWindow)
- **Durée** : 3 sessions (Mai 2026)

### Mai 2026 - API SimVar et SGCell (TERMINÉ)
- **Statut** : ✅ Terminé et validé (10 nouveaux tests passent)
- **Branche** : `dev_simvar_cell_api` (basée sur `dev_claude_archi_improves`)
- **Description** : Ajout de deux méthodes utilitaires directes pour les modelers.
- **Fichiers modifiés** :
  - `mainClasses/SGEndGameCondition.py` (nouveau calcType `onSimVar` dans `byCalcType()`)
  - `mainClasses/SGEndGameRule.py` (nouvelle méthode `addEndGameCondition_onSimVar()`)
  - `mainClasses/SGCell.py` (attribut `lastArrivedAgent`, mise à jour de `updateIncomingAgent()`, nouvelle méthode `getLastArrivedAgent()`)
  - `tests/test_simvar_and_cell_api.py` (10 tests TDD)
- **Nouvelles fonctionnalités** :
  1. `end_rule.addEndGameCondition_onSimVar(simVar, "greater", 10)` — condition de fin de jeu directement sur une SimVar, sans passer par un Indicator. Supporte tous les opérateurs logiques existants ("equal", "greater", "less", "greater or equal", "less or equal"), ainsi que `delay_rounds` et `final_phase`.
  2. `cell.getLastArrivedAgent()` — retourne le dernier agent arrivé sur la cellule (None si aucun). Mis à jour à chaque `moveTo()` ou création d'agent.
- **Durée** : 1 session (Mai 2026)

### Mai 2026 - Suite des améliorations architecturales + tests (TERMINÉ)
- **Statut** : ✅ Terminé et validé (94/94 tests passent)
- **Branche** : `dev_claude_archi_improves`
- **Description** : Continuation du chantier architectural — nettoyage structure SGModel, remplacement de l'anti-pattern hasattr, et expansion majeure de la suite de tests (simulation, tiles, SimVariable, player, game actions).
- **Fichiers modifiés** :
  - `mainClasses/SGModel.py` (chantier B : 19 sections normalisées, méthodes passives ajoutées, sections SETTINGS MENU et THEME AND SYMBOLOGY créées)
  - `mainClasses/SGEntity.py` (ajout `isEntity=True`, `isEntityType=False`)
  - `mainClasses/SGEntityType.py` (ajout `isEntity=False`, `isEntityType=True`)
  - `mainClasses/SGAgent.py` (suppression `isEntity=True` redondant, maintenant hérité)
  - `mainClasses/SGCell.py` (idem)
  - `mainClasses/SGTile.py` (idem)
  - `mainClasses/AttributeAndValueFunctionalities.py` (remplacement `hasattr(self, 'type')` par `if self.isEntity`)
  - `tests/conftest.py` (ajout `collect_ignore_glob = ["manual/*"]`)
  - `tests/test_simulation_cycle.py` (nouveau — 28 tests simulation avec Qt event loop, marqueur `@pytest.mark.simulation`)
  - `tests/test_player_and_actions.py` (nouveau — 12 tests Player, GameAction, BotPlayer)
  - `tests/test_polymorphism.py` (nouveau — 12 tests isEntity/isEntityType)
  - `pytest.ini` (marqueur `simulation` enregistré, `norecursedirs = manual`)
  - `.vscode/settings.json` (local, gitignore — exclut tests simulation du test explorer par défaut)
  - `notes for FUTURE_PLAN/ARCHITECTURE_DIAGNOSTIC_2026.md` (supprimé — tous les problèmes clos)
  - `notes for FUTURE_PLAN/ARCHITECTURE_DIAGNOSTIC.md` (supprimé — tous les problèmes clos)
- **Problèmes rencontrés et solutions** :
  1. `hasattr(self, 'type')` anti-pattern dans `setValue()` — remplacé par le flag `isEntity` (même convention que `isAgentType`, `isCellType`, etc.)
  2. `entDefAttributesAndValues` dans `newTileType()` ne se propage pas aux instances — utiliser `setDefaultValues()` après création du type (même pattern que les agents)
  3. `uses_per_round` non contrôlé quand `numberOfPhases()==0` — nécessite une `SGPlayPhase` avec le joueur en `activePlayers` pour que le compteur soit actif
  4. `conditions` dans `newActivateAction()` doit être une liste (`[lambda e: ...]`), pas une lambda seule — `copy.deepcopy` d'une fonction ne retourne pas une liste
  5. Tests simulation exclus du test explorer VS Code par `python.testing.pytestArgs` dans `.vscode/settings.json` (local)
- **Leçon clé — indexation des grilles** : `getCell(x, y)` est indexé à partir de 1, pas 0. `getCell(0, 0)` retourne `None`.
- **Durée** : 2 sessions (Mai 2026)

### Mai 2026 - Améliorations architecturales (TERMINÉ)
- **Statut** : ✅ Terminé et validé (54/54 tests passent)
- **Branche** : `dev_claude_archi_improves` (basée sur main)
- **Description** : Corrections de 8 problèmes sur 10 identifiés dans le diagnostic architectural Mai 2026, et mise en place d'une suite de tests pytest complète.
- **Fichiers modifiés** :
  - `mainClasses/SGModel.py` (30 star imports → explicites, imports morts supprimés, getAllGameSpaces() ajouté, positionAllAgents() délègue à repositionView(), commentaires orphelins nettoyés)
  - `mainClasses/SGAgent.py` (repositionView() ajouté, ValueError clarifiée)
  - `mainClasses/SGTimeManager.py` (nextPhase() décomposée en 3 méthodes privées)
  - `mainClasses/SGExtensions.py` (classe SGColors créée, monkey-patching simplifié en boucle)
  - `mainClasses/AttributeAndValueFunctionalities.py` (clearHistory() ajouté)
  - `mainClasses/SGSGE.py` (SGColors ajouté à __all__)
  - `tests/conftest.py` (nouveau — QApplication session-scoped)
  - `tests/test_model_setup.py` (nouveau — 23 tests de régression)
  - `tests/test_neighborhood.py` (réécrit avec vrais assert)
  - `tests/manual/README.md` (nouveau — instructions scripts manuels)
  - `README_modeler.md` (SGColors, clearHistory() documentés)
  - `CONTEXT_SGE_FOR_CHATBOT.md` (SGColors, getAllGameSpaces(), clearHistory(), règle imports explicites)
- **Problèmes résolus** :
  1. P1 — 30 star imports remplacés par imports explicites dans SGModel.py
  2. P2 — `getAllGameSpaces()` créé pour unifier `gameSpaces` et `TextBoxes`
  3. P4 — `nextPhase()` décomposée : `_advanceCounters()`, `_updateCurrentPlayer()`, `_executeAndRefresh()`
  4. P5 — 4 imports morts supprimés dans SGModel.py
  5. P6 — `SGAgent.repositionView()` : SGModel ne touche plus les views directement
  6. P7 — `SGColors` créé comme source unique de vérité pour ~80 couleurs nommées
  7. P8 — `clearHistory(before_round=None)` ajouté sur AttributeAndValueFunctionalities
  8. P9 — Commentaires orphelins supprimés, ValueError clarifiée dans SGAgent
- **Problèmes non traités** :
  - P3 — Mixin couplé à `model.timeManager` : effort élevé, reporté
  - P10 — SGGameSpaceSizeManager : état per-instance justifié (setters utilisés), pas de correction nécessaire
- **Tests** : Suite pytest installée et organisée (54 tests, 3 fichiers, conftest.py, @pytest.mark.parametrize). Note : access violation à l'exit PyQt5 est un artefact cosmétique connu, tous les tests passent.
- **Durée** : 3 sessions (Mai 2026)

### Janvier 2025 - Corrections menu Settings et synchronisation Cursor Position (TERMINÉ)
- **Statut** : ✅ Terminé
- **Description** : Corrections de l'ordre des items du menu Settings, correction de la duplication de "Entity Tooltips", et correction de la synchronisation de l'état de "Cursor Position" en mode distribué
- **Fichiers modifiés** :
  - `mainClasses/SGModel.py`
- **Problèmes résolus** :
  1. Ordre des items du menu Settings non optimal
  2. "Entity Tooltips" apparaissait trois fois (duplication)
  3. En mode distribué, "Cursor Position" n'était pas coché mais l'affichage était actif (incohérence)
- **Solutions implémentées** :
  1. Réorganisation de l'ordre des items du menu Settings dans `createMenu()` :
     - "Entity Tooltips" (en premier)
     - "Enhanced Grid Layout"
     - "Themes"
     - "Export GameAction Logs"
     - "Cursor Position" (en dernier)
  2. Correction de la duplication de "Entity Tooltips" : ajout d'une vérification dans `createTooltipMenu()` pour ne créer le menu que s'il n'existe pas déjà
  3. Synchronisation de l'état de "Cursor Position" :
     - Stockage de la référence à l'action dans `self.cursorPositionAction`
     - Initialisation explicite de l'action à `False`
     - Synchronisation de l'état de l'action avec `isLabelVisible` dans `showCursorCoords()`
     - Vérification et synchronisation dans `initUI()` et `initBeforeShowing()` pour garantir la cohérence en mode distribué
- **Notes techniques** :
  - L'action `cursorPositionAction` est maintenant stockée comme attribut d'instance pour permettre la mise à jour de son état
  - La synchronisation est effectuée à plusieurs points clés (initialisation, changement d'état, avant affichage) pour garantir la cohérence

### Janvier 2025 - Améliorations de l'affichage de fin de partie (EN PLANIFICATION)
- **Statut** : 📋 Planification complète - Prêt pour implémentation
- **Description** : Amélioration de l'UX pour la fin de partie avec système flexible de bannière/highlight/animation, affichage automatique du widget endGameRule, coche dès détection de condition, et compteur dynamique de rounds/phases restants
- **Documentation détaillée** : Voir `docs/guides/END_GAME_DISPLAY_IMPROVEMENTS_PLAN.md` pour le plan complet
- **Fichiers concernés** (prévus) :
  - `mainClasses/SGEndGameRule.py` (API modeler, bannière, highlight, animation, renommage méthode)
  - `mainClasses/SGEndGameCondition.py` (coche dès détection, compteur dynamique)
  - `mainClasses/SGTimeManager.py` (activation bannière/highlight)
  - `mainClasses/SGModel.py` (widget bannière, paramètres newEndGameRule)
  - Documentation (README_modeler.md, README_developer.md, CONTEXT_SGE_FOR_CHATBOT.md)
- **Problèmes identifiés** :
  - Fenêtre vide bizarre quand `showEndGameConditions()` non appelé
  - Coche ✓ apparaît trop tard (après delay_rounds)
  - Utilisateur non informé du temps restant (rounds/phases)
  - Fin de partie pas assez visible (seulement coche ✓)
- **Solutions prévues** :
  - Affichage automatique du widget quand condition détectée
  - Coche ✓ dès détection + compteur dynamique de temps restant
  - Système flexible bannière + highlight + animation (configurable par modeler)
  - Renommage `showEndGameConditions()` → `displayEndGameConditions()`
  - API modeler complète avec méthodes SET/GET et `setEndGameDisplay()`
- **Phases d'implémentation** :
  1. ✅ Corrections de base (widget invisible par défaut, affichage automatique)
  2. ⏳ Affichage coche et compteur (dès détection, texte dynamique)
  3. ⏳ Système bannière + highlight (widget bannière, styles dynamiques, animation)
  4. ⏳ API modeler complète (paramètres, méthodes SET/GET, renommage)
  5. ⏳ Documentation et tests (docstrings, README, exemples)
- **Valeurs par défaut** :
  - `endGameDisplayMode='highlight'` (discret par défaut)
  - `endGameAnimationEnabled=False` (désactivé par défaut)
  - `endGameBannerText='Game over'`
  - `endGameBannerColor=Qt.red`
- **Compatibilité** : Tous les exemples existants fonctionnent (renommage méthode avec alias pour compatibilité)
- **Durée estimée** : Session complète de développement

### Décembre 2024 - Documentation SGTile dans README et CONTEXT (TERMINÉ)
- **Statut** : ✅ Terminé et validé
- **Description** : Ajout de la documentation de SGTile dans README_developer.md, README_modeler.md et CONTEXT_SGE_FOR_CHATBOT.md pour compléter la documentation des entités principales SGE
- **Fichiers concernés** : 
  - `README_developer.md` (ajout SGTile/SGTileView dans section Model-View Architecture, isTileType dans Type Identification Attributes)
  - `README_modeler.md` (ajout section "Tile Movement and Management")
  - `CONTEXT_SGE_FOR_CHATBOT.md` (ajout SGTile/SGTileView dans architecture Model-View, isTileType, méthodes factory, newFlipAction, section tiles movement)
- **Problèmes rencontrés** : 
  - SGTile non documenté au même niveau que SGAgent et SGCell
  - Manque d'informations sur les tiles dans la documentation pour développeurs et modelers
- **Solutions appliquées** : 
  - Ajout concis de SGTile et SGTileView dans la section Model-View Architecture de README_developer.md
  - Ajout de isTileType dans la section Type Identification Attributes
  - Ajout d'une section concise "Tile Movement and Management" dans README_modeler.md
  - Ajout des méthodes factory pour tiles (newTileType, newTileOnCell) dans CONTEXT_SGE_FOR_CHATBOT.md
  - Ajout de newFlipAction dans les gameActions
  - Ajout d'une sous-section sur le mouvement des tiles dans les méthodes de déplacement
  - Documentation économe et efficace pour ne pas alourdir les fichiers
- **Résultat** : SGTile maintenant documenté au même niveau que SGAgent et SGCell dans toute la documentation SGE, informations essentielles disponibles pour développeurs et modelers
- **Durée** : Session de documentation (Décembre 2024)

### Début Novembre  2025 - GS_Aspect System Development (TERMINÉ)
- **Statut** : ✅ Terminé et validé
- **Description** : Implémentation complète du système `gs_aspect` pour uniformiser la gestion des styles dans tous les GameSpaces de SGE, avec système de thèmes prédéfinis et personnalisés, persistance des thèmes custom, et refactorisation de `onTextAspectsChanged()` pour réduire la duplication de code
- **Fichiers concernés** : 
  - `mainClasses/SGAspect.py` (classe centrale avec thèmes prédéfinis, méthodes `applyToQFont()`, `getStyleSheetForColorAndDecoration()`, `applyToQLabel()`)
  - `mainClasses/SGGameSpace.py` (méthodes modeler communes, helper `_applyAspectToLabel()`, découverte dynamique des thèmes, support background_image)
  - `mainClasses/SGExtensions.py` (méthode utilitaire `mapAlignmentStringToQtFlags()`)
  - `mainClasses/SGModel.py` (factory methods avec paramètres de style passant par setters, méthodes `applyThemeConfig()` et `applyLayoutConfig()`, menu "Change window background color")
  - `mainClasses/SGTextBox.py` (refactorisation `onTextAspectsChanged()` avec helpers)
  - `mainClasses/SGDashBoard.py` (refactorisation `onTextAspectsChanged()`)
  - `mainClasses/SGProgressGauge.py` (refactorisation `onTextAspectsChanged()`)
  - `mainClasses/SGEndGameRule.py` (refactorisation `onTextAspectsChanged()`)
  - `mainClasses/SGUserSelector.py` (refactorisation `onTextAspectsChanged()`)
  - `mainClasses/SGLabel.py` (refactorisation `onTextAspectsChanged()`)
  - `mainClasses/SGButton.py` (refactorisation `onTextAspectsChanged()`)
  - `mainClasses/SGTimeLabel.py` (refactorisation `onTextAspectsChanged()`)
  - `mainClasses/theme/SGThemeConfigManager.py` (persistance thèmes custom, chargement au démarrage)
  - `mainClasses/theme/SGThemeCustomEditorDialog.py` (création/édition thèmes custom, persistance)
  - `mainClasses/theme/SGThemeEditTableDialog.py` (assignment de thèmes, découverte dynamique, "Apply to All...")
  - `mainClasses/theme/SGThemeCodeGeneratorDialog.py` (génération code Python pour promouvoir thèmes custom)
  - `mainClasses/theme/SGThemeConfigManagerDialog.py` (interface améliorée)
  - `examples/syntax_examples/ex_game_space_style_various_syntax.py` (exemple des différentes syntaxes)
  - `README_modeler.md` (section "Styling GameSpaces")
  - `README_developer.md` (section "GS_Aspect System Architecture")
  - `CONTEXT_SGE_FOR_CHATBOT.md` (section 23 "GS_Aspect System Architecture")
- **Problèmes rencontrés** : 
  - Duplication massive de code dans `onTextAspectsChanged()` entre GameSpaces
  - Contournement du système `gs_aspect` par paramètres de style dans constructeurs
  - Découverte dynamique des thèmes prédéfinis complexe (inspect module)
  - Persistance des thèmes custom non implémentée
  - Problèmes de hauteur/word-wrap dans SGTextBox
- **Solutions appliquées** : 
  - Refactorisation complète de `onTextAspectsChanged()` avec helpers centralisés (`_applyAspectToLabel()`, `mapAlignmentStringToQtFlags()`, `applyToQFont()`, `applyToQLabel()`)
  - Réduction de duplication : ~60-70% de code en moins
  - Factory methods modifiées pour utiliser setters (tous les styles passent par `gs_aspect`)
  - Découverte dynamique simplifiée des thèmes prédéfinis (appel direct + filtrage)
  - Persistance des thèmes custom dans `theme_config.json` avec chargement au démarrage
  - Remplacement SGTextBox par SGTextBoxLargeShrinkable (nouvelle implémentation robuste)
  - Support background_image pour tous les GameSpaces
  - Système de thèmes avec `text_aspects` différenciés pour title1/title2/text1/etc.
  - Méthodes modeler `applyThemeConfig()` et `applyLayoutConfig()` avec comportement retardé
  - Menu "Change window background color" pour personnaliser la fenêtre principale
  - Refactoring positionnement des dialogs avec fonction utilitaire `position_dialog_to_right()`
  - Documentation complète dans README et CONTEXT
- **Résultat** : Système `gs_aspect` complet et uniformisé pour tous les GameSpaces, réduction massive de duplication de code, système de thèmes fonctionnel avec persistance, documentation à jour pour intégration de nouveaux GameSpaces
- **Durée** : Session complète de développement (Janvier 2025)
- **Commits** : Multiple commits sur branche `dev_generaliazing_gs_aspects`

### D├®cembre 2024 - Refactoring SGModel + Extraction MQTT (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Refactoring complet de SGModel.py pour suivre les conventions SGE d'organisation des m├®thodes, extraction de la fonctionnalit├® MQTT dans une classe d├®di├®e SGMQTTManager, et organisation des m├®thodes developer en sous-sections par responsabilit├®
- **Fichiers concern├®s** : 
  - `mainClasses/SGModel.py` (refactoring complet organisation m├®thodes)
  - `mainClasses/SGMQTTManager.py` (nouveau - classe d├®di├®e MQTT)
  - `mainClasses/gameAction/SGAbstractAction.py` (mise ├á jour r├®f├®rence MQTT)
  - `examples/games/MQTT_GameExample_Player1.py` (test validation)
  - `FUTURE_PLAN.md` (mise ├á jour chantiers termin├®s)
  - `CONTEXT_SGE_FOR_CHATBOT.md` (mise ├á jour organisation m├®thodes)
- **Probl├¿mes rencontr├®s** : 
  - Organisation des m├®thodes developer non structur├®e
  - Logique MQTT m├®lang├®e avec logique principale SGModel
  - Conflit API paho-mqtt (CallbackAPIVersion.VERSION1 requis)
  - R├®f├®rences obsol├¿tes apr├¿s extraction MQTT
- **Solutions appliqu├®es** : 
  - Organisation des m├®thodes MODELER selon conventions SGE (NEW/ADD/SET, DELETE, GET/NB, IS/HAS, DO/DISPLAY)
  - D├®placement m├®thodes developer vers section DEVELOPER METHODS
  - Organisation m├®thodes developer en sous-sections par responsabilit├® (INITIALIZATION, UI MANAGEMENT, ENTITY MANAGEMENT, LAYOUT MANAGEMENT, GAME FLOW MANAGEMENT, UTILITY)
  - Extraction compl├¿te logique MQTT dans SGMQTTManager avec s├®paration configuration/lancement
  - Ajout param├¿tre optionnel broker_host pour modelers (localhost par d├®faut, online possible)
  - Correction API paho-mqtt avec CallbackAPIVersion.VERSION1
  - Mise ├á jour toutes r├®f├®rences MQTT vers SGMQTTManager
  - Ajout m├®thodes placeholder pour visibilit├® IDE outline
  - Documentation mise ├á jour (FUTURE_PLAN.md, CONTEXT_SGE_FOR_CHATBOT.md)
- **R├®sultat** : SGModel.py parfaitement organis├® selon conventions SGE, fonctionnalit├® MQTT s├®par├®e et flexible, code plus maintenable et lisible, API modeler am├®lior├®e

### D├®cembre 2024 - Renommage SGEntityDef ÔåÆ SGEntityType (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Renommage complet des classes et attributs pour am├®liorer la lisibilit├® et l'intuitivit├® du code SGE
- **Fichiers concern├®s** : 
  - `mainClasses/SGEntityType.py` (classes renomm├®es : SGEntityType, SGCellType, SGAgentType)
  - `mainClasses/SGEntity.py` (attribut classDef ÔåÆ type)
  - `mainClasses/SGCell.py` (attribut classDef ÔåÆ type)
  - `mainClasses/SGAgent.py` (attribut classDef ÔåÆ type)
  - `mainClasses/AttributeAndValueFunctionalities.py` (classDef ÔåÆ type)
  - `mainClasses/SGLegendItem.py` (classDef ÔåÆ typeDef, entityType() ÔåÆ category())
  - `mainClasses/SGFormatDataHistory.py` (classDef.entityName ÔåÆ type.name)
  - `mainClasses/SGPlayer.py` (targetEntDef ÔåÆ targetType)
  - `mainClasses/SGControlPanel.py` (targetEntDef ÔåÆ targetType)
  - `tests/` (tous les fichiers de test mis ├á jour)
  - `examples/A_to_Z_examples/exStep3_2.py` (newAgentSpecies ÔåÆ newAgentType)
- **Probl├¿mes rencontr├®s** : 
  - Cha├«ne de cr├®ation des LegendItems dans ControlPanels cass├®e
  - R├®f├®rences incoh├®rentes entre classes d'actions et ControlPanels
- **Solutions appliqu├®es** : 
  - Renommage syst├®matique de tous les attributs et m├®thodes
  - Correction des r├®f├®rences dans SGPlayer.getAllGameActionsOn() et SGControlPanel.initUI_withGameActions()
  - Mise ├á jour de tous les imports et r├®f├®rences dans le codebase
  - Tests complets avec exemples fonctionnels
- **R├®sultat** : Code plus lisible et intuitif, toutes les fonctionnalit├®s pr├®serv├®es, LegendItems des ControlPanels fonctionnels

### Septembre 2025 - Syst├¿me de sauvegarde/chargement des configurations Enhanced Grid Layout (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Impl├®mentation compl├¿te d'un syst├¿me de persistance des configurations Enhanced Grid Layout permettant aux modelers de sauvegarder et recharger leurs layouts entre sessions
- **Fichiers concern├®s** : 
  - `mainClasses/layout/SGLayoutConfigManager.py` (nouveau - gestionnaire centralis├® des configurations)
  - `mainClasses/layout/SGLayoutConfigSaveDialog.py` (nouveau - dialogue de sauvegarde)
  - `mainClasses/layout/SGLayoutConfigManagerDialog.py` (nouveau - dialogue de gestion)
  - `mainClasses/layout/SGLayoutOrderTableDialog.py` (extension - gestion des types de position)
  - `mainClasses/layout/SGEnhancedGridLayout.py` (m├®thodes exportConfiguration/importConfiguration)
  - `mainClasses/SGGameSpace.py` (attribut _positionType, m├®thodes de gestion d'├®tat)
  - `mainClasses/SGModel.py` (API modeler, int├®gration UI, menu Settings)
  - `README_modeler.md` (section Enhanced Grid Layout Configuration)
  - `CONTEXT_SGE_FOR_CHATBOT.md` (section 14.8 Enhanced Grid Layout)
- **Probl├¿mes rencontr├®s** : Gestion des types de position (absolute/mixed/layoutOrder), persistance des ├®tats, optimisation des performances, interface utilisateur complexe
- **Solutions appliqu├®es** : 
  - Introduction de l'attribut `_positionType` explicite dans SGGameSpace
  - M├®thodes `setToAbsolute()`, `setToLayoutOrder()`, `setToMixed()` pour gestion d'├®tat
  - Syst├¿me de cache `gameSpaces_cache` pour optimisations O(1) dans SGLayoutOrderTableDialog
  - Renommage `absolute_position` ÔåÆ `manual_position` dans JSON pour coh├®rence s├®mantique
  - Filtrage des configurations par `model_name` pour isolation entre mod├¿les
  - Gestion automatique du passage "layoutOrder" ÔåÆ "mixed" lors du drag manuel
  - Restauration intelligente des `layoutOrder` originaux pour les gameSpaces "mixed"
  - Nettoyage complet des prints debug et m├®thodes obsol├¿tes
  - Documentation minimale et cibl├®e
- **R├®sultat** : Syst├¿me complet de persistance des configurations Enhanced Grid Layout avec API modeler intuitive, interface utilisateur robuste, et optimisations de performance

### Septembre 2025 - Int├®gration Enhanced Grid Layout pour les gameSpaces (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Int├®gration compl├¿te du syst├¿me Enhanced Grid Layout (EGL) dans SGE pour organisation flexible des gameSpaces avec colonnes d├®cal├®es, syst├¿me layoutOrder, et interface utilisateur de gestion
- **Fichiers concern├®s** : 
  - `mainClasses/layout/SGEnhancedGridLayout.py` (nouveau - classe principale EGL)
  - `mainClasses/layout/SGLayoutOrderTableDialog.py` (nouveau - interface gestion layoutOrder)
  - `mainClasses/layout/SGAbstractLayout.py` (m├®thode applyLayout abstraite)
  - `mainClasses/layout/SGVerticalLayout.py` (impl├®mentation applyLayout)
  - `mainClasses/layout/SGHorizontalLayout.py` (impl├®mentation applyLayout)
  - `mainClasses/layout/SGGridLayout.py` (impl├®mentation applyLayout)
  - `mainClasses/SGGameSpace.py` (syst├¿me layoutOrder, tooltips, positionnement manuel)
  - `mainClasses/SGModel.py` (int├®gration EGL, menu Enhanced Grid Layout, polymorphisme)
  - `examples/syntax_examples/ex_enhanced_grid_layout_1.py` (exemple test EGL)
  - `README_developer.md` (section Layout Management)
  - `README_modeler.md` (section Layout Options)
  - `FUTURE_PLAN.md` (chantier termin├®)
  - `CONTEXT_SGE_FOR_CHATBOT.md` (section 14.8 Enhanced Grid Layout)
- **Probl├¿mes rencontr├®s** : Architecture non polymorphique, conflits layoutOrder, interface utilisateur complexe, terminologie confuse (pID vs layoutOrder, EGL vs Enhanced Grid Layout)
- **Solutions appliqu├®es** : 
  - Refactoring polymorphique avec m├®thode applyLayout() dans SGAbstractLayout
  - Syst├¿me layoutOrder avec validation globale et r├®organisation s├®quentielle
  - Interface utilisateur simplifi├®e avec tableau ├®ditable et menu coh├®rent
  - Renommage syst├®matique pID ÔåÆ layoutOrder, EGL ÔåÆ Enhanced Grid Layout
  - Support positionnement manuel avec layoutOrder="manual_position"
  - Tooltips intelligents avec priorit├® SGEntity
  - Nettoyage complet des m├®thodes inutilis├®es et prints debug
  - Documentation mise ├á jour avec approche minimale
- **R├®sultat** : Syst├¿me Enhanced Grid Layout complet et int├®gr├®, architecture polymorphique am├®lior├®e, interface utilisateur intuitive, documentation ├á jour

### Septembre 2025 - Fonctionnalit├® de zoom pour les grilles (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Impl├®mentation compl├¿te de la fonctionnalit├® de zoom avec molette de souris pour les grilles SGE, support des grilles carr├®es et hexagonales avec agents
- **Fichiers concern├®s** : 
  - `mainClasses/SGGrid.py` (zoomIn/zoomOut, wheelEvent, updateGridSize, gestion zoom ind├®pendant)
  - `mainClasses/SGCellView.py` (calculatePosition, correction calcul hexagonal, gestion taille dynamique)
  - `mainClasses/SGAgentView.py` (getPositionInEntity, recr├®ation des vues, positionnement pr├®cis)
  - `mainClasses/SGAgent.py` (updateZoom, gestion taille agents)
  - `examples/syntax_examples/ex_zoom_1.py` (grille carr├®e simple avec agents)
  - `examples/syntax_examples/ex_zoom_2.py` (multi-grilles carr├®e + hexagonale)
  - `examples/syntax_examples/ex_zoom_3.py` (agents avec toutes positions possibles)
  - `FUTURE_PLAN.md` (ajout chantier termin├®)
  - `README_developer.md` (section zoom functionality)
  - `CONTEXT_SGE_FOR_CHATBOT.md` (section 14.7 zoom functionality)
- **Probl├¿mes rencontr├®s** : Positionnement incorrect des agents lors du zoom, calculs hexagonaux erron├®s, timing des mises ├á jour Qt
- **Solutions appliqu├®es** : 
  - Strat├®gie de recr├®ation des AgentView pour maintenir les positions
  - Correction calcul positionnement hexagonal (facteur 0.75 avec gap)
  - Gestion explicite du timing Qt avec move() forc├® des cellules
  - Zoom ind├®pendant par grille avec gestion des niveaux
  - Nettoyage complet des prints de debug
  - Exemples organis├®s par complexit├® (ex_zoom_1 ├á ex_zoom_3)
- **R├®sultat** : Fonctionnalit├® de zoom compl├¿te et robuste pour tous types de grilles avec agents, documentation mise ├á jour

### 26/12/2024 - Syst├¿me de tooltips avanc├® (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Impl├®mentation d'un syst├¿me de tooltips complet avec menu dynamique, tooltips personnalis├®s et m├®thode setTooltip() pour les modelers
- **Fichiers concern├®s** : 
  - `mainClasses/SGModel.py` (menu dynamique des tooltips, initBeforeShowing())
  - `mainClasses/SGEntityDef.py` (m├®thode setTooltip(), displayTooltip() am├®lior├®e)
  - `mainClasses/AttributeAndValueFunctionalities.py` (m├®thode hasAttribute())
  - `examples/syntax_examples/ex_tooltip_2.py` (exemple mis ├á jour)
  - `examples/syntax_examples/ex_tooltip_3.py` (nouveau exemple)
  - `FUTURE_PLAN.md` (mise ├á jour chantier termin├®)
- **Probl├¿mes rencontr├®s** : Menu incoh├®rent avec doublons, tooltips statiques affichant None, timing d'initialisation
- **Solutions appliqu├®es** : 
  - Refactoring menu dynamique avec sous-menus individuels par EntityDef
  - M├®thode setTooltip() pour tooltips personnalis├®s (attributs, texte statique, lambdas)
  - M├®thode hasAttribute() pour v├®rification robuste d'existence d'attributs
  - Initialisation dans initBeforeShowing() pour timing correct
  - Suppression option "Custom" obsol├¿te
  - Correction affichage tooltips statiques
- **R├®sultat** : Syst├¿me de tooltips complet et flexible pour les modelers, menu dynamique coh├®rent, exemples complets

### 26/12/2024 - Refactoring drag & drop des gameSpaces + corrections SGControlPanel + SGGrid (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Refactoring complet du syst├¿me de drag & drop des gameSpaces, passage de QDrag ├á mouvement direct de la souris, corrections SGControlPanel et SGGrid pour compatibilit├®
- **Fichiers concern├®s** : 
  - `mainClasses/SGGameSpace.py` (refactoring drag & drop, passage QDrag ÔåÆ mouvement direct)
  - `mainClasses/SGControlPanel.py` (refactoring constructeur __init__, corrections mousePressEvent)
  - `mainClasses/SGPlayer.py` (mise ├á jour utilisation SGControlPanel)
  - `mainClasses/SGGrid.py` (corrections mouseMoveEvent pour compatibilit├® drag & drop)
  - `mainClasses/SGUserSelector.py` (ajout orientation verticale/horizontale)
  - `mainClasses/SGModel.py` (ajout param├¿tre orientation dans newUserSelector)
  - `examples/syntax_examples/ex_userSelector_orientation.py` (nouveau - exemple orientation)
  - `FUTURE_PLAN.md` (mise ├á jour chantier drag & drop termin├®)
- **Probl├¿mes rencontr├®s** : Drag & drop non intuitif avec QDrag, SGControlPanel non draggable, SGGrid incompatible avec nouveau syst├¿me, hauteur excessive SGUserSelector
- **Solutions appliqu├®es** : 
  - Abandon complet du syst├¿me QDrag au profit d'un mouvement direct bas├® sur global mouse position
  - Impl├®mentation du comportement hotspot intuitif (point cliqu├® reste sous curseur)
  - Refactoring SGControlPanel pour utiliser constructeur __init__ standard
  - Correction SGControlPanel.mousePressEvent pour appeler super().mousePressEvent()
  - Mise ├á jour SGPlayer pour utiliser nouveau constructeur SGControlPanel
  - Correction SGGrid.mouseMoveEvent pour d├®l├®guer ├á super() quand isDraggable
  - Ajout orientation verticale/horizontale dans SGUserSelector
  - R├®duction hauteur SGUserSelector (padding r├®duit, min_height 25px)
  - Cr├®ation exemple syntax_examples pour d├®monstration orientation
- **R├®sultat** : Syst├¿me de drag & drop fluide et intuitif pour tous les gameSpaces, comportement hotspot coh├®rent, SGControlPanel et SGGrid compatibles

### 26/12/2024 - Gestion de taille des gameSpaces + SGGameSpaceSizeManager (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Impl├®mentation d'un syst├¿me de gestion de taille adaptative pour les gameSpaces, cr├®ation de SGGameSpaceSizeManager, et corrections des probl├¿mes de sizing dans SGTextBox, SGEndGameRule, SGEndGameCondition, et SGUserSelector
- **Fichiers concern├®s** : 
  - `mainClasses/SGGameSpaceSizeManager.py` (nouveau - classe utilitaire pour gestion de taille)
  - `mainClasses/SGGameSpace.py` (int├®gration SGGameSpaceSizeManager, m├®thodes utilitaires)
  - `mainClasses/SGTextBox.py` (sizing dynamique, correction d├®bordement widgets internes)
  - `mainClasses/SGEndGameRule.py` (sizing dynamique bas├® sur layout)
  - `mainClasses/SGEndGameCondition.py` (remplacement QTextEdit par QLabel, sizing adaptatif)
  - `mainClasses/SGUserSelector.py` (sizing dynamique, r├®duction hauteur excessive)
  - `mainClasses/SGModel.py` (am├®lioration factory method newTextBox)
  - `FUTURE_PLAN.md` (mise ├á jour chantiers termin├®s)
- **Probl├¿mes rencontr├®s** : Hauteur excessive SGUserSelector, d├®bordement widgets internes SGTextBox, taille disproportionn├®e SGEndGameCondition, sizing fixe non adaptatif
- **Solutions appliqu├®es** : 
  - Cr├®ation de SGGameSpaceSizeManager pour centraliser la logique de sizing
  - Int├®gration dans SGGameSpace avec m├®thodes utilitaires (adjustSizeToContent, calculateContentWidth/Height)
  - Refactoring SGTextBox pour sizing dynamique bas├® sur layout.sizeHint()
  - Refactoring SGEndGameRule pour sizing adaptatif des conditions
  - Remplacement QTextEdit par QLabel dans SGEndGameCondition avec word wrapping dynamique
  - R├®duction hauteur SGUserSelector (50px ÔåÆ 25px + padding r├®duit)
  - Am├®lioration factory method newTextBox avec param├¿tres complets
  - Respect des tailles manuelles (sizeX/sizeY) avec priorit├® sur sizing automatique
- **R├®sultat** : Syst├¿me de sizing adaptatif et coh├®rent pour tous les gameSpaces, ├®limination des tailles disproportionn├®es et d├®bordements

### 26/12/2024 - Refactoring Model-View + corrections finales + documentation (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Refactoring complet de l'architecture Model-View, corrections des m├®thodes dans SGEntityDef, r├®solution des bugs UI, et mise ├á jour de la documentation
- **Fichiers concern├®s** : 
  - `mainClasses/SGEntity.py` (renomm├® de SGEntityModel.py, classe de base)
  - `mainClasses/SGAgent.py` (h├®rite de SGEntity, d├®l├¿gue UI ├á SGAgentView)
  - `mainClasses/SGCell.py` (renomm├® de SGCellModel.py, h├®rite de SGEntity)
  - `mainClasses/SGAgentView.py` (gestion UI et interactions agents)
  - `mainClasses/SGCellView.py` (rendu et ├®v├®nements cellules)
  - `mainClasses/SGEntityView.py` (classe de base pour les vues)
  - `mainClasses/SGEntityFactory.py` (renomm├® de SGEntityDefFactory.py, factory Model-View)
  - `mainClasses/SGEntityDef.py` (corrections m├®thodes newAgentAtCoords, newCell, deleteEntity)
  - `mainClasses/SGModel.py` (imports mis ├á jour, gestion phases)
  - `mainClasses/SGTimeManager.py` (gestion control panels)
  - `mainClasses/SGControlPanel.py` (activation visuelle avec update())
  - `mainClasses/SGGameSpace.py` (drag & drop robuste)
  - `mainClasses/gameAction/SGCreate.py` (cr├®ation avec Model-View)
  - `mainClasses/SGModelAction.py` (nettoyage debug prints)
  - `examples/A_to_Z_examples/exStep3_1_1.py` (correction assignation agent)
  - `examples/A_to_Z_examples/exStep8.py` (correction assignation agent)
  - `examples/syntax_examples/ex_move.py` (correction assignation agent)
  - `examples/games/CarbonPolis.py` (test validation final)
  - `README_developer.md` (section architecture Model-View compl├¿te)
  - `DEV_NOTES.md` (mise ├á jour ├®tat actuel)
  - `CONTEXT_SGE_FOR_CHATBOT.md` (r├¿gles critiques Model-View)
  - `tests/test_model_view_architecture.py` (imports mis ├á jour)
  - `tests/test_model_view_separation.py` (imports mis ├á jour)
  - `tests/test_entity_factory.py` (renomm├® de test_entity_def_factory.py)
  - `tests/test_sgagent_model_view_adaptation.py` (imports mis ├á jour)
- **Probl├¿mes rencontr├®s** : Agents dupliqu├®s, tooltips cass├®s, control panels invisibles, imports circulaires, m├®thodes retournant tuples au lieu de mod├¿les, RuntimeError lors de suppression vues
- **Solutions appliqu├®es** : 
  - S├®paration claire Model/View avec d├®l├®gation UI
  - Gestion robuste du cycle de vie des vues (show, update, repaint)
  - Factory pattern pour cr├®ation coh├®rente des paires Model-View
  - Nomenclature unifi├®e (SGCell au lieu de SGCellModel, SGEntity au lieu de SGEntityModel)
  - Renommage SGEntityDefFactory ÔåÆ SGEntityFactory pour clart├®
  - Correction m├®thodes SGEntityDef pour retourner seulement les mod├¿les
  - Suppression m├®thodes dupliqu├®es et obsol├¿tes
  - Protection RuntimeError avec try-except dans deleteEntity()
  - Correction drag & drop avec v├®rifications robustes
  - Activation visuelle control panels avec update()

### 25/08/2025 - Refactoring Admin-to-super-player (TERMIN├ë)
- **Statut** : Ô£à Termin├® et merg├® sur main_candidate_release_august_2025
- **Description** : Transformation de l'Admin en "super player" utilisant le syst├¿me gameAction standard, s├®paration compl├¿te de SGLegend et SGControlPanel
- **Fichiers concern├®s** : 
  - `mainClasses/SGModel.py` (ajout SGAdminPlayer, API ergonomique)
  - `mainClasses/SGAdminPlayer.py` (nouveau - super player)
  - `mainClasses/SGLegend.py` (refactoring - pure l├®gende)
  - `mainClasses/SGControlPanel.py` (refactoring - interface contr├┤le)
  - `mainClasses/SGLegendItem.py` (adaptation comportement)
  - `mainClasses/gameAction/SGModify.py` (SGModifyActionWithDialog)
  - `mainClasses/SGEntityDef.py` (d├®couverte attributs)
  - `mainClasses/SGPlayer.py` (adaptation)
  - `mainClasses/SGTimeManager.py` (gestion Admin player)
  - `README_developer.md` (documentation conventions)
- **Probl├¿mes rencontr├®s** : Imports circulaires, conflits git, bugs d'initialisation
- **Solutions appliqu├®es** : Refactoring architecture, gestion des imports, cherry-pick git

### 25/08/2025 - Am├®lioration API d├®l├®gation et tests (TERMIN├ë)
- **Statut** : Ô£à Termin├®
- **Description** : Am├®lioration des m├®thodes de d├®l├®gation dans SGModel et ajout de tests pytest pour la conversion automatique des noms de joueurs
- **Fichiers concern├®s** : 
  - `mainClasses/SGModel.py` (m├®thodes de d├®l├®gation compl├®t├®es)
  - `mainClasses/SGTimeManager.py` (conversion automatique nomsÔåÆinstances)
  - `tests/test_player_names_in_phases.py` (nouveau - tests pytest)
  - `pytest.ini` (nouveau - configuration pytest)
- **Am├®liorations** : 
  - Tous les param├¿tres des m├®thodes principales sont maintenant disponibles dans les d├®l├®gations
  - Conversion automatique des noms de joueurs en instances (comme pour 'Admin')
  - Tests complets avec pytest pour valider la fonctionnalit├®
- **Probl├¿mes rencontr├®s** : Configuration Cursor pour d├®tecter les tests pytest
- **Solutions appliqu├®es** : Cr├®ation de pytest.ini, format pytest standard

### 26/12/2024 - Renommage SGEntityModel ÔåÆ SGEntity (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Renommage de SGEntityModel en SGEntity pour harmoniser la nomenclature
- **Contexte** : Apr├¿s suppression de l'ancienne classe SGEntity, renommage de SGEntityModel pour avoir une nomenclature coh├®rente
- **Fichiers concern├®s** :
  - `mainClasses/SGEntityModel.py` ÔåÆ `mainClasses/SGEntity.py` (renomm├®)
  - `mainClasses/SGAgent.py` (h├®ritage mis ├á jour)
  - `mainClasses/SGCell.py` (h├®ritage mis ├á jour)
  - `mainClasses/SGEntityFactory.py` (imports mis ├á jour)
  - `mainClasses/SGDashBoard.py` (r├®f├®rences de type mises ├á jour)
  - `mainClasses/SGDataRecorder.py` (imports mis ├á jour)
  - `mainClasses/SGTestGetData.py` (imports mis ├á jour)
  - `mainClasses/SGModel.py` (imports mis ├á jour)
  - `mainClasses/SGCellView.py` (imports mis ├á jour)
  - `mainClasses/SGFormatDataHistory.py` (imports mis ├á jour)
  - `tests/test_sgagent_model_view_adaptation.py` (imports mis ├á jour)
  - Documentation mise ├á jour (README_developer.md, DEV_NOTES.md, CONTEXT_SGE_FOR_CHATBOT.md)
- **R├®sultat** : Architecture parfaitement coh├®rente avec SGEntity comme classe de base pour SGAgent et SGCell

### 26/12/2024 - Syst├¿me de g├®n├®ration de catalogue de m├®thodes (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Impl├®mentation compl├¿te d'un syst├¿me de g├®n├®ration automatique de catalogue de m├®thodes SGE avec extraction, cat├®gorisation, et g├®n├®ration de documentation
- **Fichiers concern├®s** : 
  - `mainClasses/SGMethodsCatalog.py` (nouveau - g├®n├®rateur de catalogue complet)
  - `sge_methods_catalog.json` (g├®n├®r├® - catalogue JSON complet)
  - `sge_methods_catalog.html` (g├®n├®r├® - documentation interactive HTML)
  - `sge_methods_snippets.json` (g├®n├®r├® - snippets VS Code/Cursor)
  - `mainClasses/AttributeAndValueFunctionalities.py` (tags @CATEGORY ajout├®s)
  - `mainClasses/SGEntityType.py` (am├®lioration docstrings et m├®thodes)
  - `mainClasses/SGAgent.py` (tags @CATEGORY pour m├®thodes move)
  - `mainClasses/SGCell.py` (type hints et imports TYPE_CHECKING)
  - `mainClasses/SGEntityView.py` (correction getColor)
  - `mainClasses/SGExtensions.py` (extension palette couleurs Qt)
  - `examples/syntax_examples/ex_colors.py` (d├®monstration couleurs ├®tendues)
  - `README_developer.md` (section Method Catalog Generation)
  - `README_modeler.md` (section Method Catalog)
  - `CONTEXT_SGE_FOR_CHATBOT.md` (section 20 Method Catalog Generation)
- **Probl├¿mes rencontr├®s** : 
  - M├®thodes h├®rit├®es non d├®tect├®es (AttributeAndValueFunctionalities)
  - Duplication de m├®thodes dans le catalogue JSON
  - Cat├®gorisation incorrecte de m├®thodes ambigu├½s
  - Gestion de l'h├®ritage r├®cursif incompl├¿te
  - Extraction incompl├¿te des param├¿tres et retours depuis docstrings
  - Probl├¿mes de couleurs Qt personnalis├®es
  - Snippets VS Code avec propri├®t├® scope invalide
- **Solutions appliqu├®es** : 
  - Modification `_extract_class_name` pour inclure AttributeAndValueFunctionalities.py
  - Impl├®mentation logique d'h├®ritage r├®cursif dans `_get_inherited_methods`
  - Syst├¿me de d├®duplication dans `_generate_catalog_structure`
  - Syst├¿me de tags `@CATEGORY:` pour cat├®gorisation explicite
  - M├®thodes `identify_and_tag_ambiguous_methods` et `add_category_tags_to_methods`
  - Am├®lioration extraction param├¿tres avec `_parse_docstring_parameters`
  - Am├®lioration extraction retours avec `_extract_returns`
  - Extension palette couleurs Qt dans `SGExtensions.py`
  - Correction `getColor()` pour retourner QColor directement
  - Suppression propri├®t├® `scope` des snippets VS Code
  - Documentation compl├¿te avec exemples d'utilisation
- **R├®sultat** : Syst├¿me complet de g├®n├®ration de catalogue de m├®thodes avec extraction automatique, cat├®gorisation intelligente, gestion de l'h├®ritage, et g├®n├®ration de documentation JSON/HTML/snippets

### 26/12/2024 - Syst├¿me d'export d'ex├®cutables SGE (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Cr├®ation d'un syst├¿me complet pour exporter des mod├¿les SGE en ex├®cutables Windows autonomes avec PyInstaller
- **Fichiers concern├®s** : 
  - `guide-export-exe.md` (nouveau - guide complet d'export)
  - `mainClasses/SGExeBuilder.py` (nouveau - classe pour cr├®ation d'ex├®cutables)
  - `examples/games/morpion_game.py` (test de validation)
  - `morpion_game.spec` (g├®n├®r├® - fichier de configuration PyInstaller)
  - `dist/MorpionGame.exe` (g├®n├®r├® - ex├®cutable final 143.7 MB)
- **Probl├¿mes rencontr├®s** : 
  - Modules manquants dans PyInstaller (logging.config, PyQt5.QtSvg, screeninfo, matplotlib.backends, pandas)
  - D├®pendances SGE non incluses automatiquement
  - Configuration PyInstaller complexe
- **Solutions appliqu├®es** : 
  - Cr├®ation de la classe `SGExeBuilder` avec 65 d├®pendances SGE incluses
  - G├®n├®ration automatique du fichier .spec avec template
  - Inclusion de toutes les ressources SGE (mainClasses, icon, images)
  - Guide complet avec exemples d'utilisation et d├®pannage
  - Support des options personnalis├®es (nom, ic├┤ne, ressources)
- **R├®sultat** : Syst├¿me complet d'export d'ex├®cutables avec classe SGE d├®di├®e, guide d├®taill├®, et ex├®cutable fonctionnel

### 26/12/2024 - Am├®lioration interface HTML du catalogue de m├®thodes (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Am├®lioration compl├¿te de l'interface HTML interactive du catalogue de m├®thodes avec filtrage hi├®rarchique, cartes d├®pliables, et boutons de copie
- **Fichiers concern├®s** : 
  - `mainClasses/SGMethodsCatalog.py` (am├®liorations interface HTML)
  - `sge_methods_catalog.html` (r├®g├®n├®r├® avec nouvelles fonctionnalit├®s)
  - `FUTURE_PLAN.md` (mise ├á jour statut t├óche)
  - `CONTEXT_SGE_FOR_CHATBOT.md` (ajout section interface HTML)
  - `README_modeler.md` (mise ├á jour section Method Catalog)
  - `README_developer.md` (mention interface interactive)
- **Fonctionnalit├®s ajout├®es** : 
  - **Filtrage hi├®rarchique** : boutons bleus pour classes (premier niveau) + filtres dropdown
  - **Tri alphab├®tique** des m├®thodes dans chaque cat├®gorie
  - **Cartes de m├®thodes d├®pliables** avec indicateurs +/- 
  - **Compteurs dynamiques** bas├®s sur les m├®thodes visibles
  - **Ordre logique SGE** des cat├®gories (NEW, ADD, SET, DELETE, GET, NB, IS, HAS, DO, DISPLAY, OTHER)
  - **Bouton "Expand All Methods"** dans le header
  - **Affichage d'h├®ritage unifi├®** pour classes et m├®thodes
  - **Scroll optimis├®** : seul le contenu d├®file, header et sidebar fixes
  - **Boutons de copie de syntaxe** pour les m├®thodes (­ƒôï sans param├¿tres, ­ƒôØ avec param├¿tres)
  - **Case ├á cocher** pour inclure/exclure le nom d'objet dans la syntaxe copi├®e
- **Probl├¿mes r├®solus** : 
  - Header qui cachait le contenu (ajustement margin-top: 200px)
  - Boutons bleus agissant comme navigation au lieu de filtres
  - Filtre cat├®gorie ne s'appliquant pas correctement
  - Scrollbar sur toute la fen├¬tre au lieu du contenu uniquement
  - H├®ritage affich├® dans le header au lieu d'une ligne s├®par├®e
  - Compteur de m├®thodes mal styl├®
  - M├®thodes commen├ºant par __ incluses (exclues maintenant)
  - Retours ├á la ligne dans descriptions de param├¿tres non pr├®serv├®s
- **R├®sultat** : Interface HTML compl├¿te et intuitive avec filtrage avanc├®, navigation facilit├®e, et copie de syntaxe pour les modelers

### 26/12/2024 - Architecture Model-View (TERMIN├ë)
- **Statut** : Ô£à Termin├® et valid├®
- **Description** : Impl├®mentation compl├¿te de l'architecture Model-View pour SGAgent, SGCell, SGEntity avec s├®paration claire entre logique (Model) et UI (View)
- **Branche** : refactor/model-view-separation
- **Contexte** : Refactoring majeur pour permettre d├®placement fluide des agents sans perte d'├®tat
- **Fichiers concern├®s** : 
  - `mainClasses/SGAgent.py` (h├®rite de SGEntity, d├®l├¿gue UI)
  - `mainClasses/SGCell.py` (renomm├® de SGCellModel.py, h├®rite de SGEntity)
  - `mainClasses/SGAgentView.py` (gestion UI et interactions)
  - `mainClasses/SGCellView.py` (rendu et ├®v├®nements cellules)
  - `mainClasses/SGEntityFactory.py` (factory pour paires Model-View)
  - `mainClasses/SGModel.py` (positioning et gestion phases)
  - `mainClasses/SGEntityDef.py` (m├®thodes standard sans suffixe WithModelView)
  - `mainClasses/SGTimeManager.py` (gestion control panels)
  - `mainClasses/SGControlPanel.py` (activation visuelle)
  - `mainClasses/SGGameSpace.py` (drag & drop robuste)
  - `mainClasses/gameAction/SGCreate.py` (cr├®ation avec Model-View)
  - `mainClasses/SGModelAction.py` (nettoyage debug prints)
  - `README_developer.md` (documentation architecture Model-View)
- **Probl├¿mes rencontr├®s** : Agents dupliqu├®s, tooltips cass├®s, control panels invisibles, imports circulaires
- **Solutions appliqu├®es** : 
  - S├®paration claire Model/View avec d├®l├®gation UI
  - Gestion robuste du cycle de vie des vues
  - M├®thodes `show()`, `update()`, `repaint()` optimis├®es
  - Factory pattern pour cr├®ation coh├®rente
  - Nomenclature unifi├®e (SGCell au lieu de SGCellModel)

---

## Prochaines ├®tapes

### Fonctionnalit├® de zoom - TERMIN├ë Ô£à
La fonctionnalit├® de zoom est **compl├¿tement termin├®e** et valid├®e :
- [x] Impl├®mentation zoom avec molette de souris sur SGGrid
- [x] Support grilles carr├®es et hexagonales
- [x] Zoom ind├®pendant par grille
- [x] Positionnement correct des agents pendant le zoom
- [x] Strat├®gie de recr├®ation des AgentView pour maintenir les positions
- [x] Correction calculs positionnement hexagonal
- [x] Gestion timing Qt avec move() forc├® des cellules
- [x] Nettoyage complet des prints de debug
- [x] Exemples organis├®s par complexit├® (ex_zoom_1.py ├á ex_zoom_3.py)
- [x] Documentation mise ├á jour (FUTURE_PLAN.md, README_developer.md, CONTEXT_SGE_FOR_CHATBOT.md)
- [x] Tests valid├®s avec tous types de grilles et agents

### Gestion de taille des gameSpaces - TERMIN├ë Ô£à
Le syst├¿me de gestion de taille adaptative est **compl├¿tement termin├®** et valid├® :
- [x] Cr├®ation de SGGameSpaceSizeManager pour centraliser la logique de sizing
- [x] Int├®gration dans SGGameSpace avec m├®thodes utilitaires
- [x] Refactoring SGTextBox pour sizing dynamique bas├® sur layout.sizeHint()
- [x] Refactoring SGEndGameRule pour sizing adaptatif des conditions
- [x] Remplacement QTextEdit par QLabel dans SGEndGameCondition avec word wrapping dynamique
- [x] R├®duction hauteur SGUserSelector (50px ÔåÆ 25px + padding r├®duit)
- [x] Am├®lioration factory method newTextBox avec param├¿tres complets
- [x] Respect des tailles manuelles (sizeX/sizeY) avec priorit├® sur sizing automatique
- [x] Correction d├®bordement widgets internes dans SGTextBox
- [x] ├ëlimination des tailles disproportionn├®es dans SGEndGameCondition
- [x] Tests avec exStep8.py, aGameExample.py, Delmoges_v3.py valid├®s
- [x] Mise ├á jour FUTURE_PLAN.md avec les avanc├®es

### Architecture Model-View - TERMIN├ë Ô£à
L'architecture Model-View est **compl├¿tement termin├®e** et valid├®e :
- [x] Architecture Model-View impl├®ment├®e et test├®e
- [x] Renommage SGCellModel ÔåÆ SGCell pour coh├®rence
- [x] Suppression SGEntity et renommage SGEntityModel ÔåÆ SGEntity
- [x] Renommage SGEntityDefFactory ÔåÆ SGEntityFactory
- [x] Documentation README_developer.md mise ├á jour
- [x] Tests avec exStep3_1_1.py, exStep8.py, CarbonPolis.py valid├®s
- [x] Correction bugs UI (control panels, tooltips, drag & drop)
- [x] Protection RuntimeError dans deleteEntity()
- [x] API transparente pour modelers (pas de changement n├®cessaire)
- [x] Nettoyage m├®thodes dupliqu├®es et obsol├¿tes
- [x] Documentation CONTEXT_SGE_FOR_CHATBOT.md mise ├á jour

### Refactoring drag & drop des gameSpaces - TERMIN├ë Ô£à
Le syst├¿me de drag & drop des gameSpaces est **compl├¿tement termin├®** et valid├® :
- [x] Refactoring complet du syst├¿me QDrag vers mouvement direct de la souris
- [x] Impl├®mentation du comportement hotspot intuitif (point cliqu├® reste sous curseur)
- [x] Correction SGControlPanel pour utiliser constructeur __init__ standard
- [x] Correction SGControlPanel.mousePressEvent pour compatibilit├® drag & drop
- [x] Mise ├á jour SGPlayer pour utiliser nouveau constructeur SGControlPanel
- [x] Correction SGGrid.mouseMoveEvent pour d├®l├®guer ├á super() quand isDraggable
- [x] Ajout orientation verticale/horizontale dans SGUserSelector
- [x] R├®duction hauteur SGUserSelector (padding r├®duit, min_height 25px)
- [x] Cr├®ation exemple syntax_examples pour d├®monstration orientation
- [x] Tests avec exStep8.py et ex_userSelector_orientation.py valid├®s
- [x] Mise ├á jour FUTURE_PLAN.md avec le chantier termin├®

### Enhanced Grid Layout - TERMIN├ë Ô£à
Le syst├¿me Enhanced Grid Layout est **compl├¿tement termin├®** et valid├® :
- [x] Int├®gration compl├¿te du syst├¿me Enhanced Grid Layout dans SGE
- [x] Cr├®ation de SGEnhancedGridLayout h├®ritant de SGAbstractLayout
- [x] Ajout de "enhanced_grid" comme option typeOfLayout dans SGModel
- [x] Syst├¿me layoutOrder pour contr├┤le utilisateur de l'ordre des gameSpaces
- [x] Interface utilisateur compl├¿te avec tableau ├®ditable et menu Settings
- [x] Support du positionnement manuel avec moveToCoords() override
- [x] Tooltips intelligents avec priorit├® SGEntity
- [x] Refactoring polymorphique avec m├®thode applyLayout() dans tous les layouts
- [x] Renommage syst├®matique pID ÔåÆ layoutOrder, EGL ÔåÆ Enhanced Grid Layout
- [x] Nettoyage complet des m├®thodes inutilis├®es et prints debug
- [x] Documentation mise ├á jour (README_developer.md, README_modeler.md, FUTURE_PLAN.md, CONTEXT_SGE_FOR_CHATBOT.md)
- [x] Tests valid├®s avec ex_enhanced_grid_layout_1.py

### Syst├¿me de sauvegarde/chargement des configurations Enhanced Grid Layout - TERMIN├ë Ô£à
Le syst├¿me de persistance des configurations Enhanced Grid Layout est **compl├¿tement termin├®** et valid├® :
- [x] Cr├®ation de SGLayoutConfigManager pour gestion centralis├®e des configurations JSON
- [x] Impl├®mentation des dialogues SGLayoutConfigSaveDialog et SGLayoutConfigManagerDialog
- [x] Extension de SGLayoutOrderTableDialog pour gestion des types de position
- [x] M├®thodes exportConfiguration/importConfiguration dans SGEnhancedGridLayout
- [x] Introduction de l'attribut _positionType explicite dans SGGameSpace
- [x] API modeler compl├¿te (saveLayoutConfig, loadLayoutConfig, getAvailableLayoutConfigs)
- [x] Gestion automatique des transitions entre types de position (layoutOrder ÔåÆ mixed ÔåÆ absolute)
- [x] Optimisations de performance avec cache gameSpaces_cache pour lookups O(1)
- [x] Filtrage des configurations par model_name pour isolation entre mod├¿les
- [x] Renommage absolute_position ÔåÆ manual_position pour coh├®rence s├®mantique
- [x] Nettoyage complet des prints debug et m├®thodes obsol├¿tes
- [x] Documentation mise ├á jour (README_modeler.md, CONTEXT_SGE_FOR_CHATBOT.md)
- [x] Tests valid├®s avec exemples multiples et mod├¿les complexes (CarbonPolis.py)

### Refactoring SGModel + Extraction MQTT - TERMIN├ë Ô£à
Le refactoring de SGModel.py et l'extraction MQTT sont **compl├¿tement termin├®s** et valid├®s :
- [x] Organisation des m├®thodes MODELER selon conventions SGE (NEW/ADD/SET, DELETE, GET/NB, IS/HAS, DO/DISPLAY)
- [x] D├®placement m├®thodes developer vers section DEVELOPER METHODS
- [x] Organisation m├®thodes developer en sous-sections par responsabilit├® (INITIALIZATION, UI MANAGEMENT, ENTITY MANAGEMENT, LAYOUT MANAGEMENT, GAME FLOW MANAGEMENT, UTILITY)
- [x] Extraction compl├¿te logique MQTT dans SGMQTTManager avec s├®paration configuration/lancement
- [x] Ajout param├¿tre optionnel broker_host pour modelers (localhost par d├®faut, online possible)
- [x] Correction API paho-mqtt avec CallbackAPIVersion.VERSION1
- [x] Mise ├á jour toutes r├®f├®rences MQTT vers SGMQTTManager
- [x] Ajout m├®thodes placeholder pour visibilit├® IDE outline
- [x] Documentation mise ├á jour (FUTURE_PLAN.md, CONTEXT_SGE_FOR_CHATBOT.md)
- [x] Tests valid├®s avec MQTT_GameExample_Player1.py
- [x] Code parfaitement organis├® selon conventions SGE

### Syst├¿me de g├®n├®ration de catalogue de m├®thodes - TERMIN├ë Ô£à
Le syst├¿me de g├®n├®ration automatique de catalogue de m├®thodes est **compl├¿tement termin├®** et valid├® :
- [x] Cr├®ation de SGMethodsCatalog.py avec extraction automatique des m├®thodes
- [x] Gestion de l'h├®ritage r├®cursif (SGCell ÔåÆ SGEntity ÔåÆ AttributeAndValueFunctionalities)
- [x] Syst├¿me de cat├®gorisation avec tags @CATEGORY: explicites
- [x] G├®n├®ration de documentation JSON, HTML et snippets VS Code
- [x] M├®thodes d'identification et de tagage automatique des m├®thodes ambigu├½s
- [x] Am├®lioration extraction des param├¿tres et retours depuis docstrings
- [x] Extension palette couleurs Qt dans SGExtensions.py
- [x] Correction probl├¿mes de couleurs et snippets VS Code
- [x] Documentation compl├¿te avec exemples d'utilisation
- [x] Tests valid├®s avec g├®n├®ration de catalogues complets
- [x] Syst├¿me pr├¬t pour utilisation par les d├®veloppeurs et modelers

### Syst├¿me d'export d'ex├®cutables SGE - TERMIN├ë Ô£à
Le syst├¿me d'export d'ex├®cutables SGE est **compl├¿tement termin├®** et valid├® :
- [x] Cr├®ation de la classe SGExeBuilder.py avec 65 d├®pendances SGE incluses
- [x] G├®n├®ration automatique du fichier .spec avec template PyInstaller
- [x] Inclusion de toutes les ressources SGE (mainClasses, icon, images)
- [x] Guide complet guide-export-exe.md avec exemples et d├®pannage
- [x] Support des options personnalis├®es (nom, ic├┤ne, ressources)
- [x] R├®solution des modules manquants (logging.config, PyQt5.QtSvg, screeninfo, matplotlib.backends, pandas)
- [x] Test valid├® avec morpion_game.py ÔåÆ MorpionGame.exe (143.7 MB)
- [x] Ex├®cutable fonctionnel et autonome sur Windows
- [x] Syst├¿me pr├¬t pour export de tous les mod├¿les SGE

### Prochaines ├®tapes g├®n├®rales
- [ ] Nouvelles fonctionnalit├®s SGE (selon besoins futurs)
- [ ] Optimisations performance (si n├®cessaire)
- [ ] Am├®liorations UI/UX (selon retours utilisateurs)
- [ ] Documentation modeler (si nouveaux besoins)
- [ ] Extension SGGameSpaceSizeManager ├á d'autres types de widgets
- [ ] Optimisation performance du sizing adaptatif

---

## Probl├¿mes r├®solus

### D├®cembre 2024 - Refactoring SGModel + Extraction MQTT (MAJOR)
- **Description** : Refactoring complet de SGModel.py pour suivre les conventions SGE d'organisation des m├®thodes et extraction de la fonctionnalit├® MQTT dans une classe d├®di├®e
- **Solution** : 
  1. Organisation des m├®thodes MODELER selon conventions SGE (NEW/ADD/SET, DELETE, GET/NB, IS/HAS, DO/DISPLAY)
  2. D├®placement m├®thodes developer vers section DEVELOPER METHODS
  3. Organisation m├®thodes developer en sous-sections par responsabilit├® (INITIALIZATION, UI MANAGEMENT, ENTITY MANAGEMENT, LAYOUT MANAGEMENT, GAME FLOW MANAGEMENT, UTILITY)
  4. Extraction compl├¿te logique MQTT dans SGMQTTManager avec s├®paration configuration/lancement
  5. Ajout param├¿tre optionnel broker_host pour modelers (localhost par d├®faut, online possible)
  6. Correction API paho-mqtt avec CallbackAPIVersion.VERSION1
  7. Mise ├á jour toutes r├®f├®rences MQTT vers SGMQTTManager
  8. Ajout m├®thodes placeholder pour visibilit├® IDE outline
  9. Documentation mise ├á jour (FUTURE_PLAN.md, CONTEXT_SGE_FOR_CHATBOT.md)
  10. Tests valid├®s avec MQTT_GameExample_Player1.py
- **Fichiers modifi├®s** : `SGModel.py`, `SGMQTTManager.py` (nouveau), `SGAbstractAction.py`, `MQTT_GameExample_Player1.py`, `FUTURE_PLAN.md`, `CONTEXT_SGE_FOR_CHATBOT.md`
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : SGModel.py parfaitement organis├® selon conventions SGE, fonctionnalit├® MQTT s├®par├®e et flexible, code plus maintenable et lisible, API modeler am├®lior├®e

### Septembre 2025 - Syst├¿me de sauvegarde/chargement des configurations Enhanced Grid Layout (MAJOR)
- **Description** : Impl├®mentation compl├¿te d'un syst├¿me de persistance des configurations Enhanced Grid Layout avec gestion des types de position, optimisations de performance, et interface utilisateur robuste
- **Solution** : 
  1. Cr├®ation de SGLayoutConfigManager pour gestion centralis├®e des configurations JSON
  2. Impl├®mentation des dialogues SGLayoutConfigSaveDialog et SGLayoutConfigManagerDialog
  3. Extension de SGLayoutOrderTableDialog pour gestion des types de position (absolute/mixed/layoutOrder)
  4. Introduction de l'attribut _positionType explicite dans SGGameSpace avec m├®thodes de gestion d'├®tat
  5. M├®thodes exportConfiguration/importConfiguration dans SGEnhancedGridLayout
  6. API modeler compl├¿te (saveLayoutConfig, loadLayoutConfig, getAvailableLayoutConfigs)
  7. Gestion automatique des transitions entre types de position (layoutOrder ÔåÆ mixed lors du drag)
  8. Optimisations de performance avec cache gameSpaces_cache pour lookups O(1)
  9. Filtrage des configurations par model_name pour isolation entre mod├¿les
  10. Renommage absolute_position ÔåÆ manual_position pour coh├®rence s├®mantique
  11. Nettoyage complet des prints debug et m├®thodes obsol├¿tes
  12. Documentation mise ├á jour avec approche minimale (README_modeler.md, CONTEXT_SGE_FOR_CHATBOT.md)
- **Fichiers modifi├®s** : `SGLayoutConfigManager.py` (nouveau), `SGLayoutConfigSaveDialog.py` (nouveau), `SGLayoutConfigManagerDialog.py` (nouveau), `SGLayoutOrderTableDialog.py`, `SGEnhancedGridLayout.py`, `SGGameSpace.py`, `SGModel.py`, `README_modeler.md`, `CONTEXT_SGE_FOR_CHATBOT.md`
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : Syst├¿me complet de persistance des configurations Enhanced Grid Layout avec API modeler intuitive, interface utilisateur robuste, et optimisations de performance

### Septembre 2025 - Int├®gration Enhanced Grid Layout pour les gameSpaces (MAJOR)
- **Description** : Int├®gration compl├¿te du syst├¿me Enhanced Grid Layout dans SGE avec architecture polymorphique, syst├¿me layoutOrder, et interface utilisateur
- **Solution** : 
  1. Cr├®ation de SGEnhancedGridLayout h├®ritant de SGAbstractLayout
  2. Ajout de "enhanced_grid" comme option typeOfLayout dans SGModel
  3. Impl├®mentation du syst├¿me layoutOrder avec validation globale et r├®organisation s├®quentielle
  4. Cr├®ation de SGLayoutOrderTableDialog pour interface utilisateur de gestion
  5. Refactoring polymorphique avec m├®thode applyLayout() dans tous les layouts
  6. Support du positionnement manuel avec layoutOrder="manual_position"
  7. Tooltips intelligents avec priorit├® SGEntity et affichage layoutOrder
  8. Renommage syst├®matique pID ÔåÆ layoutOrder, EGL ÔåÆ Enhanced Grid Layout
  9. Nettoyage complet des m├®thodes inutilis├®es et prints debug
  10. Documentation mise ├á jour avec approche minimale (README_developer.md, README_modeler.md, FUTURE_PLAN.md, CONTEXT_SGE_FOR_CHATBOT.md)
- **Fichiers modifi├®s** : `SGEnhancedGridLayout.py` (nouveau), `SGLayoutOrderTableDialog.py` (nouveau), `SGAbstractLayout.py`, `SGVerticalLayout.py`, `SGHorizontalLayout.py`, `SGGridLayout.py`, `SGGameSpace.py`, `SGModel.py`, `ex_enhanced_grid_layout_1.py`, documentation compl├¿te
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : Syst├¿me Enhanced Grid Layout complet et int├®gr├®, architecture polymorphique am├®lior├®e, interface utilisateur intuitive, documentation ├á jour

### Septembre 2025 - Fonctionnalit├® de zoom pour les grilles (MAJOR)
- **Description** : Impl├®mentation compl├¿te de la fonctionnalit├® de zoom avec molette de souris pour les grilles SGE
- **Solution** : 
  1. Ajout wheelEvent() dans SGGrid pour d├®tecter molette de souris
  2. Impl├®mentation zoomIn()/zoomOut() avec gestion niveaux ind├®pendants
  3. Strat├®gie de recr├®ation des AgentView pour maintenir positions pendant zoom
  4. Correction calculs positionnement hexagonal (facteur 0.75 avec gap)
  5. Gestion explicite timing Qt avec move() forc├® des cellules
  6. M├®thode updateGridSize() pour synchroniser cellules et agents
  7. Support grilles carr├®es et hexagonales avec agents
  8. Nettoyage complet des prints de debug
  9. Cr├®ation exemples organis├®s par complexit├® (ex_zoom_1.py ├á ex_zoom_3.py)
  10. Mise ├á jour documentation compl├¿te (FUTURE_PLAN.md, README_developer.md, CONTEXT_SGE_FOR_CHATBOT.md)
- **Fichiers modifi├®s** : `SGGrid.py`, `SGCellView.py`, `SGAgentView.py`, `SGAgent.py`, `ex_zoom_1.py`, `ex_zoom_2.py`, `ex_zoom_3.py`, `FUTURE_PLAN.md`, `README_developer.md`, `CONTEXT_SGE_FOR_CHATBOT.md`
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : Fonctionnalit├® de zoom compl├¿te et robuste pour tous types de grilles avec agents, documentation mise ├á jour

### 26/12/2024 - Refactoring drag & drop des gameSpaces (MAJOR)
- **Description** : Syst├¿me de drag & drop non intuitif avec QDrag, SGControlPanel non draggable, SGGrid incompatible avec nouveau syst├¿me, hauteur excessive SGUserSelector
- **Solution** : 
  1. Abandon complet du syst├¿me QDrag au profit d'un mouvement direct bas├® sur global mouse position
  2. Impl├®mentation du comportement hotspot intuitif (point cliqu├® reste sous curseur)
  3. Refactoring SGControlPanel pour utiliser constructeur __init__ standard
  4. Correction SGControlPanel.mousePressEvent pour appeler super().mousePressEvent()
  5. Mise ├á jour SGPlayer pour utiliser nouveau constructeur SGControlPanel
  6. Correction SGGrid.mouseMoveEvent pour d├®l├®guer ├á super() quand isDraggable
  7. Ajout orientation verticale/horizontale dans SGUserSelector
  8. R├®duction hauteur SGUserSelector (padding r├®duit, min_height 25px)
  9. Cr├®ation exemple syntax_examples pour d├®monstration orientation
  10. Tests de validation avec exStep8.py et ex_userSelector_orientation.py
- **Fichiers modifi├®s** : `SGGameSpace.py`, `SGControlPanel.py`, `SGPlayer.py`, `SGGrid.py`, `SGUserSelector.py`, `SGModel.py`, `ex_userSelector_orientation.py` (nouveau), `FUTURE_PLAN.md`
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : Syst├¿me de drag & drop fluide et intuitif pour tous les gameSpaces, comportement hotspot coh├®rent, SGControlPanel et SGGrid compatibles

### 26/12/2024 - Gestion de taille des gameSpaces (MAJOR)
- **Description** : Probl├¿mes de sizing dans les gameSpaces : hauteur excessive, d├®bordement widgets internes, tailles disproportionn├®es, sizing fixe non adaptatif
- **Solution** : 
  1. Cr├®ation de `SGGameSpaceSizeManager` pour centraliser la logique de sizing
  2. Int├®gration dans `SGGameSpace` avec m├®thodes utilitaires (`adjustSizeToContent`, `calculateContentWidth/Height`)
  3. Refactoring `SGTextBox` pour sizing dynamique bas├® sur `layout.sizeHint()`
  4. Refactoring `SGEndGameRule` pour sizing adaptatif des conditions
  5. Remplacement `QTextEdit` par `QLabel` dans `SGEndGameCondition` avec word wrapping dynamique
  6. R├®duction hauteur `SGUserSelector` (50px ÔåÆ 25px + padding r├®duit)
  7. Am├®lioration factory method `newTextBox` avec param├¿tres complets
  8. Respect des tailles manuelles (`sizeX`/`sizeY`) avec priorit├® sur sizing automatique
  9. Correction d├®bordement widgets internes dans `SGTextBox`
  10. ├ëlimination des tailles disproportionn├®es dans `SGEndGameCondition`
- **Fichiers modifi├®s** : `SGGameSpaceSizeManager.py` (nouveau), `SGGameSpace.py`, `SGTextBox.py`, `SGEndGameRule.py`, `SGEndGameCondition.py`, `SGUserSelector.py`, `SGModel.py`, `FUTURE_PLAN.md`
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : Syst├¿me de sizing adaptatif et coh├®rent pour tous les gameSpaces, ├®limination des probl├¿mes de taille

### 26/12/2024 - Architecture Model-View compl├¿te (MAJOR)
- **Description** : Refactoring complet de l'architecture Model-View avec toutes les corrections finales
- **Solution** : 
  1. Impl├®mentation compl├¿te de l'architecture Model-View pour SGAgent, SGCell, SGEntity
  2. Renommage SGCellModel ÔåÆ SGCell et SGEntityModel ÔåÆ SGEntity pour coh├®rence
  3. Renommage SGEntityDefFactory ÔåÆ SGEntityFactory pour clart├®
  4. Correction des m├®thodes SGEntityDef pour retourner seulement les mod├¿les
  5. Suppression des m├®thodes dupliqu├®es et obsol├¿tes
  6. Protection RuntimeError avec try-except dans deleteEntity()
  7. Correction des bugs UI (control panels, tooltips, drag & drop)
  8. Gestion robuste du cycle de vie des vues Qt
  9. Factory pattern pour cr├®ation coh├®rente des paires Model-View
  10. API transparente pour modelers (pas de changement n├®cessaire)
  11. Documentation compl├¿te dans README_developer.md et CONTEXT_SGE_FOR_CHATBOT.md
- **Fichiers modifi├®s** : 25+ fichiers principaux
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Commits** : Multiple commits avec push sur main
- **Impact** : Architecture Model-View compl├¿tement fonctionnelle, d├®placement fluide des agents, API transparente

### 26/12/2024 - Corrections finales Model-View (MAJOR)
- **Description** : Corrections des m├®thodes SGEntityDef et r├®solution des bugs UI finaux
- **Solution** : 
  1. Correction newAgentAtCoords() pour retourner seulement le mod├¿le (pas le tuple)
  2. Correction newCell() pour retourner seulement le mod├¿le (pas le tuple)
  3. Correction newAgentOnCell() pour ajouter seulement le mod├¿le ├á self.entities
  4. Suppression des m├®thodes dupliqu├®es dans SGEntityDef
  5. Protection RuntimeError avec try-except dans deleteEntity() pour vues d├®j├á supprim├®es
  6. Correction drag & drop avec v├®rifications robustes dans SGGameSpace
  7. Activation visuelle control panels avec update() dans SGControlPanel
  8. Tests de validation avec CarbonPolis.py sans erreur
- **Fichiers modifi├®s** : SGEntityDef.py, SGGameSpace.py, SGControlPanel.py, examples/
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : API coh├®rente pour modelers, bugs UI r├®solus, architecture Model-View stable

### 26/12/2024 - Syst├¿me de g├®n├®ration de catalogue de m├®thodes (MAJOR)
- **Description** : Impl├®mentation compl├¿te d'un syst├¿me de g├®n├®ration automatique de catalogue de m├®thodes SGE avec extraction, cat├®gorisation, et g├®n├®ration de documentation
- **Solution** : 
  1. Cr├®ation de SGMethodsCatalog.py avec extraction automatique des m├®thodes
  2. Gestion de l'h├®ritage r├®cursif (SGCell ÔåÆ SGEntity ÔåÆ AttributeAndValueFunctionalities)
  3. Syst├¿me de cat├®gorisation avec tags @CATEGORY: explicites
  4. G├®n├®ration de documentation JSON, HTML et snippets VS Code
  5. M├®thodes d'identification et de tagage automatique des m├®thodes ambigu├½s
  6. Am├®lioration extraction des param├¿tres et retours depuis docstrings
  7. Extension palette couleurs Qt dans SGExtensions.py
  8. Correction probl├¿mes de couleurs et snippets VS Code
  9. Documentation compl├¿te avec exemples d'utilisation
  10. Tests valid├®s avec g├®n├®ration de catalogues complets
- **Fichiers modifi├®s** : SGMethodsCatalog.py (nouveau), sge_methods_catalog.json, sge_methods_catalog.html, sge_methods_snippets.json, AttributeAndValueFunctionalities.py, SGEntityType.py, SGAgent.py, SGCell.py, SGEntityView.py, SGExtensions.py, ex_colors.py, documentation compl├¿te
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : Syst├¿me complet de g├®n├®ration de catalogue de m├®thodes avec extraction automatique, cat├®gorisation intelligente, gestion de l'h├®ritage, et g├®n├®ration de documentation JSON/HTML/snippets

### 26/12/2024 - Syst├¿me d'export d'ex├®cutables SGE (MAJOR)
- **Description** : Cr├®ation d'un syst├¿me complet pour exporter des mod├¿les SGE en ex├®cutables Windows autonomes avec PyInstaller
- **Solution** : 
  1. Cr├®ation de la classe SGExeBuilder.py avec 65 d├®pendances SGE incluses
  2. G├®n├®ration automatique du fichier .spec avec template PyInstaller
  3. Inclusion de toutes les ressources SGE (mainClasses, icon, images)
  4. Guide complet guide-export-exe.md avec exemples et d├®pannage
  5. Support des options personnalis├®es (nom, ic├┤ne, ressources)
  6. R├®solution des modules manquants (logging.config, PyQt5.QtSvg, screeninfo, matplotlib.backends, pandas)
  7. Test valid├® avec morpion_game.py ÔåÆ MorpionGame.exe (143.7 MB)
  8. Ex├®cutable fonctionnel et autonome sur Windows
  9. Syst├¿me pr├¬t pour export de tous les mod├¿les SGE
- **Fichiers modifi├®s** : guide-export-exe.md (nouveau), mainClasses/SGExeBuilder.py (nouveau), morpion_game.spec (g├®n├®r├®), dist/MorpionGame.exe (g├®n├®r├®)
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : Syst├¿me complet d'export d'ex├®cutables avec classe SGE d├®di├®e, guide d├®taill├®, et ex├®cutable fonctionnel

### 26/12/2024 - Architecture Model-View (MAJOR)
- **Description** : Refactoring complet pour s├®parer Model et View dans SGAgent, SGCell, SGEntity
- **Solution** : 
  1. Cr├®ation de classes View : SGAgentView, SGCellView
  2. Refactoring SGAgent pour h├®riter de SGEntity et d├®l├®guer UI
  3. Renommage SGCellModel ÔåÆ SGCell pour coh├®rence nomenclature
  4. Factory pattern dans SGEntityFactory pour cr├®ation coh├®rente
  5. Gestion robuste du cycle de vie des vues (show, update, repaint)
  6. M├®thodes standard sans suffixe WithModelView pour API modeler
  7. Documentation compl├¿te dans README_developer.md
- **Fichiers modifi├®s** : 15+ fichiers principaux
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Commits** : Multiple commits avec push sur refactor/model-view-separation
- **Impact** : Architecture plus propre, d├®placement fluide des agents, API transparente pour modelers

### 26/12/2024 - Agents dupliqu├®s et mal positionn├®s
- **Description** : Agents affich├®s deux fois (position correcte + position 0,0)
- **Solution** : 
  1. Suppression cr├®ation automatique de vue dans SGAgent.__init__
  2. D├®l├®gation cr├®ation vue ├á SGEntityFactory
  3. Gestion explicite du parent des vues lors du d├®placement
  4. Appel syst├®matique de show() apr├¿s positioning
- **Fichiers modifi├®s** : SGAgent.py, SGEntityFactory.py, SGModel.py

### 26/12/2024 - Tooltips cass├®s apr├¿s drag & drop
- **Description** : Tooltips ne s'affichaient plus apr├¿s d├®placement d'agents
- **Solution** : 
  1. Ajout mouseReleaseEvent dans SGAgentView
  2. Reset robuste de self.dragging apr├¿s drag.exec_()
  3. Suppression logique fallback tooltip pour restaurer comportement original
- **Fichiers modifi├®s** : SGAgentView.py

### 26/12/2024 - Control panels invisibles ou non activ├®s
- **Description** : Control panels disparaissaient lors du drag ou n'├®taient pas visuellement activ├®s
- **Solution** : 
  1. V├®rification robuste dans SGGameSpace.mouseMoveEvent (isVisible, parent, bounds)
  2. Ajout self.update() dans SGControlPanel.setActivation pour forcer repaint
  3. D├®l├®gation activation control panels ├á SGTimeManager.updateControlPanelsForCurrentPhase
- **Fichiers modifi├®s** : SGGameSpace.py, SGControlPanel.py, SGTimeManager.py, SGModel.py

### 26/12/2024 - Imports circulaires et r├®f├®rences obsol├¿tes
- **Description** : Erreurs d'imports apr├¿s suppression SGCellModel.py et r├®f├®rences ├á SGCell
- **Solution** : 
  1. Replace all SGCellModel ÔåÆ SGCell dans tous les fichiers
  2. Mise ├á jour tous les imports pour pointer vers mainClasses.SGCell
  3. Suppression r├®f├®rences obsol├¿tes et m├®thodes temporaires
- **Fichiers modifi├®s** : 13 fichiers avec imports mis ├á jour

### 25/08/2025 - Am├®lioration API d├®l├®gation et conversion noms de joueurs
- **Description** : Les m├®thodes de d├®l├®gation dans SGModel ne prenaient pas en compte tous les param├¿tres disponibles et la conversion automatique des noms de joueurs ├®tait limit├®e ├á 'Admin'
- **Solution** : 
  1. Compl├®tion des m├®thodes de d├®l├®gation `newPlayPhase` et `newModelPhase` avec tous les param├¿tres
  2. Extension de la conversion automatique des noms de joueurs en instances pour tous les joueurs
  3. Gestion d'erreurs robuste avec warnings pour les noms invalides
  4. Cr├®ation de tests pytest complets pour valider la fonctionnalit├®
  5. Configuration pytest.ini pour l'environnement de test
- **Fichiers modifi├®s** : `mainClasses/SGModel.py`, `mainClasses/SGTimeManager.py`, `tests/test_player_names_in_phases.py` (nouveau), `pytest.ini` (nouveau)
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Impact** : API plus intuitive et robuste pour les modelers

### 25/08/2025 - Refactoring Admin-to-super-player (MAJOR)
- **Description** : Transformation compl├¿te du syst├¿me Admin pour utiliser le syst├¿me gameAction standard
- **Solution** : 
  1. Cr├®ation de `SGAdminPlayer` h├®ritant de `SGPlayer`
  2. S├®paration compl├¿te `SGLegend` (pure l├®gende) et `SGControlPanel` (interface)
  3. Ajout d'attributs de type (`isLegend`, `isControlPanel`, etc.)
  4. API ergonomique avec m├®thodes de d├®l├®gation
  5. D├®couverte automatique des attributs d'entit├®s
  6. Actions de modification avec dialogue utilisateur
- **Fichiers modifi├®s** : 15+ fichiers principaux
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)
- **Commits** : Multiple commits avec cherry-pick sur main

### 25/08/2025 - Imports circulaires et bugs d'initialisation
- **Description** : Probl├¿mes d'imports circulaires et d'ordre d'initialisation
- **Solution** : 
  1. Commentaire des imports probl├®matiques
  2. R├®organisation de l'ordre d'initialisation dans SGModel
  3. Gestion des cas edge dans SGAbstractAction.canBeUsed()
- **Fichiers modifi├®s** : SGAbstractAction.py, SGCell.py, SGModel.py

### 25/08/2025 - Conflits git et cherry-pick
- **Description** : Conflits lors du cherry-pick sur main
- **Solution** : 
  1. R├®solution manuelle des conflits
  2. Adaptation du code pour la branche main
  3. Validation des fonctionnalit├®s apr├¿s merge

### 25/08/2025 - ModuleNotFoundError: No module named 'screeninfo'
- **Description** : L'import `from screeninfo import get_monitors` dans SGModel.py ├®chouait
- **Solution** : 
  1. Ajout de `screeninfo>=0.8.1` dans `pyproject.toml`
  2. Suppression de `requirements.txt` (├®viter la duplication)
  3. Installation de SGE dans l'environnement global : `pip install -e .`
  4. Configuration de l'├®diteur pour utiliser le bon interpr├®teur Python
- **Fichiers modifi├®s** : `pyproject.toml`, `requirements.txt` (supprim├®)
- **Chat utilis├®** : Claude Sonnet 4 (Cursor)

---

## D├®cisions importantes

### D├®cembre 2024 - Organisation des m├®thodes selon conventions SGE
- **Contexte** : Besoin de suivre les conventions SGE d'organisation des m├®thodes pour am├®liorer la maintenabilit├®
- **D├®cision prise** : Organiser SGModel.py selon la structure standard SGE avec s├®paration DEVELOPER/MODELER et sous-sections par responsabilit├®
- **Impact** : 
  - Code plus lisible et maintenable
  - Navigation facilit├®e dans l'IDE
  - Respect des conventions SGE
  - Structure pr├®visible pour les d├®veloppeurs

### D├®cembre 2024 - Extraction MQTT dans classe d├®di├®e
- **Contexte** : Logique MQTT m├®lang├®e avec logique principale SGModel, violation du principe de responsabilit├® unique
- **D├®cision prise** : Extraire toute la logique MQTT dans une classe d├®di├®e SGMQTTManager
- **Impact** : 
  - S├®paration claire des responsabilit├®s
  - Code plus maintenable et testable
  - API modeler am├®lior├®e avec param├¿tre broker_host optionnel
  - Facilit├® d'extension des fonctionnalit├®s MQTT

### D├®cembre 2024 - M├®thodes placeholder pour visibilit├® IDE
- **Contexte** : Besoin d'am├®liorer la visibilit├® des sections dans l'outline de l'IDE
- **D├®cision prise** : Ajouter des m├®thodes placeholder (__SECTION_NAME__) dans chaque section
- **Impact** : 
  - Navigation am├®lior├®e dans l'IDE
  - Structure visible dans l'outline
  - Facilit├® de maintenance

### Septembre 2025 - Syst├¿me de persistance des configurations Enhanced Grid Layout
- **Contexte** : Besoin de permettre aux modelers de sauvegarder et recharger leurs configurations Enhanced Grid Layout entre sessions
- **D├®cision prise** : Impl├®menter un syst├¿me complet de persistance avec JSON, gestion des types de position, et API modeler intuitive
- **Impact** : 
  - Persistance des configurations entre sessions
  - API modeler simple (saveLayoutConfig, loadLayoutConfig, getAvailableLayoutConfigs)
  - Gestion robuste des types de position (absolute/mixed/layoutOrder)
  - Optimisations de performance avec cache pour lookups O(1)
  - Isolation des configurations par mod├¿le
  - Interface utilisateur compl├¿te avec dialogues de gestion

### Septembre 2025 - Attribut _positionType explicite dans SGGameSpace
- **Contexte** : Confusion dans la gestion des types de position avec d├®tection dynamique complexe
- **D├®cision prise** : Introduire un attribut _positionType explicite avec m├®thodes de gestion d'├®tat
- **Impact** : 
  - ├ëtat explicite et coh├®rent des gameSpaces
  - M├®thodes setToAbsolute(), setToLayoutOrder(), setToMixed() pour gestion d'├®tat
  - Transitions automatiques (layoutOrder ÔåÆ mixed lors du drag)
  - Restauration intelligente des layoutOrder originaux
  - ├ëlimination de la d├®tection dynamique complexe

### Septembre 2025 - Optimisations de performance avec cache gameSpaces_cache
- **Contexte** : Recherches lin├®aires r├®p├®t├®es dans SGLayoutOrderTableDialog causant des probl├¿mes de performance
- **D├®cision prise** : Impl├®menter un cache gameSpaces_cache pour les lookups O(1)
- **Impact** : 
  - Am├®lioration significative des performances (lookups O(n) ÔåÆ O(1))
  - R├®duction des it├®rations r├®p├®t├®es sur self.model.gameSpaces.values()
  - Cache initialis├® une seule fois dans __init__
  - Optimisation de toutes les m├®thodes critiques (accept, validateLayoutOrderChanges, etc.)

### Septembre 2025 - Renommage absolute_position ÔåÆ manual_position
- **Contexte** : Terme "absolute_position" utilis├® pour les types "absolute" et "mixed", cr├®ant une confusion s├®mantique
- **D├®cision prise** : Renommer en "manual_position" pour refl├®ter l'usage r├®el (positionnement manuel)
- **Impact** : 
  - Coh├®rence s├®mantique dans les fichiers JSON
  - Clarification de l'usage (positionnement manuel vs automatique)
  - Support de la r├®trocompatibilit├® avec fallback sur "absolute_position"
  - Documentation plus claire et intuitive

### Septembre 2025 - Architecture polymorphique pour les layouts
- **Contexte** : Architecture non polymorphique avec logique conditionnelle dans SGModel.applyAutomaticLayout()
- **D├®cision prise** : Refactoring polymorphique avec m├®thode applyLayout() dans SGAbstractLayout et ses sous-classes
- **Impact** : 
  - Architecture plus propre et extensible
  - D├®l├®gation de la logique de layout aux classes sp├®cialis├®es
  - Facilit├® d'ajout de nouveaux types de layouts
  - Code plus maintenable et testable

### Septembre 2025 - Syst├¿me layoutOrder pour contr├┤le utilisateur
- **Contexte** : Besoin de permettre aux utilisateurs de contr├┤ler l'ordre des gameSpaces dans Enhanced Grid Layout
- **D├®cision prise** : Impl├®menter un syst├¿me layoutOrder avec validation globale et r├®organisation s├®quentielle
- **Impact** : 
  - Contr├┤le utilisateur de l'ordre des gameSpaces
  - Validation robuste des conflits de layoutOrder
  - R├®organisation automatique pour ├®liminer les trous
  - Interface utilisateur intuitive avec tableau ├®ditable

### Septembre 2025 - Support positionnement manuel avec layoutOrder="manual_position"
- **Contexte** : Besoin de distinguer les gameSpaces positionn├®s manuellement par le modeler
- **D├®cision prise** : Utiliser layoutOrder="manual_position" pour les gameSpaces avec moveToCoords()
- **Impact** : 
  - S├®paration claire entre positionnement automatique et manuel
  - Respect des choix du modeler
  - Tooltips informatifs ("Position set manually")
  - Exclusion des gameSpaces manuels de la gestion automatique

### Septembre 2025 - Renommage syst├®matique pID ÔåÆ layoutOrder
- **Contexte** : Terminologie confuse avec "pID" peu compr├®hensible
- **D├®cision prise** : Renommage syst├®matique pID ÔåÆ layoutOrder dans tout le code et la documentation
- **Impact** : 
  - Terminologie plus claire et intuitive
  - Code plus lisible et maintenable
  - Documentation coh├®rente
  - Interface utilisateur compr├®hensible

### Septembre 2025 - Renommage EGL ÔåÆ Enhanced Grid Layout
- **Contexte** : Acronyme EGL peu compr├®hensible pour les d├®veloppeurs
- **D├®cision prise** : Utiliser "Enhanced Grid Layout" pour les ├®l├®ments publics et "Enhanced Grid" pour les ├®l├®ments priv├®s
- **Impact** : 
  - Documentation plus accessible
  - Code plus compr├®hensible
  - Interface utilisateur claire
  - Facilit├® de maintenance

### Septembre 2025 - Strat├®gie de recr├®ation des AgentView pour le zoom
- **Contexte** : Positionnement incorrect des agents lors du zoom, probl├¿me de timing entre mises ├á jour des cellules et agents
- **D├®cision prise** : Impl├®menter une strat├®gie de recr├®ation compl├¿te des AgentView pendant le zoom
- **Impact** : 
  - Destruction et recr├®ation des AgentView pour garantir positionnement correct
  - Synchronisation parfaite entre positions des cellules et agents
  - Gestion explicite du timing Qt avec move() forc├® des cellules
  - Maintien des positions relatives des agents (center, corners, random)

### Septembre 2025 - Correction calculs positionnement hexagonal
- **Contexte** : Erreur dans le calcul de positionnement vertical des cellules hexagonales
- **D├®cision prise** : Corriger le facteur 0.75 pour inclure le gap dans le calcul
- **Impact** : 
  - Calcul correct : `(grid_size + grid_gap) * 0.75` au lieu de `grid_size * 0.75`
  - Positionnement pr├®cis des cellules hexagonales
  - Agents correctement centr├®s dans les hexagones

### Septembre 2025 - Organisation des exemples par complexit├®
- **Contexte** : Besoin d'exemples p├®dagogiques pour la fonctionnalit├® de zoom
- **D├®cision prise** : Organiser les exemples du plus simple au plus complexe (ex_zoom_1.py ├á ex_zoom_3.py)
- **Impact** : 
  - ex_zoom_1.py : Grille carr├®e simple avec agents au centre
  - ex_zoom_2.py : Multi-grilles (carr├®e + hexagonale) avec agents
  - ex_zoom_3.py : Agents avec toutes les positions possibles
  - Progression p├®dagogique claire pour les utilisateurs

### 26/12/2024 - SGGameSpaceSizeManager pour centraliser la gestion de taille
- **Contexte** : Probl├¿mes de sizing dans les gameSpaces : hauteur excessive, d├®bordement widgets internes, tailles disproportionn├®es, sizing fixe non adaptatif
- **D├®cision prise** : Cr├®er une classe d├®di├®e `SGGameSpaceSizeManager` pour centraliser la logique de sizing, similaire ├á `SGAspect` pour les styles
- **Impact** : 
  - Centralisation de la logique de sizing dans une classe r├®utilisable
  - S├®paration des responsabilit├®s (sizing vs styles)
  - API coh├®rente pour tous les gameSpaces
  - Facilit├® de maintenance et d'extension

### 26/12/2024 - Sizing dynamique bas├® sur layout.sizeHint()
- **Contexte** : Sizing fixe non adaptatif dans SGTextBox et SGEndGameRule
- **D├®cision prise** : Utiliser `layout.sizeHint()` comme source principale de sizing, avec fallback sur calcul manuel
- **Impact** : 
  - Sizing adaptatif au contenu r├®el
  - Respect des contraintes Qt
  - ├ëlimination des tailles disproportionn├®es
  - Meilleure int├®gration avec le syst├¿me Qt

### 26/12/2024 - Remplacement QTextEdit par QLabel dans SGEndGameCondition
- **Contexte** : Taille disproportionn├®e des SGEndGameCondition par rapport au texte
- **D├®cision prise** : Remplacer `QTextEdit` par `QLabel` avec word wrapping dynamique bas├® sur la longueur du texte
- **Impact** : 
  - Taille adapt├®e au contenu texte
  - Word wrapping intelligent (seuil ├á 50 caract├¿res)
  - Interface plus l├®g├¿re et performante
  - Sizing coh├®rent avec les autres widgets

### 26/12/2024 - Priorit├® des tailles manuelles sur sizing automatique
- **Contexte** : Besoin de respecter les tailles manuelles (sizeX/sizeY) tout en gardant le sizing automatique
- **D├®cision prise** : Prioriser les tailles manuelles dans `getSizeXGlobal()` et `getSizeYGlobal()` avec fallback sur sizing automatique
- **Impact** : 
  - Flexibilit├® pour les modelers (override possible)
  - Sizing automatique par d├®faut
  - API intuitive et pr├®visible
  - Respect des contraintes sp├®cifiques

### 26/12/2024 - Centralisation m├®thodes legacy UI
- **Contexte** : Duplication des m├®thodes UI dans SGAgent et SGCell apr├¿s architecture Model-View
- **D├®cision prise** : Centraliser toutes les m├®thodes legacy UI dans SGEntity pour ├®viter la duplication
- **Impact** : Code plus maintenable, h├®ritage coh├®rent, suppression de la duplication

### 26/12/2024 - M├®thodes utilitaires SGExtensions
- **Contexte** : Besoin de m├®thodes utilitaires communes pour ├®viter la duplication de code
- **D├®cision prise** : Cr├®er des m├®thodes utilitaires dans SGExtensions.py (execute_callable_with_entity, normalize_type_name)
- **Impact** : Code plus r├®utilisable, gestion dynamique des arguments lambda, normalisation des noms d'esp├¿ces

### 26/12/2024 - Documentation PowerShell vs Bash
- **Contexte** : Probl├¿mes r├®currents avec la syntaxe PowerShell (&& non support├®)
- **D├®cision prise** : Documenter explicitement les diff├®rences PowerShell vs Bash dans CONTEXT_SGE_FOR_CHATBOT.md
- **Impact** : ├ëvite les erreurs courantes pour les futurs chatbots

### 26/12/2024 - Exemples p├®dagogiques de d├®placement
- **Contexte** : Besoin d'exemples clairs pour les diff├®rentes m├®thodes de d├®placement
- **D├®cision prise** : Cr├®er ex_move_1.py (moveTo), ex_move_2.py (moveAgent), ex_move_3.py (numberOfMovement)
- **Impact** : Documentation pratique pour les modelers, exemples complets et test├®s

### 26/12/2024 - API moveAgent unifi├®e et auto-d├®tection
- **Contexte** : Besoin d'unifier l'API moveAgent avec un param├¿tre `target` flexible
- **D├®cision prise** : 
  1. Remplacer `cellID` par `target` (plus g├®n├®rique)
  2. `target` accepte int (ID), tuple (coords), str (direction)
  3. Auto-d├®tection de la m├®thode bas├®e sur le type de `target`
  4. `method='cardinal'` ÔåÆ `method='direction'` (plus clair)
- **Impact** : API plus intuitive et flexible pour les modelers

### 26/12/2024 - Protection race conditions Qt
- **Contexte** : Race conditions lors de clics rapides sur nextTurn causant RuntimeError
- **D├®cision prise** : Ajouter `try/except RuntimeError` dans SGAgentView.getPositionInEntity()
- **Impact** : Protection contre les crashes lors d'op├®rations concurrentes

### 26/12/2024 - Architecture Model-View
- **Contexte** : Besoin de d├®placer les agents sans perdre leur ├®tat et am├®liorer l'organisation du code
- **D├®cision prise** : Impl├®mentation compl├¿te de l'architecture Model-View pour SGAgent, SGCell, SGEntity
- **Impact** : 
  - Architecture plus propre avec s├®paration claire logique/UI
  - D├®placement fluide des agents sans perte d'├®tat
  - API transparente pour les modelers (pas de changement n├®cessaire)
  - Meilleure maintenabilit├® et extensibilit├®

### 26/12/2024 - Nomenclature coh├®rente
- **Contexte** : Incoh├®rence entre SGAgent (sans suffixe) et SGCellModel (avec suffixe)
- **D├®cision prise** : Renommage SGCellModel ÔåÆ SGCell pour coh├®rence
- **Impact** : Nomenclature unifi├®e et plus intuitive pour les d├®veloppeurs

### 26/12/2024 - API transparente pour modelers
- **Contexte** : Les modelers ne doivent pas ├¬tre impact├®s par l'architecture Model-View
- **D├®cision prise** : 
  1. M├®thodes standard sans suffixe WithModelView (newAgentAtCoords, newCell, etc.)
  2. Factory pattern pour cr├®ation automatique des paires Model-View
  3. D├®l├®gation transparente entre Model et View
- **Impact** : Aucun changement n├®cessaire dans le code des modelers

### 26/12/2024 - Gestion robuste du cycle de vie des vues
- **Contexte** : Probl├¿mes de positioning et d'affichage des vues
- **D├®cision prise** : 
  1. Utilisation syst├®matique de show() apr├¿s cr├®ation/d├®placement
  2. Gestion explicite du parent des vues lors du d├®placement entre grilles
  3. Diff├®renciation claire entre update() (asynchrone) et repaint() (synchrone)
- **Impact** : Affichage robuste et coh├®rent des ├®l├®ments UI

### 25/08/2025 - Attributs de type identification
- **Contexte** : Besoin de distinguer les types d'objets sans h├®ritage complexe
- **D├®cision prise** : Utiliser des attributs bool├®ens `is*` (isLegend, isControlPanel, etc.)
- **Impact** : S├®paration claire des responsabilit├®s, API plus intuitive

### 25/08/2025 - API ergonomique et conversion automatique
- **Contexte** : Simplifier l'API pour les modelers et permettre l'utilisation de noms de joueurs
- **D├®cision prise** : 
  1. Cr├®er des m├®thodes de d├®l├®gation compl├¿tes dans les classes principales
  2. ├ëtendre la conversion automatique des noms de joueurs en instances (pas seulement 'Admin')
- **Impact** : 
  - `model.newPlayPhase()` au lieu de `model.timeManager.newPlayPhase()`
  - `["Player 1", "Admin"]` au lieu de `[Player1, adminPlayer]`

### 25/08/2025 - Gestion des d├®pendances
- **Contexte** : Duplication entre requirements.txt et pyproject.toml
- **D├®cision prise** : Utiliser uniquement pyproject.toml pour les d├®pendances
- **Impact** : Simplification de la gestion des d├®pendances, standard moderne PEP 517/518

---

## Conventions d├®couvertes et document├®es

### D├®cembre 2024 - Organisation des m├®thodes selon conventions SGE
- **Convention** : Organiser SGModel.py selon la structure standard SGE avec s├®paration DEVELOPER/MODELER et sous-sections par responsabilit├®
- **Exemples** : INITIALIZATION METHODS, UI MANAGEMENT METHODS, ENTITY MANAGEMENT METHODS, LAYOUT MANAGEMENT METHODS, GAME FLOW MANAGEMENT METHODS, UTILITY METHODS
- **Avantage** : Code plus lisible et maintenable, navigation facilit├®e dans l'IDE, respect des conventions SGE

### D├®cembre 2024 - Extraction MQTT dans classe d├®di├®e
- **Convention** : Extraire toute la logique MQTT dans une classe d├®di├®e SGMQTTManager pour s├®paration des responsabilit├®s
- **Exemples** : `SGMQTTManager.setMQTTProtocol()`, `SGMQTTManager.connect_mqtt()`, `SGMQTTManager.buildNextTurnMsgAndPublishToBroker()`
- **Avantage** : S├®paration claire des responsabilit├®s, code plus maintenable et testable, API modeler am├®lior├®e

### D├®cembre 2024 - M├®thodes placeholder pour visibilit├® IDE
- **Convention** : Ajouter des m├®thodes placeholder (__SECTION_NAME__) dans chaque section pour am├®liorer la visibilit├® dans l'outline de l'IDE
- **Exemples** : `def __INITIALIZATION_METHODS__(self): pass`, `def __UI_MANAGEMENT_METHODS__(self): pass`
- **Avantage** : Navigation am├®lior├®e dans l'IDE, structure visible dans l'outline, facilit├® de maintenance

### Septembre 2025 - Syst├¿me de persistance des configurations Enhanced Grid Layout
- **Convention** : Utiliser JSON pour la persistance des configurations avec structure hi├®rarchique par mod├¿le
- **Exemples** : `layout_config.json` avec cl├®s "configurations" et filtrage par `model_name`
- **Avantage** : Persistance l├®g├¿re et lisible, isolation entre mod├¿les, facilit├® de d├®bogage

### Septembre 2025 - Attribut _positionType explicite pour gestion d'├®tat
- **Convention** : Utiliser un attribut explicite _positionType avec m├®thodes de gestion d'├®tat
- **Exemples** : `setToAbsolute()`, `setToLayoutOrder()`, `setToMixed()`, `getPositionType()`
- **Avantage** : ├ëtat coh├®rent et pr├®visible, ├®limination de la d├®tection dynamique complexe

### Septembre 2025 - Cache gameSpaces_cache pour optimisations O(1)
- **Convention** : Utiliser un cache initialis├® une fois pour ├®viter les recherches lin├®aires r├®p├®t├®es
- **Exemples** : `self.gameSpaces_cache = {gs.id: gs for gs in self.model.gameSpaces.values()}`
- **Avantage** : Am├®lioration significative des performances, r├®duction des it├®rations co├╗teuses

### Septembre 2025 - Renommage s├®mantique pour clart├®
- **Convention** : Renommer les termes techniques pour refl├®ter l'usage r├®el
- **Exemples** : `absolute_position` ÔåÆ `manual_position`, support r├®trocompatibilit├®
- **Avantage** : Coh├®rence s├®mantique, documentation plus claire, interface intuitive

### Septembre 2025 - Architecture polymorphique pour les layouts
- **Convention** : Utiliser le polymorphisme pour l'application des layouts avec m├®thode applyLayout() dans SGAbstractLayout
- **Exemples** : `model.layoutOfModel.applyLayout(model.gameSpaces.values())`
- **Avantage** : Architecture extensible et maintenable, d├®l├®gation de la logique aux classes sp├®cialis├®es

### Septembre 2025 - Syst├¿me layoutOrder pour contr├┤le utilisateur
- **Convention** : Utiliser layoutOrder pour contr├┤ler l'ordre des gameSpaces dans Enhanced Grid Layout
- **Exemples** : `layoutOrder=1`, `layoutOrder="manual_position"`, validation globale des conflits
- **Avantage** : Contr├┤le utilisateur intuitif, validation robuste, r├®organisation automatique

### Septembre 2025 - Support positionnement manuel avec layoutOrder="manual_position"
- **Convention** : Utiliser layoutOrder="manual_position" pour les gameSpaces positionn├®s manuellement
- **Exemples** : `moveToCoords()` ÔåÆ `layoutOrder="manual_position"`, tooltips informatifs
- **Avantage** : S├®paration claire automatique/manuel, respect des choix du modeler

### Septembre 2025 - Renommage syst├®matique pour clart├®
- **Convention** : Renommer les termes techniques pour am├®liorer la compr├®hensibilit├®
- **Exemples** : pID ÔåÆ layoutOrder, EGL ÔåÆ Enhanced Grid Layout, "fixed_position" ÔåÆ "manual_position"
- **Avantage** : Code plus lisible, documentation accessible, interface utilisateur claire

### Septembre 2025 - Fonctionnalit├® de zoom avec molette de souris
- **Convention** : Utiliser wheelEvent() pour d├®tecter les ├®v├®nements de molette de souris sur les grilles
- **Exemples** : `wheelEvent()`, `zoomIn()`, `zoomOut()`, `setZoomLevel()`, `resetZoom()`
- **Avantage** : Zoom intuitif et fluide pour les utilisateurs

### Septembre 2025 - Strat├®gie de recr├®ation des AgentView
- **Convention** : Recr├®er compl├¿tement les AgentView lors du zoom pour garantir le positionnement correct
- **Exemples** : Destruction avec `setParent(None)` et `deleteLater()`, recr├®ation avec `SGAgentView(agent, grid)`
- **Avantage** : Synchronisation parfaite entre cellules et agents, positionnement pr├®cis

### Septembre 2025 - Gestion timing Qt pour le zoom
- **Convention** : Forcer le d├®placement des cellules avec `move()` avant de recr├®er les agents
- **Exemples** : `cell.view.move(cell.view.startX, cell.view.startY)` dans updateGridSize()
- **Avantage** : ├ëvite les probl├¿mes de timing entre mises ├á jour Qt

### Septembre 2025 - Calculs positionnement hexagonal
- **Convention** : Inclure le gap dans le facteur de calcul vertical hexagonal
- **Exemples** : `(grid_size + grid_gap) * 0.75` au lieu de `grid_size * 0.75`
- **Avantage** : Positionnement pr├®cis des cellules hexagonales

### 26/12/2024 - SGGameSpaceSizeManager pour centraliser la gestion de taille
- **Convention** : Utiliser `SGGameSpaceSizeManager` pour centraliser la logique de sizing des gameSpaces
- **Exemples** : `calculate_content_width()`, `calculate_content_height()`, `adjust_game_space_to_content()`
- **Avantage** : Centralisation de la logique, r├®utilisabilit├®, s├®paration des responsabilit├®s

### 26/12/2024 - Sizing dynamique bas├® sur layout.sizeHint()
- **Convention** : Prioriser `layout.sizeHint()` pour le sizing automatique avec fallback sur calcul manuel
- **Exemples** : `getSizeXGlobal()` et `getSizeYGlobal()` utilisent `sizeHint()` en premier
- **Avantage** : Sizing adaptatif au contenu r├®el, respect des contraintes Qt

### 26/12/2024 - Priorit├® des tailles manuelles sur sizing automatique
- **Convention** : Respecter les tailles manuelles (`sizeX`/`sizeY`) avec priorit├® sur sizing automatique
- **Exemples** : `if self.sizeX: return self.sizeX` avant `return self.calculateContentWidth()`
- **Avantage** : Flexibilit├® pour les modelers, sizing automatique par d├®faut

### 26/12/2024 - Word wrapping dynamique bas├® sur longueur de texte
- **Convention** : Utiliser des seuils de longueur pour activer/d├®sactiver le word wrapping
- **Exemples** : `setWordWrap(len(text) > 50)` dans SGEndGameCondition
- **Avantage** : Interface adapt├®e au contenu, sizing optimal

### 26/12/2024 - Centralisation m├®thodes legacy UI
- **Convention** : Centraliser toutes les m├®thodes legacy UI dans SGEntity pour ├®viter la duplication
- **Exemples** : show(), hide(), update(), move(), setGeometry(), resize(), etc. dans SGEntity
- **Avantage** : Code plus maintenable, h├®ritage coh├®rent, suppression de la duplication

### 26/12/2024 - M├®thodes utilitaires SGExtensions
- **Convention** : Utiliser SGExtensions.py pour les m├®thodes utilitaires communes
- **Exemples** : execute_callable_with_entity(), normalize_type_name()
- **Avantage** : Code r├®utilisable, gestion dynamique des arguments, normalisation des noms

### 26/12/2024 - Documentation PowerShell vs Bash
- **Convention** : Documenter explicitement les diff├®rences PowerShell vs Bash pour les chatbots
- **Exemples** : PowerShell ne supporte pas &&, utiliser des commandes s├®par├®es
- **Avantage** : ├ëvite les erreurs courantes pour les futurs chatbots

### 26/12/2024 - Exemples p├®dagogiques
- **Convention** : Cr├®er des exemples complets et test├®s pour chaque fonctionnalit├®
- **Exemples** : ex_move_1.py (moveTo), ex_move_2.py (moveAgent), ex_move_3.py (numberOfMovement)
- **Avantage** : Documentation pratique pour les modelers, exemples fiables

### 26/12/2024 - Standardisation IDs num├®riques
- **Convention** : Utiliser des IDs num├®riques partout pour coh├®rence
- **Exemples** : `SGCell.getId()` retourne `x + (grid.columns * (y - 1))`
- **Avantage** : Coh├®rence entre `getId()` et `cellIdFromCoords()`, ├®limination des incoh├®rences

### 26/12/2024 - API moveAgent unifi├®e
- **Convention** : Utiliser `target` pour tous les types de mouvement (ID/coords/direction)
- **Exemples** : `moveAgent(target=5)`, `moveAgent(target=(2,3))`, `moveAgent(target="up")`
- **Avantage** : API plus intuitive et flexible

### 26/12/2024 - Protection race conditions Qt
- **Convention** : Utiliser `try/except RuntimeError` pour les op├®rations sur vues Qt supprim├®es
- **Exemples** : `try: self.move(x,y) except RuntimeError: pass`
- **Avantage** : Protection contre les crashes lors d'op├®rations concurrentes

### 26/12/2024 - Architecture Model-View
- **Convention** : S├®paration claire entre Model (logique) et View (UI) pour les entit├®s principales
- **Exemples** : SGAgent/SGAgentView, SGCell/SGCellView
- **Avantage** : D├®placement fluide des agents, code plus maintenable, s├®paration des responsabilit├®s

### 26/12/2024 - Factory Pattern pour Model-View
- **Convention** : Utiliser des m├®thodes factory pour cr├®er des paires Model-View coh├®rentes
- **Exemples** : `entityDef.newAgentAtCoords()`, `entityDef.newCell()`
- **Avantage** : Cr├®ation automatique et coh├®rente, API transparente pour modelers

### 26/12/2024 - Cycle de vie des vues Qt
- **Convention** : Gestion robuste du cycle de vie avec show(), update(), repaint()
- **Exemples** : `agent.view.show()` apr├¿s d├®placement, `self.update()` pour repaint
- **Avantage** : Affichage coh├®rent et performant des ├®l├®ments UI

### 26/12/2024 - Nomenclature coh├®rente
- **Convention** : Noms de classes sans suffixe pour les mod├¿les principaux
- **Exemples** : SGAgent, SGCell (au lieu de SGAgentModel, SGCellModel)
- **Avantage** : API plus intuitive et coh├®rente

### 26/12/2024 - Syst├¿me de g├®n├®ration de catalogue de m├®thodes
- **Convention** : Utiliser SGMethodsCatalog.py pour g├®n├®rer automatiquement la documentation des m├®thodes
- **Exemples** : `catalog.generate_catalog()`, `catalog.save_to_json()`, `catalog.generate_html()`, `catalog.generate_snippets()`
- **Avantage** : Documentation automatique et ├á jour, d├®couverte des m├®thodes facilit├®e

### 26/12/2024 - Syst├¿me d'export d'ex├®cutables SGE
- **Convention** : Utiliser SGExeBuilder.py pour cr├®er des ex├®cutables Windows autonomes
- **Exemples** : `builder.build_exe("model.py")`, `builder.build_exe("model.py", output_name="MonJeu", icon="icone.ico")`
- **Avantage** : Export simple et automatis├®, ex├®cutables autonomes avec toutes les d├®pendances

### 26/12/2024 - Tags @CATEGORY pour cat├®gorisation explicite
- **Convention** : Utiliser des tags `@CATEGORY:` dans les commentaires avant les m├®thodes pour cat├®gorisation explicite
- **Exemples** : `# @CATEGORY: SET`, `# @CATEGORY: DO`, `# @CATEGORY: GET`
- **Avantage** : Cat├®gorisation pr├®cise des m├®thodes ambigu├½s, documentation coh├®rente

### 26/12/2024 - Gestion de l'h├®ritage r├®cursif
- **Convention** : Remonter r├®cursivement dans la cha├«ne d'h├®ritage pour extraire toutes les m├®thodes
- **Exemples** : SGCell ÔåÆ SGEntity ÔåÆ AttributeAndValueFunctionalities
- **Avantage** : Catalogue complet avec toutes les m├®thodes h├®rit├®es

### 26/12/2024 - Extension palette couleurs Qt
- **Convention** : ├ëtendre la palette Qt avec des couleurs personnalis├®es dans SGExtensions.py
- **Exemples** : `Qt.turquoise = QColor.fromRgb(64, 224, 208)`, `Qt.hotpink = QColor.fromRgb(255, 105, 180)`
- **Avantage** : Palette de couleurs ├®tendue pour les modelers
### 25/08/2025 - Type Identification Attributes
- **Convention** : Utiliser des attributs bool├®ens `is*` pour identifier le type d'objet
- **Exemples** : `isAdmin`, `isAgentType`, `isCellType`, `isLegend`, `isControlPanel`
- **Avantage** : S├®paration des responsabilit├®s sans h├®ritage complexe

### 25/08/2025 - API Ergonomics and Delegation
- **Convention** : Cr├®er des m├®thodes de d├®l├®gation dans les classes principales
- **Exemples** : `model.newPlayPhase()`, `model.getAdminPlayer()`
- **Avantage** : API plus intuitive pour les modelers

### 25/08/2025 - Complex Instance Creation
- **Convention** : Utiliser le pr├®fixe `new` pour cr├®er des instances complexes
- **Exemples** : `model.newModifyActionWithDialog()`
- **Avantage** : API coh├®rente et pr├®visible

### 25/08/2025 - Player Name Conversion
- **Convention** : Permettre l'utilisation de noms de joueurs dans les listes `activePlayers`
- **Exemples** : `["Player 1", "Admin", Player2]` (m├®lange noms et instances)
- **Avantage** : API plus flexible et intuitive pour les modelers

---

## Chats importants

### D├®cembre 2024 - Refactoring SGModel + Extraction MQTT (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Refactoring complet de SGModel.py pour suivre les conventions SGE d'organisation des m├®thodes et extraction de la fonctionnalit├® MQTT dans une classe d├®di├®e
- **R├®sultats** : 
  - Organisation des m├®thodes MODELER selon conventions SGE (NEW/ADD/SET, DELETE, GET/NB, IS/HAS, DO/DISPLAY)
  - D├®placement m├®thodes developer vers section DEVELOPER METHODS
  - Organisation m├®thodes developer en sous-sections par responsabilit├® (INITIALIZATION, UI MANAGEMENT, ENTITY MANAGEMENT, LAYOUT MANAGEMENT, GAME FLOW MANAGEMENT, UTILITY)
  - Extraction compl├¿te logique MQTT dans SGMQTTManager avec s├®paration configuration/lancement
  - Ajout param├¿tre optionnel broker_host pour modelers (localhost par d├®faut, online possible)
  - Correction API paho-mqtt avec CallbackAPIVersion.VERSION1
  - Mise ├á jour toutes r├®f├®rences MQTT vers SGMQTTManager
  - Ajout m├®thodes placeholder pour visibilit├® IDE outline
  - Documentation mise ├á jour (FUTURE_PLAN.md, CONTEXT_SGE_FOR_CHATBOT.md)
  - Tests valid├®s avec MQTT_GameExample_Player1.py
- **Fichiers modifi├®s** : `SGModel.py`, `SGMQTTManager.py` (nouveau), `SGAbstractAction.py`, `MQTT_GameExample_Player1.py`, `FUTURE_PLAN.md`, `CONTEXT_SGE_FOR_CHATBOT.md`
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur Refactor-SGModel-Method-Organization

### Septembre 2025 - Syst├¿me de sauvegarde/chargement des configurations Enhanced Grid Layout (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Impl├®mentation compl├¿te d'un syst├¿me de persistance des configurations Enhanced Grid Layout avec gestion des types de position, optimisations de performance, et interface utilisateur robuste
- **R├®sultats** : 
  - Cr├®ation de SGLayoutConfigManager pour gestion centralis├®e des configurations JSON
  - Impl├®mentation des dialogues SGLayoutConfigSaveDialog et SGLayoutConfigManagerDialog
  - Extension de SGLayoutOrderTableDialog pour gestion des types de position (absolute/mixed/layoutOrder)
  - Introduction de l'attribut _positionType explicite dans SGGameSpace avec m├®thodes de gestion d'├®tat
  - M├®thodes exportConfiguration/importConfiguration dans SGEnhancedGridLayout
  - API modeler compl├¿te (saveLayoutConfig, loadLayoutConfig, getAvailableLayoutConfigs)
  - Gestion automatique des transitions entre types de position (layoutOrder ÔåÆ mixed lors du drag)
  - Optimisations de performance avec cache gameSpaces_cache pour lookups O(1)
  - Filtrage des configurations par model_name pour isolation entre mod├¿les
  - Renommage absolute_position ÔåÆ manual_position pour coh├®rence s├®mantique
  - Nettoyage complet des prints debug et m├®thodes obsol├¿tes
  - Documentation mise ├á jour avec approche minimale (README_modeler.md, CONTEXT_SGE_FOR_CHATBOT.md)
- **Fichiers modifi├®s** : `SGLayoutConfigManager.py` (nouveau), `SGLayoutConfigSaveDialog.py` (nouveau), `SGLayoutConfigManagerDialog.py` (nouveau), `SGLayoutOrderTableDialog.py`, `SGEnhancedGridLayout.py`, `SGGameSpace.py`, `SGModel.py`, `README_modeler.md`, `CONTEXT_SGE_FOR_CHATBOT.md`
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur layout_export_import_for_release_sept_25

### Septembre 2025 - Int├®gration Enhanced Grid Layout pour les gameSpaces (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Int├®gration compl├¿te du syst├¿me Enhanced Grid Layout dans SGE avec architecture polymorphique, syst├¿me layoutOrder, et interface utilisateur
- **R├®sultats** : 
  - Cr├®ation de SGEnhancedGridLayout h├®ritant de SGAbstractLayout
  - Ajout de "enhanced_grid" comme option typeOfLayout dans SGModel
  - Impl├®mentation du syst├¿me layoutOrder avec validation globale et r├®organisation s├®quentielle
  - Cr├®ation de SGLayoutOrderTableDialog pour interface utilisateur de gestion
  - Refactoring polymorphique avec m├®thode applyLayout() dans tous les layouts
  - Support du positionnement manuel avec layoutOrder="manual_position"
  - Tooltips intelligents avec priorit├® SGEntity et affichage layoutOrder
  - Renommage syst├®matique pID ÔåÆ layoutOrder, EGL ÔåÆ Enhanced Grid Layout
  - Nettoyage complet des m├®thodes inutilis├®es et prints debug
  - Documentation mise ├á jour avec approche minimale (README_developer.md, README_modeler.md, FUTURE_PLAN.md, CONTEXT_SGE_FOR_CHATBOT.md)
- **Fichiers modifi├®s** : `SGEnhancedGridLayout.py` (nouveau), `SGLayoutOrderTableDialog.py` (nouveau), `SGAbstractLayout.py`, `SGVerticalLayout.py`, `SGHorizontalLayout.py`, `SGGridLayout.py`, `SGGameSpace.py`, `SGModel.py`, `ex_enhanced_grid_layout_1.py`, documentation compl├¿te
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur enhanced_gameSpaces_grid_layout_for_candidate_sept_2025

### Septembre 2025 - Fonctionnalit├® de zoom pour les grilles (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Impl├®mentation compl├¿te de la fonctionnalit├® de zoom avec molette de souris pour les grilles SGE
- **R├®sultats** : 
  - Ajout wheelEvent() dans SGGrid pour d├®tecter molette de souris
  - Impl├®mentation zoomIn()/zoomOut() avec gestion niveaux ind├®pendants
  - Strat├®gie de recr├®ation des AgentView pour maintenir positions pendant zoom
  - Correction calculs positionnement hexagonal (facteur 0.75 avec gap)
  - Gestion explicite timing Qt avec move() forc├® des cellules
  - Support grilles carr├®es et hexagonales avec agents
  - Nettoyage complet des prints de debug
  - Cr├®ation exemples organis├®s par complexit├® (ex_zoom_1.py ├á ex_zoom_3.py)
  - Mise ├á jour documentation compl├¿te (FUTURE_PLAN.md, README_developer.md, CONTEXT_SGE_FOR_CHATBOT.md)
- **Fichiers modifi├®s** : `SGGrid.py`, `SGCellView.py`, `SGAgentView.py`, `SGAgent.py`, `ex_zoom_1.py`, `ex_zoom_2.py`, `ex_zoom_3.py`, `FUTURE_PLAN.md`, `README_developer.md`, `CONTEXT_SGE_FOR_CHATBOT.md`
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur zoom_feature_for_candidate_sept_2025_v2

### 26/12/2024 - Refactoring drag & drop des gameSpaces (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Refactoring complet du syst├¿me de drag & drop des gameSpaces, passage de QDrag ├á mouvement direct de la souris, corrections SGControlPanel et SGGrid
- **R├®sultats** : 
  - Abandon complet du syst├¿me QDrag au profit d'un mouvement direct bas├® sur global mouse position
  - Impl├®mentation du comportement hotspot intuitif (point cliqu├® reste sous curseur)
  - Refactoring SGControlPanel pour utiliser constructeur __init__ standard
  - Correction SGControlPanel.mousePressEvent pour appeler super().mousePressEvent()
  - Mise ├á jour SGPlayer pour utiliser nouveau constructeur SGControlPanel
  - Correction SGGrid.mouseMoveEvent pour d├®l├®guer ├á super() quand isDraggable
  - Ajout orientation verticale/horizontale dans SGUserSelector
  - R├®duction hauteur SGUserSelector (padding r├®duit, min_height 25px)
  - Cr├®ation exemple syntax_examples pour d├®monstration orientation
- **Fichiers modifi├®s** : `SGGameSpace.py`, `SGControlPanel.py`, `SGPlayer.py`, `SGGrid.py`, `SGUserSelector.py`, `SGModel.py`, `ex_userSelector_orientation.py` (nouveau), `FUTURE_PLAN.md`
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur refactor/model-view-separation

### 26/12/2024 - Gestion de taille des gameSpaces + SGGameSpaceSizeManager (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Impl├®mentation d'un syst├¿me de gestion de taille adaptative pour les gameSpaces, cr├®ation de SGGameSpaceSizeManager, et corrections des probl├¿mes de sizing
- **R├®sultats** : 
  - Cr├®ation de `SGGameSpaceSizeManager` pour centraliser la logique de sizing
  - Int├®gration dans `SGGameSpace` avec m├®thodes utilitaires
  - Refactoring `SGTextBox` pour sizing dynamique bas├® sur `layout.sizeHint()`
  - Refactoring `SGEndGameRule` pour sizing adaptatif des conditions
  - Remplacement `QTextEdit` par `QLabel` dans `SGEndGameCondition` avec word wrapping dynamique
  - R├®duction hauteur `SGUserSelector` (50px ÔåÆ 25px + padding r├®duit)
  - Am├®lioration factory method `newTextBox` avec param├¿tres complets
  - Respect des tailles manuelles (`sizeX`/`sizeY`) avec priorit├® sur sizing automatique
  - Correction d├®bordement widgets internes dans `SGTextBox`
  - ├ëlimination des tailles disproportionn├®es dans `SGEndGameCondition`
- **Fichiers modifi├®s** : `SGGameSpaceSizeManager.py` (nouveau), `SGGameSpace.py`, `SGTextBox.py`, `SGEndGameRule.py`, `SGEndGameCondition.py`, `SGUserSelector.py`, `SGModel.py`, `FUTURE_PLAN.md`
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur refactor/model-view-separation

### 26/12/2024 - Refactoring Model-View + am├®liorations m├®thodes de d├®placement (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Refactoring complet de l'architecture Model-View, am├®lioration des m├®thodes de d├®placement, cr├®ation d'exemples, et mise ├á jour de la documentation
- **R├®sultats** : 
  - Architecture Model-View refactoris├®e avec centralisation des m├®thodes legacy UI
  - M├®thodes de d├®placement am├®lior├®es (moveTo vs moveAgent, numberOfMovement)
  - Correction des patterns hexagonal selon r├®f├®rence Even-r offset
  - Cr├®ation d'exemples complets : ex_move_1.py, ex_move_2.py, ex_move_3.py
  - Ajout de m├®thodes utilitaires dans SGExtensions.py
  - Documentation PowerShell vs Bash dans CONTEXT_SGE_FOR_CHATBOT.md
  - Mise ├á jour compl├¿te de la documentation (README_developer.md, README_modeler.md)
- **Fichiers modifi├®s** : SGEntity.py, SGAgent.py, SGCell.py, SGExtensions.py, SGModelAction.py, SGActivate.py, SGEntityDef.py, examples/, tests/, documentation/
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur refactor/model-view-separation

### 26/12/2024 - Architecture Model-View (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Impl├®mentation compl├¿te de l'architecture Model-View
- **R├®sultats** : 
  - Architecture Model-View compl├¿tement impl├®ment├®e
  - S├®paration claire entre SGAgent/SGAgentView et SGCell/SGCellView
  - Renommage SGCellModel ÔåÆ SGCell pour coh├®rence
  - API transparente pour modelers (pas de changement n├®cessaire)
  - Documentation compl├¿te dans README_developer.md
- **Fichiers modifi├®s** : 15+ fichiers principaux
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur refactor/model-view-separation

### 25/08/2025 - Refactoring Admin-to-super-player (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Transformation compl├¿te du syst├¿me Admin
- **R├®sultats** : 
  - Admin transform├® en super player
  - SGLegend et SGControlPanel s├®par├®s
  - API ergonomique am├®lior├®e
  - Conventions document├®es
- **Fichiers modifi├®s** : 15+ fichiers principaux
- **Dur├®e** : Session compl├¿te de d├®veloppement

### 25/08/2025 - R├®solution screeninfo et cr├®ation exemple
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : R├®solution du probl├¿me d'import screeninfo et cr├®ation d'un exemple pour defaultActionSelected
- **R├®sultats** : 
  - Probl├¿me screeninfo r├®solu
  - Environnement de d├®veloppement simplifi├®
  - Nouvel exemple cr├®├® : ex_defaultActionSelected_for_controlPanel.py
- **Fichiers modifi├®s** : 
  - pyproject.toml
  - examples/syntax_examples/ex_defaultActionSelected_for_controlPanel.py (nouveau)

### 25/08/2025 - Am├®lioration API d├®l├®gation et tests pytest
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Am├®lioration des m├®thodes de d├®l├®gation et cr├®ation de tests pour la conversion automatique des noms de joueurs
- **R├®sultats** : 
  - API de d├®l├®gation compl├®t├®e avec tous les param├¿tres
  - Conversion automatique des noms de joueurs en instances ├®tendue
  - Tests pytest complets cr├®├®s et valid├®s
  - Configuration pytest.ini pour l'environnement de test
- **Fichiers modifi├®s** : 
  - mainClasses/SGModel.py (d├®l├®gations compl├®t├®es)
  - mainClasses/SGTimeManager.py (conversion nomsÔåÆinstances)
  - tests/test_player_names_in_phases.py (nouveau)
  - pytest.ini (nouveau)

### 26/12/2024 - Syst├¿me de g├®n├®ration de catalogue de m├®thodes (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Impl├®mentation compl├¿te d'un syst├¿me de g├®n├®ration automatique de catalogue de m├®thodes SGE avec extraction, cat├®gorisation, et g├®n├®ration de documentation
- **R├®sultats** : 
  - Cr├®ation de SGMethodsCatalog.py avec extraction automatique des m├®thodes
  - Gestion de l'h├®ritage r├®cursif (SGCell ÔåÆ SGEntity ÔåÆ AttributeAndValueFunctionalities)
  - Syst├¿me de cat├®gorisation avec tags @CATEGORY: explicites
  - G├®n├®ration de documentation JSON, HTML et snippets VS Code
  - M├®thodes d'identification et de tagage automatique des m├®thodes ambigu├½s
  - Am├®lioration extraction des param├¿tres et retours depuis docstrings
  - Extension palette couleurs Qt dans SGExtensions.py
  - Correction probl├¿mes de couleurs et snippets VS Code
  - Documentation compl├¿te avec exemples d'utilisation
  - Tests valid├®s avec g├®n├®ration de catalogues complets
- **Fichiers modifi├®s** : SGMethodsCatalog.py (nouveau), sge_methods_catalog.json, sge_methods_catalog.html, sge_methods_snippets.json, AttributeAndValueFunctionalities.py, SGEntityType.py, SGAgent.py, SGCell.py, SGEntityView.py, SGExtensions.py, ex_colors.py, documentation compl├¿te
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur main

### 26/12/2024 - Syst├¿me d'export d'ex├®cutables SGE (MAJOR)
- **Ordinateur** : Windows 10 (nbecu)
- **Sujet principal** : Cr├®ation d'un syst├¿me complet pour exporter des mod├¿les SGE en ex├®cutables Windows autonomes avec PyInstaller
- **R├®sultats** : 
  - Cr├®ation de la classe SGExeBuilder.py avec 65 d├®pendances SGE incluses
  - G├®n├®ration automatique du fichier .spec avec template PyInstaller
  - Inclusion de toutes les ressources SGE (mainClasses, icon, images)
  - Guide complet guide-export-exe.md avec exemples et d├®pannage
  - Support des options personnalis├®es (nom, ic├┤ne, ressources)
  - R├®solution des modules manquants (logging.config, PyQt5.QtSvg, screeninfo, matplotlib.backends, pandas)
  - Test valid├® avec morpion_game.py ÔåÆ MorpionGame.exe (143.7 MB)
  - Ex├®cutable fonctionnel et autonome sur Windows
  - Syst├¿me pr├¬t pour export de tous les mod├¿les SGE
- **Fichiers modifi├®s** : guide-export-exe.md (nouveau), mainClasses/SGExeBuilder.py (nouveau), morpion_game.spec (g├®n├®r├®), dist/MorpionGame.exe (g├®n├®r├®)
- **Dur├®e** : Session compl├¿te de d├®veloppement
- **Commits** : Multiple commits avec push sur main

---

## Notes techniques

### Modifications importantes
- D├®cembre 2024 : Refactoring complet SGModel.py selon conventions SGE (organisation m├®thodes MODELER et DEVELOPER)
- D├®cembre 2024 : Extraction MQTT dans SGMQTTManager.py avec s├®paration configuration/lancement
- D├®cembre 2024 : Organisation m├®thodes developer en sous-sections par responsabilit├® (INITIALIZATION, UI MANAGEMENT, ENTITY MANAGEMENT, LAYOUT MANAGEMENT, GAME FLOW MANAGEMENT, UTILITY)
- D├®cembre 2024 : Ajout param├¿tre optionnel broker_host pour modelers (localhost par d├®faut, online possible)
- D├®cembre 2024 : Correction API paho-mqtt avec CallbackAPIVersion.VERSION1
- D├®cembre 2024 : Mise ├á jour toutes r├®f├®rences MQTT vers SGMQTTManager
- D├®cembre 2024 : Ajout m├®thodes placeholder pour visibilit├® IDE outline
- D├®cembre 2024 : Documentation mise ├á jour (FUTURE_PLAN.md, CONTEXT_SGE_FOR_CHATBOT.md)
- Septembre 2025 : Syst├¿me de sauvegarde/chargement des configurations Enhanced Grid Layout complet (SGLayoutConfigManager.py, SGLayoutConfigSaveDialog.py, SGLayoutConfigManagerDialog.py)
- Septembre 2025 : Attribut _positionType explicite dans SGGameSpace avec m├®thodes de gestion d'├®tat (setToAbsolute, setToLayoutOrder, setToMixed)
- Septembre 2025 : Optimisations de performance avec cache gameSpaces_cache pour lookups O(1) dans SGLayoutOrderTableDialog
- Septembre 2025 : Renommage absolute_position ÔåÆ manual_position pour coh├®rence s├®mantique dans JSON
- Septembre 2025 : Filtrage des configurations par model_name pour isolation entre mod├¿les
- Septembre 2025 : Gestion automatique des transitions entre types de position (layoutOrder ÔåÆ mixed lors du drag)
- Septembre 2025 : API modeler compl├¿te (saveLayoutConfig, loadLayoutConfig, getAvailableLayoutConfigs)
- Septembre 2025 : Extension SGLayoutOrderTableDialog pour gestion des types de position
- Septembre 2025 : M├®thodes exportConfiguration/importConfiguration dans SGEnhancedGridLayout
- Septembre 2025 : Nettoyage complet des prints debug et m├®thodes obsol├¿tes
- Septembre 2025 : Documentation mise ├á jour avec approche minimale (README_modeler.md, CONTEXT_SGE_FOR_CHATBOT.md)
- Septembre 2025 : Int├®gration Enhanced Grid Layout compl├¿te (SGEnhancedGridLayout.py, SGLayoutOrderTableDialog.py, polymorphisme layouts)
- Septembre 2025 : Syst├¿me layoutOrder avec validation globale et r├®organisation s├®quentielle
- Septembre 2025 : Support positionnement manuel avec layoutOrder="manual_position"
- Septembre 2025 : Renommage syst├®matique pID ÔåÆ layoutOrder, EGL ÔåÆ Enhanced Grid Layout
- Septembre 2025 : Refactoring polymorphique avec m├®thode applyLayout() dans tous les layouts
- Septembre 2025 : Interface utilisateur compl├¿te avec tableau ├®ditable et menu Settings
- Septembre 2025 : Tooltips intelligents avec priorit├® SGEntity et affichage layoutOrder
- Septembre 2025 : Documentation mise ├á jour avec approche minimale (README_developer.md, README_modeler.md, FUTURE_PLAN.md, CONTEXT_SGE_FOR_CHATBOT.md)
- Septembre 2025 : Fonctionnalit├® de zoom compl├¿te (SGGrid.py, SGCellView.py, SGAgentView.py, SGAgent.py, ex_zoom_1.py ├á ex_zoom_3.py)
- Septembre 2025 : Correction calculs positionnement hexagonal (facteur 0.75 avec gap)
- Septembre 2025 : Strat├®gie de recr├®ation des AgentView pour zoom
- Septembre 2025 : Nettoyage complet des prints de debug
- Septembre 2025 : Documentation mise ├á jour (FUTURE_PLAN.md, README_developer.md, CONTEXT_SGE_FOR_CHATBOT.md)
- 26/12/2024 : Refactoring drag & drop des gameSpaces (SGGameSpace.py, SGControlPanel.py, SGPlayer.py, SGGrid.py, SGUserSelector.py, SGModel.py, ex_userSelector_orientation.py)
- 26/12/2024 : Gestion de taille des gameSpaces + SGGameSpaceSizeManager (SGGameSpaceSizeManager.py nouveau, SGGameSpace.py, SGTextBox.py, SGEndGameRule.py, SGEndGameCondition.py, SGUserSelector.py, SGModel.py)
- 26/12/2024 : Correction bugs hexagonal + am├®liorations API (SGCell.py, SGAgent.py, SGEntityDef.py, tests/)
- 26/12/2024 : Protection race conditions Qt (SGAgentView.py)
- 26/12/2024 : Tests voisinage hexagonal et carr├® complets (tests/)
- 26/12/2024 : Documentation README_modeler.md mise ├á jour
- 26/12/2024 : Architecture Model-View compl├¿tement impl├®ment├®e (15+ fichiers)
- 26/12/2024 : Renommage SGCellModel ÔåÆ SGCell pour coh├®rence nomenclature
- 26/12/2024 : Documentation README_developer.md mise ├á jour avec section Model-View
- 26/12/2024 : Tests valid├®s avec exStep3_1_1.py, ex_move.py, exStep8.py
- 25/08/2025 : Refactoring majeur Admin-to-super-player (15+ fichiers)
- 25/08/2025 : S├®paration SGLegend/SGControlPanel
- 25/08/2025 : Ajout de screeninfo dans pyproject.toml
- 25/08/2025 : Suppression de requirements.txt
- 25/08/2025 : Cr├®ation de l'exemple ex_defaultActionSelected_for_controlPanel.py
- 25/08/2025 : Am├®lioration API d├®l├®gation (SGModel.py, SGTimeManager.py)
- 25/08/2025 : Cr├®ation tests pytest (test_player_names_in_phases.py)
- 25/08/2025 : Configuration pytest.ini
- 26/12/2024 : Syst├¿me de g├®n├®ration de catalogue de m├®thodes (SGMethodsCatalog.py, sge_methods_catalog.json, sge_methods_catalog.html, sge_methods_snippets.json)
- 26/12/2024 : Gestion de l'h├®ritage r├®cursif et cat├®gorisation avec tags @CATEGORY
- 26/12/2024 : Extension palette couleurs Qt (SGExtensions.py, ex_colors.py)
- 26/12/2024 : Documentation compl├¿te (README_developer.md, README_modeler.md, CONTEXT_SGE_FOR_CHATBOT.md)
- 26/12/2024 : Am├®lioration interface HTML du catalogue de m├®thodes (filtrage hi├®rarchique, cartes d├®pliables, boutons de copie)
- 26/12/2024 : Syst├¿me d'export d'ex├®cutables SGE (guide-export-exe.md, mainClasses/SGExeBuilder.py, dist/MorpionGame.exe)
- 26/12/2024 : Classe SGExeBuilder avec 65 d├®pendances SGE incluses et g├®n├®ration automatique .spec
- 26/12/2024 : R├®solution modules manquants PyInstaller (logging.config, PyQt5.QtSvg, screeninfo, matplotlib.backends, pandas)
- 26/12/2024 : Guide complet d'export avec exemples et d├®pannage

### D├®couvertes architecturales
- D├®cembre 2024 : L'organisation des m├®thodes selon conventions SGE am├®liore significativement la maintenabilit├® et la lisibilit├® du code
- D├®cembre 2024 : L'extraction MQTT dans une classe d├®di├®e respecte le principe de responsabilit├® unique et facilite la maintenance
- D├®cembre 2024 : Les m├®thodes placeholder am├®liorent la visibilit├® des sections dans l'outline de l'IDE
- D├®cembre 2024 : La s├®paration configuration/lancement MQTT offre plus de flexibilit├® aux modelers
- D├®cembre 2024 : Le param├¿tre broker_host optionnel permet l'utilisation de brokers locaux ou en ligne
- D├®cembre 2024 : L'API paho-mqtt n├®cessite CallbackAPIVersion.VERSION1 pour compatibilit├®
- D├®cembre 2024 : La documentation doit ├¬tre mise ├á jour simultan├®ment avec le code
- Septembre 2025 : Le syst├¿me de persistance des configurations Enhanced Grid Layout n├®cessite une gestion explicite des types de position avec attribut _positionType
- Septembre 2025 : Les optimisations de performance avec cache gameSpaces_cache am├®liorent significativement les performances des interfaces complexes
- Septembre 2025 : Le renommage s├®mantique (absolute_position ÔåÆ manual_position) am├®liore la coh├®rence et la compr├®hensibilit├® du code
- Septembre 2025 : Le filtrage des configurations par model_name est essentiel pour l'isolation entre mod├¿les
- Septembre 2025 : La gestion automatique des transitions entre types de position (layoutOrder ÔåÆ mixed) am├®liore l'exp├®rience utilisateur
- Septembre 2025 : L'API modeler intuitive (saveLayoutConfig, loadLayoutConfig, getAvailableLayoutConfigs) facilite l'adoption
- Septembre 2025 : L'architecture polymorphique avec m├®thode applyLayout() am├®liore significativement la maintenabilit├® et l'extensibilit├® des layouts
- Septembre 2025 : Le syst├¿me layoutOrder avec validation globale et r├®organisation s├®quentielle offre un contr├┤le utilisateur robuste et intuitif
- Septembre 2025 : Le support du positionnement manuel avec layoutOrder="manual_position" permet une s├®paration claire entre automatique et manuel
- Septembre 2025 : Le renommage syst├®matique des termes techniques (pID ÔåÆ layoutOrder, EGL ÔåÆ Enhanced Grid Layout) am├®liore la compr├®hensibilit├® du code
- Septembre 2025 : L'interface utilisateur avec tableau ├®ditable et menu Settings offre une exp├®rience utilisateur intuitive
- Septembre 2025 : Les tooltips intelligents avec priorit├® SGEntity et affichage layoutOrder am├®liorent l'exp├®rience utilisateur
- Septembre 2025 : Le nettoyage complet des m├®thodes inutilis├®es et prints debug est essentiel pour la production
- Septembre 2025 : La documentation avec approche minimale est plus efficace que les ajouts d├®taill├®s
- Septembre 2025 : La strat├®gie de recr├®ation des AgentView est n├®cessaire pour maintenir le positionnement correct pendant le zoom
- Septembre 2025 : Le timing Qt n├®cessite un d├®placement forc├® des cellules avec move() avant la recr├®ation des agents
- Septembre 2025 : Les calculs hexagonaux n├®cessitent d'inclure le gap dans le facteur de calcul vertical (0.75)
- Septembre 2025 : L'organisation des exemples par complexit├® am├®liore l'exp├®rience utilisateur
- Septembre 2025 : Le nettoyage des prints de debug est essentiel pour la production
- Septembre 2025 : La documentation doit ├¬tre mise ├á jour simultan├®ment avec le code
- 26/12/2024 : Le syst├¿me QDrag est inadapt├® pour le drag & drop intuitif des gameSpaces, le mouvement direct bas├® sur global mouse position est plus efficace
- 26/12/2024 : Le comportement hotspot intuitif (point cliqu├® reste sous curseur) n├®cessite un calcul pr├®cis avec drag_start_position
- 26/12/2024 : SGControlPanel n├®cessite un refactoring vers constructeur __init__ standard pour compatibilit├® drag & drop
- 26/12/2024 : SGGrid.mouseMoveEvent doit d├®l├®guer ├á super() quand isDraggable pour utiliser le nouveau syst├¿me
- 26/12/2024 : SGUserSelector b├®n├®ficie d'une orientation verticale/horizontale avec sizing adaptatif
- 26/12/2024 : Le syst├¿me de sizing adaptatif n├®cessite une classe d├®di├®e `SGGameSpaceSizeManager` pour centraliser la logique
- 26/12/2024 : L'utilisation de `layout.sizeHint()` est plus fiable que le calcul manuel pour le sizing automatique
- 26/12/2024 : Le remplacement de `QTextEdit` par `QLabel` am├®liore significativement les performances et le sizing
- 26/12/2024 : La priorit├® des tailles manuelles sur sizing automatique offre la flexibilit├® n├®cessaire aux modelers
- 26/12/2024 : Le word wrapping dynamique bas├® sur la longueur du texte optimise l'affichage
- 26/12/2024 : Les patterns de voisinage hexagonal "Pointy-top hex grid with even-r offset" n├®cessitent des corrections sp├®cifiques
- 26/12/2024 : La standardisation des IDs num├®riques ├®limine les incoh├®rences entre m├®thodes
- 26/12/2024 : L'API moveAgent unifi├®e avec `target` am├®liore significativement l'ergonomie
- 26/12/2024 : L'auto-d├®tection de m├®thode bas├®e sur le type de `target` simplifie l'API
- 26/12/2024 : La protection `try/except RuntimeError` est essentielle pour les op├®rations Qt concurrentes
- 26/12/2024 : Les tests de voisinage hexagonal/carr├® r├®v├¿lent des patterns g├®om├®triques complexes
- 26/12/2024 : L'architecture Model-View permet un d├®placement fluide des agents sans perte d'├®tat
- 26/12/2024 : La nomenclature coh├®rente (SGAgent, SGCell) am├®liore l'intuitivit├® de l'API
- 26/12/2024 : Le factory pattern est essentiel pour la cr├®ation coh├®rente des paires Model-View
- 26/12/2024 : La gestion robuste du cycle de vie des vues Qt (show, update, repaint) est cruciale
- 26/12/2024 : L'API transparente pour modelers est possible gr├óce ├á la d├®l├®gation automatique
- 25/08/2025 : Les attributs de type `is*` permettent une s├®paration claire des responsabilit├®s
- 25/08/2025 : L'API ergonomique am├®liore significativement l'exp├®rience des modelers
- 25/08/2025 : La s├®paration Model-View est n├®cessaire pour le d├®placement d'agents
- 25/08/2025 : L'utilisation de pyproject.toml seul est plus simple que requirements.txt + pyproject.toml
- 25/08/2025 : La conversion automatique des noms de joueurs am├®liore l'ergonomie de l'API
- 25/08/2025 : Les tests pytest standard facilitent la maintenance et la validation
- 26/12/2024 : Le syst├¿me de g├®n├®ration automatique de catalogue de m├®thodes am├®liore significativement la documentation et la d├®couverte des m├®thodes
- 26/12/2024 : La gestion de l'h├®ritage r├®cursif est essentielle pour un catalogue complet des m├®thodes disponibles
- 26/12/2024 : Les tags @CATEGORY: permettent une cat├®gorisation pr├®cise des m├®thodes ambigu├½s
- 26/12/2024 : L'extension de la palette couleurs Qt offre plus de flexibilit├® aux modelers
- 26/12/2024 : La g├®n├®ration de snippets VS Code am├®liore l'exp├®rience de d├®veloppement
- 26/12/2024 : La documentation HTML interactive facilite la navigation et la d├®couverte des m├®thodes
- 26/12/2024 : L'interface HTML avec filtrage hi├®rarchique et boutons de copie am├®liore significativement l'exp├®rience des modelers
- 26/12/2024 : Le syst├¿me d'export d'ex├®cutables SGE n├®cessite une classe d├®di├®e SGExeBuilder pour centraliser la logique PyInstaller
- 26/12/2024 : L'inclusion de 65 d├®pendances SGE dans PyInstaller est essentielle pour des ex├®cutables fonctionnels
- 26/12/2024 : La g├®n├®ration automatique du fichier .spec avec template am├®liore la maintenabilit├® et la coh├®rence
- 26/12/2024 : Le guide complet d'export avec exemples et d├®pannage facilite l'adoption par les utilisateurs
- 26/12/2024 : La r├®solution des modules manquants PyInstaller (logging.config, PyQt5.QtSvg, screeninfo, matplotlib.backends, pandas) est critique
- 26/12/2024 : L'ex├®cutable autonome de 143.7 MB est normal et inclut toutes les d├®pendances Python et SGE

### Questions en suspens
- Comment optimiser la performance du syst├¿me de persistance pour de tr├¿s grandes configurations ?
- Faut-il ├®tendre le syst├¿me de sauvegarde/chargement ├á d'autres types de layouts SGE ?
- Comment g├®rer la migration des configurations existantes vers le nouveau syst├¿me ?
- Faut-il cr├®er d'autres exemples pour les nouvelles fonctionnalit├®s de persistance ?
- Comment optimiser la performance du cache gameSpaces_cache pour de gros volumes de gameSpaces ?
- Faut-il impl├®menter des raccourcis clavier pour la gestion des configurations ?
- Comment g├®rer les configurations avec des gameSpaces tr├¿s complexes (multiples couches) ?
- Faut-il ajouter des indicateurs visuels du type de position des gameSpaces ?
- Comment optimiser la performance du zoom pour de tr├¿s grandes grilles ?
- Faut-il ├®tendre le syst├¿me de zoom ├á d'autres types de widgets SGE ?
- Comment g├®rer la migration des grilles existantes vers le nouveau syst├¿me de zoom ?
- Faut-il cr├®er d'autres exemples pour les nouvelles fonctionnalit├®s de zoom ?
- Comment optimiser la strat├®gie de recr├®ation des AgentView pour de gros volumes d'agents ?
- Faut-il impl├®menter des raccourcis clavier pour le zoom ?
- Comment g├®rer le zoom avec des grilles tr├¿s complexes (multiples couches) ?
- Faut-il ajouter des indicateurs visuels du niveau de zoom ?
- Comment optimiser la performance du drag & drop direct pour de gros volumes de gameSpaces ?
- Faut-il ├®tendre le syst├¿me de drag & drop ├á d'autres types de widgets SGE ?
- Comment g├®rer la migration des gameSpaces existants vers le nouveau syst├¿me de drag & drop ?
- Faut-il cr├®er d'autres exemples pour les nouvelles fonctionnalit├®s de drag & drop ?
- Comment optimiser la performance du sizing adaptatif avec SGGameSpaceSizeManager ?
- Faut-il ├®tendre SGGameSpaceSizeManager ├á d'autres types de widgets ?
- Comment g├®rer la migration des gameSpaces existants vers le nouveau syst├¿me de sizing ?
- Faut-il cr├®er d'autres exemples pour les nouvelles fonctionnalit├®s de sizing ?
- Comment optimiser la performance du d├®placement d'agents avec l'architecture Model-View ?
- Faut-il cr├®er d'autres exemples pour les nouvelles fonctionnalit├®s Model-View ?
- Comment g├®rer la migration des mod├¿les existants vers la nouvelle architecture ?
- Faut-il ├®tendre l'architecture Model-View ├á d'autres entit├®s SGE ?
- Comment am├®liorer la d├®tection des tests pytest dans Cursor/IDE ?
- Faut-il ├®tendre la conversion automatique des noms ├á d'autres parties de l'API ?
- Comment optimiser la performance du syst├¿me de g├®n├®ration de catalogue pour de tr├¿s grandes codebases ?
- Faut-il ├®tendre le syst├¿me de g├®n├®ration de catalogue ├á d'autres types de documentation ?
- Comment g├®rer la migration des m├®thodes existantes vers le nouveau syst├¿me de tags @CATEGORY ?
- Faut-il cr├®er d'autres exemples pour les nouvelles fonctionnalit├®s de g├®n├®ration de catalogue ?
- Comment optimiser la performance de l'extraction des m├®thodes pour de gros volumes de code ?
- Faut-il impl├®menter des raccourcis clavier pour la g├®n├®ration de catalogue ?
- Comment g├®rer la g├®n├®ration de catalogue avec des m├®thodes tr├¿s complexes (multiples param├¿tres) ?
- Faut-il ajouter des indicateurs visuels du statut de g├®n├®ration du catalogue ?
- Comment optimiser la taille des ex├®cutables SGE pour r├®duire l'espace disque ?
- Faut-il ├®tendre le syst├¿me d'export ├á d'autres plateformes (Linux, macOS) ?
- Comment g├®rer la migration des mod├¿les existants vers le nouveau syst├¿me d'export ?
- Faut-il cr├®er d'autres exemples pour les nouvelles fonctionnalit├®s d'export ?
- Comment optimiser la performance de la g├®n├®ration d'ex├®cutables pour de gros mod├¿les ?
- Faut-il impl├®menter des raccourcis clavier pour l'export d'ex├®cutables ?
- Comment g├®rer l'export avec des mod├¿les tr├¿s complexes (multiples d├®pendances) ?
- Faut-il ajouter des indicateurs visuels du statut de g├®n├®ration d'ex├®cutable ?

---

## Instructions pour la mise ├á jour

### Avant de changer d'ordinateur :
1. **Commitez** vos changements sur GitHub
2. **Mettez ├á jour** ce fichier avec l'├®tat actuel
3. **Notez** les probl├¿mes non r├®solus
4. **Listez** les prochaines ├®tapes

### Sur le nouvel ordinateur :
1. **Pull** les derniers changements
2. **Lisez** ce fichier pour reprendre le contexte
3. **Cr├®ez** un nouveau chat avec le contexte
4. **Continuez** le travail

---

## Template pour ajouter une entr├®e

### Travail en cours
```
### [Date] - [Fonctionnalit├®]
- **Statut** : En cours
- **Description** : [Description]
- **Fichiers concern├®s** : [Fichiers]
- **Probl├¿mes** : [Probl├¿mes]
- **Solutions test├®es** : [Solutions]
```

### Probl├¿me r├®solu
```
### [Date] - [Probl├¿me]
- **Description** : [Description]
- **Solution** : [Solution]
- **Fichiers modifi├®s** : [Fichiers]
- **Chat utilis├®** : [Chat]
```

### D├®cision importante
```
### [Date] - [D├®cision]
- **Contexte** : [Contexte]
- **D├®cision prise** : [D├®cision]
- **Impact** : [Impact]
```
