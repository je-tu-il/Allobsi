# Architecture Professionnelle — Allobsi

## 1. Vue d'ensemble
Outil d'automatisation en Python 3 pour l'organisation et la synchronisation des cours et projets de développement vers un coffre centralisé Obsidian.

## 2. Composants
- **Scanner récursif** : Découverte des fichiers de cours avec filtrage d'exclusions (target, node_modules, .git).
- **Gestionnaire de plugins** : Déploiement et activation automatique des plugins Obsidian requis (PlantUML, Code Styler).
- **Générateur Markdown** : Encapsulation des fichiers de code dans des blocs avec syntaxe et liens relatifs.

## 3. Sécurité et Résilience
- Fonctionnement 100% hors-ligne sans fuite réseau.
- Préservation stricte des fichiers sources en lecture seule.
