#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Allobsi - Outil d'unification et de compatibilité des cours pour Obsidian
========================================================================
Conçu spécialement pour centraliser, rendre lisible et organiser tous les cours
(PDFs, Code Java/PHP/SQL/Python, Schémas PlantUML, Markdown) dans Obsidian.
"""

import os
import sys
import json
import re
import ssl
import subprocess
import urllib.request
from pathlib import Path

# Configure utf-8 encoding for Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Paths configuration - supporte variables d'environnement et arguments CLI
def _resolve_paths():
    vault = Path(os.environ.get("OBSIDIAN_VAULT") or (r"E:\Documents\Obsidian" if Path(r"E:\Documents\Obsidian").exists() else Path.cwd() / "Obsidian_Vault"))
    docs = Path(os.environ.get("COURSES_PATH") or (r"E:\Documents" if Path(r"E:\Documents").exists() else Path.cwd()))
    return vault, docs

VAULT_PATH, DOCS_PATH = _resolve_paths()
OBSIDIAN_SETTINGS_PATH = VAULT_PATH / ".obsidian"
PLUGINS_PATH = OBSIDIAN_SETTINGS_PATH / "plugins"

# Recognized extensions
CODE_EXTENSIONS = [
    "java", "php", "sql", "py", "json", "xml", "css", "js", "ts",
    "html", "puml", "txt", "lst", "sh", "yml", "yaml", "ini", "properties"
]

COURSE_FOLDERS = [
    "Algo", "DevWeb", "Livre", "Proj", "QDev", "ScolairInstall", "SQL"
]

IGNORE_PATTERNS = [
    "**/target/**",
    "**/*.class",
    "**/*.jar",
    "**/.git/**",
    "**/*.dumpstream",
    "**/.DS_Store",
    "**/node_modules/**",
    "**/.idea/**",
    "**/*.suo",
    "**/*.user"
]

PLUGINS_TO_INSTALL = {
    "code-files": {
        "name": "Code Files (Monaco Editor)",
        "api": "https://api.github.com/repos/lukasbach/obsidian-code-files/releases/latest",
        "description": "Permet de lire et modifier Java, PHP, SQL, Python, etc. directement dans Obsidian"
    },
    "dataview": {
        "name": "Dataview",
        "api": "https://api.github.com/repos/blacksmithgu/obsidian-dataview/releases/latest",
        "description": "Génère des tableaux et listes dynamiques automatiques de tous les cours et TDs"
    },
    "obsidian-plantuml": {
        "name": "PlantUML",
        "api": "https://api.github.com/repos/joethei/obsidian-plantuml/releases/latest",
        "description": "Affiche et édite les diagrammes UML (.puml)"
    },
    "pdf-plus": {
        "name": "PDF++",
        "api": "https://api.github.com/repos/ryotaushio/obsidian-pdf-plus/releases/latest",
        "description": "Lecteur PDF enrichi, surlignages, annotations et liens précis vers les pages"
    }
}


def log(msg, level="INFO"):
    colors = {
        "INFO": "\033[94m[*]\033[0m",
        "SUCCESS": "\033[92m[✓]\033[0m",
        "WARNING": "\033[93m[!]\033[0m",
        "ERROR": "\033[91m[✗]\033[0m"
    }
    prefix = colors.get(level, "[*]")
    print(f"{prefix} {msg}")


def install_plugins():
    """Télécharge, installe et configure les plugins communautaires Obsidian nécessaires."""
    log("Vérification et installation des plugins Obsidian...", "INFO")
    PLUGINS_PATH.mkdir(parents=True, exist_ok=True)
    ctx = ssl.create_default_context()

    # 1. Installer chaque plugin
    for pid, meta in PLUGINS_TO_INSTALL.items():
        plugin_dir = PLUGINS_PATH / pid
        plugin_dir.mkdir(parents=True, exist_ok=True)
        manifest_file = plugin_dir / "manifest.json"

        if manifest_file.exists():
            log(f"Plugin '{meta['name']}' déjà présent.", "SUCCESS")
        else:
            log(f"Téléchargement du plugin '{meta['name']}' ({pid})...", "INFO")
            try:
                req = urllib.request.Request(meta["api"], headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, context=ctx) as resp:
                    release_data = json.loads(resp.read().decode("utf-8"))
                    assets = {a["name"]: a["browser_download_url"] for a in release_data.get("assets", [])}

                    for fname in ["main.js", "manifest.json", "styles.css"]:
                        if fname in assets:
                            dest = plugin_dir / fname
                            dl_req = urllib.request.Request(assets[fname], headers={"User-Agent": "Mozilla/5.0"})
                            with urllib.request.urlopen(dl_req, context=ctx) as dl_resp:
                                dest.write_bytes(dl_resp.read())
                    log(f"Plugin '{meta['name']}' installé avec succès.", "SUCCESS")
            except Exception as e:
                log(f"Erreur téléchargement {pid}: {e}", "ERROR")

    # 2. Configurer code-files data.json pour supporter toutes les extensions de code
    code_files_data_path = PLUGINS_PATH / "code-files" / "data.json"
    code_files_config = {
        "extensions": CODE_EXTENSIONS,
        "folding": True,
        "lineNumbers": True,
        "minimap": True,
        "semanticValidation": True,
        "syntaxValidation": True,
        "theme": "default",
        "overwriteBg": True
    }
    with open(code_files_data_path, "w", encoding="utf-8") as f:
        json.dump(code_files_config, f, indent=2)
    log("Configuration de 'Code Files' mise à jour (Java, PHP, SQL, Python, PlantUML... reconnus).", "SUCCESS")

    # 3. Mettre à jour community-plugins.json
    community_plugins_file = OBSIDIAN_SETTINGS_PATH / "community-plugins.json"
    active_plugins = []
    if community_plugins_file.exists():
        try:
            with open(community_plugins_file, "r", encoding="utf-8") as f:
                active_plugins = json.load(f)
        except Exception:
            active_plugins = []

    for pid in PLUGINS_TO_INSTALL.keys():
        if pid not in active_plugins:
            active_plugins.append(pid)

    with open(community_plugins_file, "w", encoding="utf-8") as f:
        json.dump(active_plugins, f, indent=2)
    log("Liste des plugins activés mise à jour dans Obsidian.", "SUCCESS")

    # 4. Nettoyer les fichiers parasites dans app.json
    app_json_file = OBSIDIAN_SETTINGS_PATH / "app.json"
    app_config = {}
    if app_json_file.exists():
        try:
            with open(app_json_file, "r", encoding="utf-8") as f:
                app_config = json.load(f)
        except Exception:
            app_config = {}

    app_config["userIgnoreFilters"] = IGNORE_PATTERNS
    app_config["newFileLocation"] = "root"
    app_config["promptDelete"] = False

    with open(app_json_file, "w", encoding="utf-8") as f:
        json.dump(app_config, f, indent=2)
    log("Filtres d'exclusion configurés (masquage des .class, .jar, target/ pour garder Obsidian propre).", "SUCCESS")


def link_course_folders():
    """Crée des jonctions de répertoires Windows (Junctions) pour intégrer les dossiers de cours dans le coffre."""
    log("Liaison des dossiers de cours vers le coffre Obsidian...", "INFO")
    for folder in COURSE_FOLDERS:
        src = DOCS_PATH / folder
        dst = VAULT_PATH / folder

        if not src.exists():
            log(f"Dossier source introuvable: {src}", "WARNING")
            continue

        if dst.exists():
            log(f"Le dossier '{folder}' est déjà accessible dans le coffre Obsidian.", "SUCCESS")
        else:
            cmd = f'cmd /c mklink /J "{dst}" "{src}"'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if res.returncode == 0:
                log(f"Liaison créée avec succès : {folder} <-> {src}", "SUCCESS")
            else:
                log(f"Échec liaison {folder}: {res.stderr.strip() or res.stdout.strip()}", "ERROR")

    # Traiter bilan_sae.txt
    sae_src = DOCS_PATH / "bilan_sae.txt"
    sae_dst = VAULT_PATH / "bilan_sae.md"
    if sae_src.exists() and not sae_dst.exists():
        content = sae_src.read_text(encoding="utf-8", errors="replace")
        md_content = f"# Bilan SAE\n\n```text\n{content}\n```\n"
        sae_dst.write_text(md_content, encoding="utf-8")
        log("Fichier 'bilan_sae.txt' converti en note Markdown accessible.", "SUCCESS")


def generate_notes_and_dashboards():
    """Génère des fiches de lecture interactives pour chaque PDF et des Hubs pour chaque matière."""
    log("Génération des hubs de cours et des fiches pour les documents...", "INFO")

    # Matières et métadonnées
    subject_meta = {
        "DevWeb": {
            "title": "Développement Web (PHP / POO)",
            "icon": "🌐",
            "desc": "Programmation web côté serveur en PHP 8+, Programmation Orientée Objet (POO), architecture MVC, autoloading PSR-4, et manipulation de données audio/playlists.",
            "cheatsheet": """
### 💡 Aide-mémoire PHP & POO
- **Déclaration de classe :**
  ```php
  declare(strict_types=1);
  namespace App\\Models;

  class Album extends AudioList {
      public function __construct(
          private string $titre,
          private int $annee
      ) {}
  }
  ```
- **Gestion des exceptions :**
  ```php
  try {
      $track = new AlbumTrack("Titre", 180);
  } catch (InvalidPropertyValueException $e) {
      echo "Erreur: " . $e->getMessage();
  }
  ```
- **Autoloading (PSR-4 standard) :**
  ```php
  spl_autoload_register(function ($class) {
      $file = __DIR__ . '/classes/' . str_replace('\\\\', '/', $class) . '.php';
      if (file_exists($file)) require $file;
  });
  ```
"""
        },
        "SQL": {
            "title": "Bases de Données Relationnelles & SQL",
            "icon": "🗄️",
            "desc": "Conception de schémas relationnels, requêtes complexes (Jointures, Group By, Sous-requêtes), intégrité référentielle, contraintes, scripts d'insertion et JDBC Java.",
            "cheatsheet": """
### 💡 Aide-mémoire SQL & JDBC
- **Jointures & Agrégations :**
  ```sql
  SELECT c.nom, COUNT(d.id_dossier) AS nb_locations, SUM(t.montant) AS total_depense
  FROM client c
  JOIN dossier d ON c.id_client = d.id_client
  JOIN tarif t ON d.code_tarif = t.code_tarif
  GROUP BY c.nom
  HAVING COUNT(d.id_dossier) > 2
  ORDER BY total_depense DESC;
  ```
- **Connexion JDBC en Java :**
  ```java
  String url = "jdbc:oracle:thin:@server:1521:xe";
  try (Connection conn = DriverManager.getConnection(url, user, pass);
       PreparedStatement stmt = conn.prepareStatement("SELECT * FROM vehicule WHERE statut = ?")) {
      stmt.setString(1, "DISPONIBLE");
      ResultSet rs = stmt.executeQuery();
      while (rs.next()) {
          System.out.println(rs.getString("immatriculation"));
      }
  }
  ```
"""
        },
        "QDev": {
            "title": "Qualité de Développement (Java & Tests)",
            "icon": "☕",
            "desc": "Conception orientée objet avancée, modélisation UML (Diagrammes de classes, de séquence), tests unitaires avec JUnit 4/5, Maven, et bonnes pratiques de refactoring.",
            "cheatsheet": """
### 💡 Aide-mémoire Qualité Dev & JUnit
- **Tests Unitaires JUnit :**
  ```java
  @Test
  public void testAjoutMontantValide() throws DeviseException {
      Money m1 = new Money(100, "EUR");
      Money m2 = new Money(50, "EUR");
      Money resultat = m1.add(m2);
      assertEquals(150, resultat.getMontant());
  }

  @Test(expected = DeviseException.class)
  public void testDevisesIncompatibles() throws DeviseException {
      Money m1 = new Money(100, "EUR");
      Money m2 = new Money(50, "USD");
      m1.add(m2);
  }
  ```
- **Syntaxe PlantUML :**
  ```plantuml
  @startuml
  class Money {
    - int montant
    - String devise
    + add(Money m): Money
  }
  class DeviseException extends Exception
  Money ..> DeviseException : throws
  @enduml
  ```
"""
        },
        "Algo": {
            "title": "Algorithmique & Structures de Données",
            "icon": "📐",
            "desc": "Complexité algorithmique, parcours de graphes (BFS/DFS), algorithmes de recherche et d'optimisation.",
            "cheatsheet": """
### 💡 Aide-mémoire Algorithmes
- **Complexité temporelle courante :**
  - Accès direct / Table de hachage : $\\mathcal{O}(1)$
  - Recherche dichotomique : $\\mathcal{O}(\\log n)$
  - Tri rapide / Tri fusion : $\\mathcal{O}(n \\log n)$
  - Parcours de matrice / Boucles imbriquées : $\\mathcal{O}(n^2)$
"""
        },
        "Livre": {
            "title": "Lectures & Documentation Technique",
            "icon": "📚",
            "desc": "Magazines de veille informatique, cybersécurité, livres de référence et guides pratiques.",
            "cheatsheet": ""
        },
        "Proj": {
            "title": "Projets & SAE",
            "icon": "🚀",
            "desc": "Suivi des livrables de projets, stratégies et dossiers de compétences.",
            "cheatsheet": ""
        },
        "ScolairInstall": {
            "title": "Installation & Environnement Scolaire",
            "icon": "🛠️",
            "desc": "Guides de configuration des postes, accès serveurs université et paramétrages des outils.",
            "cheatsheet": ""
        }
    }

    # Parcourir chaque dossier pour générer les fiches PDF et le Hub
    for folder_name in COURSE_FOLDERS:
        folder_path = DOCS_PATH / folder_name
        if not folder_path.exists():
            continue

        meta = subject_meta.get(folder_name, {
            "title": folder_name,
            "icon": "📁",
            "desc": f"Documents et cours de {folder_name}",
            "cheatsheet": ""
        })

        # Recenser les PDFs et Fichiers de code
        all_files = list(folder_path.rglob("*"))
        pdf_files = [f for f in all_files if f.is_file() and f.suffix.lower() == ".pdf"]
        code_files = [
            f for f in all_files
            if f.is_file() and f.suffix.lower().lstrip(".") in ["java", "php", "sql", "py", "puml"]
            and "target" not in f.parts and ".git" not in f.parts
        ]

        # 1. Créer une fiche compagnon pour chaque PDF dans le dossier Obsidian
        fiches_dir = VAULT_PATH / folder_name / "_Fiches"
        fiches_dir.mkdir(parents=True, exist_ok=True)

        pdf_entries = []
        for pdf in sorted(pdf_files, key=lambda x: x.name):
            rel_pdf = pdf.relative_to(folder_path)
            fiche_name = f"{pdf.stem} - Fiche.md"
            fiche_path = fiches_dir / fiche_name

            pdf_entries.append({
                "name": pdf.name,
                "stem": pdf.stem,
                "rel": str(rel_pdf).replace("\\", "/"),
                "fiche": fiche_name
            })

            # Contenu de la fiche
            fiche_content = f"""---
title: "{pdf.stem}"
type: cours-document
matiere: "{folder_name}"
statut: "A_lire"
tags:
  - cours/{folder_name.lower()}
  - ressource/pdf
date_ajout: "2026-11-06"
---

# 📖 {pdf.stem}

> [!INFO] Document Source
> **Fichier :** `[[{pdf.name}]]`  
> **Matière :** [[00 - Hub {folder_name}|{meta['title']}]]  
> **Statut :** #statut/a-faire 

---

## 📑 Visualisation du Document
![[{pdf.name}]]

---

## 📝 Résumé & Points Clés
- [ ] Lire le document
- [ ] Noter les concepts fondamentaux
- [ ] Identifier les définitions clés

### Notes personnelles :
*Vos annotations et synthèses ici...*

---

## 🎯 Exercices & Questions
- [ ] Question 1 :
- [ ] Question 2 :

---

## 🔗 Liens associés
- [[00 - Hub {folder_name}|Retour au Hub {folder_name}]]
- [[00 - Accueil Allobsi|Accueil Général]]
"""
            if not fiche_path.exists():
                fiche_path.write_text(fiche_content, encoding="utf-8")

        # 2. Créer le Hub de la matière
        hub_path = VAULT_PATH / folder_name / f"00 - Hub {folder_name}.md"

        # Tableaux PDF en Markdown
        pdf_table_rows = []
        for p in pdf_entries:
            pdf_table_rows.append(
                f"| [[{p['name']}]] | [[_Fiches/{p['fiche']}\\|Ouvrir la Fiche]] | ⏳ À faire |"
            )
        pdf_table = "\n".join(pdf_table_rows) if pdf_table_rows else "| Aucun PDF pour l'instant | - | - |"

        # Tableaux Code en Markdown
        code_table_rows = []
        for c in sorted(code_files, key=lambda x: x.name)[:25]:
            rel_code = c.relative_to(folder_path)
            code_table_rows.append(f"| `{c.name}` | `{rel_code}` | {c.suffix.upper()} |")
        code_table = "\n".join(code_table_rows) if code_table_rows else "| Aucun code source direct | - | - |"

        hub_content = f"""---
title: "Hub {meta['title']}"
matiere: "{folder_name}"
type: hub-matiere
tags:
  - hub
  - cours/{folder_name.lower()}
---

# {meta['icon']} {meta['title']}

{meta['desc']}

> [!TIP] Navigation Rapide
> - **Fiches d'exercices :** `{len(pdf_entries)} document(s) PDF indexé(s)`
> - **Fichiers de code :** `{len(code_files)} fichier(s) source(s)`
> - **Racine du coffre :** [[00 - Accueil Allobsi|🏠 Tableau de bord général]]

---

## 📚 Documents de cours, TDs & TPs

```dataview
TABLE file.link as "Fiche", statut as "Statut"
FROM "{folder_name}/_Fiches"
SORT file.name ASC
```

### Liste complète des documents :
| Document PDF | Fiche de révision | Progression |
| :--- | :--- | :--- |
{pdf_table}

---

## 💻 Codes sources & Exercices pratiques

| Fichier | Emplacement | Type |
| :--- | :--- | :--- |
{code_table}

---
{meta['cheatsheet']}

---
*Généré par Allobsi - Outil de centralisation Obsidian.*
"""
        hub_path.write_text(hub_content, encoding="utf-8")
        log(f"Hub généré : '00 - Hub {folder_name}.md' ({len(pdf_entries)} PDFs, {len(code_files)} codes)", "SUCCESS")

    # 3. Créer le Tableau de bord central général du coffre
    home_hub_path = VAULT_PATH / "00 - Accueil Allobsi.md"
    home_content = """---
title: "Tableau de Bord des Cours - Allobsi"
type: dashboard-central
tags:
  - dashboard
  - accueil
---

# 🎓 Tableau de Bord des Études

Bienvenue dans votre coffre Obsidian unifié. Tous vos cours, documents, TDs, TPs et codes sources sont désormais synchronisés, indexés et lisibles directement depuis Obsidian.

---

## 🗂️ Accès direct aux Matières

| Matière | Description | Accès Hub |
| :--- | :--- | :--- |
| 🌐 **Développement Web** | PHP, POO, Autoloading, Audio/Playlists | [[DevWeb/00 - Hub DevWeb\\|Ouvrir le Hub DevWeb]] |
| 🗄️ **Bases de Données** | SQL, Conception relationnelle, JDBC, Scripts | [[SQL/00 - Hub SQL\\|Ouvrir le Hub SQL]] |
| ☕ **Qualité de Dév** | Java, JUnit, UML, Maven, Refactoring | [[QDev/00 - Hub QDev\\|Ouvrir le Hub QDev]] |
| 📐 **Algorithmique** | Graphes, Complexité, Résolutions | [[Algo/00 - Hub Algo\\|Ouvrir le Hub Algo]] |
| 🔐 **Cryptographie** | Chiffrement, Clés, Protocoles de sécurité | [[Cryptographie/Cryptographie 1.1\\|Ouvrir Cryptographie]] |
| 💬 **Communication** | Scénarios, Présentations, Écrits | [[Communication/Scenario\\|Ouvrir Communication]] |
| 🚀 **Projets & SAE** | Stratégies, Livrables, Bilan SAE | [[Proj/00 - Hub Proj\\|Ouvrir le Hub Projets]] |
| 📚 **Bibliothèque & Livres** | Livres de référence, Sécurité, Mag | [[Livre/00 - Hub Livre\\|Ouvrir la Bibliothèque]] |
| 🛠️ **Installation Scolaire** | Procédures d'installation et accès | [[ScolairInstall/00 - Hub ScolairInstall\\|Ouvrir l'Install]] |

---

## ⚡ Fonctionnalités activées dans votre Obsidian

1. **Lecteur & Éditeur de Code Intégré (Monaco Editor)** :
   - Vous pouvez ouvrir et modifier vos fichiers `.java`, `.php`, `.sql`, `.py`, `.puml` directement dans Obsidian comme dans VS Code !
2. **Visualisation PDF Avancée (PDF++)** :
   - Chaque TD et cours PDF possède sa fiche compagnon dans `_Fiches/` avec lecteur intégré, surligneur et prise de notes.
3. **Diagrammes UML (PlantUML & Mermaid)** :
   - Vos schémas de classes et de séquences sont rendus instantanément.
4. **Requêtes dynamiques (Dataview)** :
   - Vos listes de devoirs, tâches et fiches de révision se mettent à jour automatiquement.
5. **Nettoyage automatique des binaires** :
   - Les fichiers compilés `.class`, `.jar` et les dossiers `target/` sont masqués pour garder un coffre fluide et rapide.

---

## 📌 Raccourcis Rapides
- [[bilan_sae|📋 Bilan SAE (Situation d'Apprentissage et d'Évaluation)]]
- Ouvrir le Quick Switcher : `Ctrl + O`
- Recherche globale dans tous les cours : `Ctrl + Shift + F`
"""
    home_hub_path.write_text(home_content, encoding="utf-8")
    log("Tableau de bord central généré : '00 - Accueil Allobsi.md'", "SUCCESS")


def print_status():
    """Affiche l'état des cours, des documents et des modules dans Obsidian."""
    print("=" * 65)
    print("            📊 ÉTAT D'INTÉGRATION ALLOBSI")
    print("=" * 65)
    print(f"Dossier source des cours : {DOCS_PATH}")
    print(f"Coffre Obsidian          : {VAULT_PATH}")
    print("-" * 65)

    # Vérification des plugins
    print("🧩 Modules & Plugins Obsidian :")
    for pid, meta in PLUGINS_TO_INSTALL.items():
        p_dir = PLUGINS_PATH / pid
        state = "Installé & Actif" if p_dir.exists() else "Non installé"
        icon = "✓" if p_dir.exists() else "✗"
        print(f"  [{icon}] {meta['name']} ({pid}) : {state}")

    print("-" * 65)
    print("📁 Dossiers de cours synchronisés :")
    for f in COURSE_FOLDERS:
        src = DOCS_PATH / f
        dst = VAULT_PATH / f
        if src.exists():
            linked = "Lié au coffre" if dst.exists() else "Non lié"
            icon = "✓" if dst.exists() else "✗"
            pdfs = len(list(src.rglob("*.pdf")))
            codes = len([x for x in src.rglob("*") if x.suffix.lstrip(".") in CODE_EXTENSIONS and "target" not in x.parts])
            print(f"  [{icon}] {f:<15} : {linked:<15} ({pdfs} PDFs, {codes} codes sources)")

    print("=" * 65)


def run_all():
    """Exécute l'intégralité du processus de centralisation et de configuration."""
    print("\n🚀 Démarrage de la centralisation Allobsi pour Obsidian...\n")
    install_plugins()
    link_course_folders()
    generate_notes_and_dashboards()
    print("\n")
    print_status()
    print("\n✨ Terminé ! Tout est prêt et directement lisible dans votre Obsidian.")


def main():
    if len(sys.argv) < 2:
        run_all()
        return

    cmd = sys.argv[1].lower()
    if cmd in ["all", "run"]:
        run_all()
    elif cmd in ["plugins", "install-plugins"]:
        install_plugins()
    elif cmd in ["link", "link-folders"]:
        link_course_folders()
    elif cmd in ["generate", "notes", "dashboards"]:
        generate_notes_and_dashboards()
    elif cmd in ["status", "info"]:
        print_status()
    else:
        print(f"Commande inconnue: {cmd}")
        print("Commandes disponibles: all, plugins, link, generate, status")


if __name__ == "__main__":
    main()
