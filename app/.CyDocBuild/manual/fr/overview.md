---
id: overview
title: CyTools_MeshStudio
description: Reconstruisez des maillages à partir d’images, préparez des vues, remaillez, dépliez les UV, texturez, riggez et inspectez des objets 3D. Lancez une opération seule ou enchaînez des opérations compatibles dans un workflow.
section: Guide
order: 0
previous:
next: installation#start
sourceRevision: ac76b325dbd3d27b
---

Reconstruisez des maillages à partir d’images, préparez des vues, remaillez, dépliez les UV, texturez, riggez et inspectez des objets 3D. Lancez une opération seule ou enchaînez des opérations compatibles dans un workflow.

## Premiers pas {#getting-started}

Suivez ce parcours avec un exemple court ou jetable avant de lancer un traitement important.

```steps
{"items": [{"title": "Choisir une opération", "body": "Choisissez l’espace de travail et le moteur adaptés à vos images, votre vidéo ou votre maillage. Installez son environnement et ses poids si nécessaire.", "result": "L’opération indique les fichiers, le moteur et le modèle nécessaires.", "troubleshooting": "Pour un maillage existant, commencez par la visionneuse. Installez un moteur si l’opération en a besoin."}, {"title": "Lancer l’opération", "body": "Fournissez les entrées, sélectionnez le modèle et le périphérique, puis réglez les paramètres. Utilisez un workflow pour enchaîner plusieurs étapes.", "result": "Le traitement indique sa progression et fournit un résultat quand il est terminé."}, {"title": "Inspecter et exporter", "body": "Inspectez le maillage généré dans le lecteur 3D. Tournez, déplacez et zoomez avant d’exporter ; contrôlez les textures et la topologie après un remaillage ou un calcul de textures.", "result": "L’aperçu 3D montre le résultat avant de le conserver dans un autre dossier."}]}
```

```diagram
{"type": "flow", "title": "Premier parcours", "description": "Visualisez les étapes qui précèdent le premier résultat.", "nodes": [{"id": "step-1", "label": "Choisir une opération", "x": 0, "y": 0}, {"id": "step-2", "label": "Lancer l’opération", "x": 285, "y": 0}, {"id": "step-3", "label": "Inspecter et exporter", "x": 570, "y": 0}], "edges": [{"from": "step-1", "to": "step-2"}, {"from": "step-2", "to": "step-3"}]}
```

[Lire le guide d’utilisation](doc:guide-lisez-moi).

## Choisir une rubrique {#topics}

- [Installation et modèles](doc:installation)
- [Réglages et configurations enregistrées](doc:settings)
- [Résoudre un problème](doc:troubleshooting)
- [Automatisation et API](doc:operations)
