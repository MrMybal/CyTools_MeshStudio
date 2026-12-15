---
id: overview
title: CyTools_MeshStudio
description: Reconstruisez des maillages à partir d’images, préparez des vues, remaillez, dépliez les UV, texturez, riggez et inspectez des objets 3D. Lancez une opération seule ou enchaînez des opérations compatibles dans un workflow.
section: Guide
order: 0
previous:
next: installation#start
sourceRevision: e0c9ec5ed728ee8a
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

## Outils 3D expérimentaux {#research-3d}

Dans **Outils**, sélectionnez une opération puis **Voir les prérequis d’installation**. Les moteurs privés et les poids se téléchargent séparément. Certains modèles nécessitent une autorisation du fournisseur. La génération avec les poids d’origine reste à tester sous Windows. Ces opérations n’ont pas été validées sous Linux.

- Pour Pixal3D, fournissez une image ou 2 à 64 vues ordonnées avec les matrices des caméras Blender correspondantes.
- Choisissez Microsoft TRELLIS.2 pour créer un GLB texturé depuis une image. LocalMesh reste disponible.
- Avec Idol, ouvrez le PLY dans le visualiseur pour examiner les gaussiennes 3D. Le fichier ne contient aucun triangle.
- Pour Material Anything, fournissez un GLB ou un OBJ avec un seul atlas UV et une consigne. Exportez le GLB et les cartes de couleur, de rugosité, de métal et de relief.

## Choisir une rubrique {#topics}

- [Installation et modèles](doc:installation)
- [Réglages et configurations enregistrées](doc:settings)
- [Résoudre un problème](doc:troubleshooting)
- [Automatisation et API](doc:operations)
