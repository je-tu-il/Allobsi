# 🚀 Allobsi — Hub & Compatibilité des Cours pour Obsidian

**Allobsi** est votre boîte à outils dédiée pour rassembler, rendre immédiatement lisibles et interconnecter l'ensemble de vos cours et documents de `E:\Documents` dans votre coffre **Obsidian** (`E:\Documents\Obsidian`).

---

## ✨ Ce qui a été mis en place et rendu compatible

### 1. 🧩 Modules & Plugins Obsidian installés directement
Quatre plugins majeurs ont été téléchargés, installés et activés dans votre installation Obsidian (`.obsidian/plugins`) :

- **Code Files (Monaco Editor)** : Permet d'ouvrir, lire, colorer syntaxiquement et éditer vos fichiers de code source (`.java`, `.php`, `.sql`, `.py`, `.puml`, `.json`, `.xml`, `.css`, `.js`, etc.) directement dans des onglets Obsidian sans quitter l'application.
- **Dataview** : Moteur de requêtes pour générer automatiquement des tables et listes dynamiques de cours, TDs et fichiers.
- **PlantUML** : Rendu visuel immédiat de vos diagrammes UML (`.puml`) et blocs de code `@startuml ... @enduml`.
- **PDF++** : Lecteur PDF avancé permettant la lecture intégrée, le surlignage, les annotations et les liens profonds vers les pages de vos TDs/TPs.

### 2. 📁 Liaison automatique sans duplication (Directory Junctions)
Tous vos dossiers de cours de `E:\Documents` sont directement liés dans votre coffre Obsidian via des jonctions NTFS :
- `DevWeb` <-> `E:\Documents\DevWeb`
- `SQL` <-> `E:\Documents\SQL`
- `QDev` <-> `E:\Documents\QDev`
- `Algo` <-> `E:\Documents\Algo`
- `Livre` <-> `E:\Documents\Livre`
- `Proj` <-> `E:\Documents\Proj`
- `ScolairInstall` <-> `E:\Documents\ScolairInstall`
- `Communication` & `Cryptographie` (déjà présents dans le coffre)

> **Avantage :** Aucune copie redondante. Toute modification apportée dans vos éditeurs ou IDEs (IntelliJ, VS Code, PHP) est répercutée en direct dans Obsidian, et inversement.

### 3. 🧹 Masquage des fichiers parasites (Noise Filter)
La configuration Obsidian (`app.json`) exclut désormais automatiquement :
- Les fichiers binaires compilés : `*.class`, `*.jar`, `*.dumpstream`
- Les dossiers de build : `target/`, `node_modules/`, `.git/`, `.idea/`
- Les fichiers système : `.DS_Store`
Votre navigation reste ultra rapide, propre et claire.

### 4. 📑 Fiches Compagnons et Hubs de Révision
- **00 - Accueil Allobsi.md** : Tableau de bord principal à la racine du coffre avec accès direct à chaque matière.
- **00 - Hub [Matière].md** : Pour chaque cours (DevWeb, SQL, QDev...), une page d'accueil avec :
  - La liste des PDFs et TDs avec statut de révision.
  - La liste des codes sources.
  - Un aide-mémoire (cheat sheet) synthétique des concepts clés (PHP POO, SQL Jointures/JDBC, JUnit 4/5...).
- **_Fiches/[Nom] - Fiche.md** : Chaque PDF dispose d'une fiche dédiée avec le document PDF incrusté (`![[...]]`), une checklist d'objectifs, et un espace de prise de notes.

---

## 🛠️ Utilisation de l'outil `allobsi`

Vous pouvez relancer l'outil à tout moment dès que vous ajoutez de nouveaux cours ou PDFs :

### Via le raccourci Windows :
Double-cliquez simplement sur **`allobsi.bat`**.

### Via le terminal :
```powershell
cd E:\Reste\PROJET_PERSO\Allobsi
python allobsi.py all       # Exécute la détection, liaison et génération complète
python allobsi.py status    # Affiche un rapport complet de vos cours et modules
python allobsi.py plugins   # Réinstalle ou met à jour les modules Obsidian
python allobsi.py generate  # Régénère uniquement les hubs et fiches
```
