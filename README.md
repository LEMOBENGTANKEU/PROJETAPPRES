# CampusShare

**Interface Flet pour le partage de ressources sur un réseau de campus.**

Ce dépôt contient actuellement le frontend CampusShare et des données de démonstration. Les écrans illustrent une future plateforme P2P locale; aucun backend ou moteur de transfert/appel n'est fourni dans ce checkout.

| | |
| --- | --- |
| **Réseau** | LAN / Wi-Fi · Mesh · Wi-Fi Direct |
| **Client** | Python · Flet |
| **Serveur** | Non inclus dans ce dépôt |
| **Média** | Maquettes UI uniquement |
| **Licence** | MIT |

---

## Sommaire

- [À propos](#à-propos)
- [Fonctionnalités](#fonctionnalités)
- [Architecture cible](#architecture-cible)
- [Structure du dépôt](#structure-du-dépôt)
- [Pistes pour le futur backend](#pistes-pour-le-futur-backend)
- [Installation](#installation)
- [Feuille de route](#feuille-de-route)
- [Licence et crédits](#licence-et-crédits)

---

## À propos

L'objectif de CampusShare est de faciliter l'échange de ressources entre étudiants et enseignants, même lorsque l'accès à Internet est limité. L'application présente une interface de bureau Flet qui sert de base à cette évolution.

---

## Fonctionnalités

| Statut | Fonction | Ce qui est disponible |
| --- | --- | --- |
| **Implémenté** | Catalogue UI | Recherche, filtres par catégorie/niveau et tri sur un jeu de ressources local de démonstration. |
| **Implémenté** | Apparence et navigation | Navigation entre Cours, Appels locaux et Paramètres; bascule du thème clair/sombre et fenêtre À propos. |
| **Démonstration** | Réseau et stockage | Les pairs, adresses, débits et capacités affichés sont des exemples statiques; les boutons de cache et de ré-indexation ne déclenchent pas d'opération réseau. |
| **Démonstration** | Partage et téléchargement | Les commandes affichent des notifications; elles ne transfèrent ni ne publient de fichiers. Le bouton de partage n'ouvre pas encore de sélecteur; « Copier le script » copie uniquement le titre de la ressource. |
| **Démonstration** | Appels locaux | Participants, partage d'écran et commandes média sont une maquette visuelle; aucun appel WebRTC n'est établi. |
| **À venir** | Chat et services P2P | Le chat reste une page d'attente. Backend, authentification, découverte des pairs, stockage, transfert et signalisation ne sont pas inclus dans ce dépôt. |

---

## Architecture cible

```text
+-------------------------------------------------------------------------------+
|                       FRONTEND CLIENT (Python Flet)                           |
|  - Interface actuelle : Cours, Appels locaux (maquette), Paramètres/Réseau    |
|  - Moteurs P2P et services backend : à développer                              |
+---------------------------------------|---------------------------------------+
                                        | HTTP REST / WebSockets (LAN Wi-Fi)
                                        v
+-------------------------------------------------------------------------------+
|                    BACKEND ENVISAGÉ (Python Django)                            |
|  - Django REST Framework : index des cours et annuaire des nœuds              |
|  - Django Channels (WebSockets) : signalement SDP/ICE WebRTC et présences     |
|  - Base de données : PostgreSQL / SQLite (métadonnées uniquement)             |
+-------------------------------------------------------------------------------+
```

Le schéma décrit une cible d'architecture, pas des services présents ou démarrés par l'application de ce dépôt.

---

## Structure du dépôt

Voici les principaux fichiers présents dans le dépôt et leur rôle dans l'application actuelle :

```text
main.py                         # Point d'entrée et navigation Flet
theme.py                        # Palette, styles et configuration du thème
data.py                         # Ressources de démonstration du catalogue
compat.py                       # Helpers Flet, notifications et presse-papiers
components/
  campusshare_ui.py             # Cartes, tuiles, badges et éléments partagés
  sidebar.py, topbar.py         # Navigation et barre supérieure
  resource_card.py              # Carte de ressource
  course_header.py, filter_bar.py
                                # En-tête et filtres du catalogue
views/
  courses_view.py               # Recherche, filtres et affichage du catalogue
  calls_view.py                 # Maquette de l'écran d'appel P2P
  settings_view.py              # Paramètres et aperçu réseau/cache
  placeholder_view.py           # Écran d'attente pour les sections non livrées
requirements.txt               # Dépendances Python de cette application
```

---

## Pistes pour le futur backend

Les éléments ci-dessous décrivent des pistes de développement; ils ne sont pas exécutés par le frontend actuel.

- Index de ressources, comptes et annuaire des pairs via une API backend.
- Transfert P2P par blocs vérifiés et mécanisme de reprise après coupure.
- Chat et signalisation WebRTC via WebSockets, puis flux média entre pairs.

## Installation

### Prérequis

- Python 3.10 ou plus récent
- Git
- Internet requis une fois pour installer les paquets; l'interface peut ensuite s'ouvrir sans serveur LAN.
- Ce checkout ne contient pas de dossier `backend/` ni de `backend/requirements.txt`.

### Lancer l'application de bureau sous Windows

Ouvre PowerShell et place-toi à la racine du dépôt, dans le dossier contenant `main.py` et `requirements.txt`. Pour ce worktree :

```powershell
Set-Location 'C:\Users\USER\.copilot\repos\copilot-worktrees\PROJETAPPRES-1\lemobengtankeu-curly-system'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Si tu as cloné le dépôt ailleurs, remplace le chemin de `Set-Location` par le chemin local de ce clone.

La fenêtre Flet s'ouvre sur le catalogue. Utilise la barre latérale pour afficher **Appels locaux** ou **Paramètres**.

---

## Feuille de route

- Connecter le catalogue à une API de ressources et implémenter l'import/transfert de fichiers.
- Implémenter l'identité, la découverte des pairs, le cache local et les diagnostics réseau.
- Remplacer les maquettes Appels/Chat par les services WebRTC, WebSocket et les contrôles média.

---

## Licence et crédits

Projet développé par **Alexandre Dumas** et l'équipe Ingénierie Logicielle, **Groupe 9**.

Distribué sous licence MIT. Libre d'utilisation pour les établissements d'enseignement supérieur.
