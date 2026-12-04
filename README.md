# CampusShare

**Application Flet et backend Django pour le partage de ressources sur un réseau de campus.**

Le dépôt comprend un client desktop, un backend REST/WebSocket et un moteur de transfert P2P. Certains écrans, notamment les appels média, restent des maquettes.

| | |
| --- | --- |
| **Réseau** | LAN / Wi-Fi · Mesh · Wi-Fi Direct |
| **Client** | Python · Flet |
| **Serveur** | Python · Django REST · Channels |
| **Média** | Signalisation disponible · WebRTC média à venir |
| **Licence** | MIT |

---

## Sommaire

- [À propos](#à-propos)
- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Structure du dépôt](#structure-du-dépôt)
- [Backend, protocole P2P et signalisation](#backend-protocole-p2p-et-signalisation)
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
| **Implémenté** | Catalogue, comptes et réseau | API Django avec authentification, catalogue, registre des pairs et signalisation; le client Flet peut se connecter au backend. |
| **Implémenté** | Transfert et partage P2P | Transfert TCP par blocs vérifiés, reprise locale, découverte LAN et partage sur consentement. |
| **Démonstration** | Identité, stockage et topologie | Les informations de profil, valeurs de cache, débits et pairs de la page Paramètres sont des exemples statiques. |
| **Démonstration** | Appels locaux | La salle, les participants et les commandes média sont une maquette; la signalisation REST est disponible, mais aucun flux WebRTC n'est établi. |
| **À venir** | Média WebRTC | L'audio, la vidéo et le partage d'écran réels nécessitent encore un client média compatible. |

---

## Architecture

```text
+-------------------------------------------------------------------------------+
|                       FRONTEND CLIENT (Python Flet)                           |
|  - Interface actuelle : Cours, Appels locaux (maquette), Paramètres/Réseau    |
|  - Services backend et moteur de transfert P2P par blocs                       |
+---------------------------------------|---------------------------------------+
                                        | HTTP REST / WebSockets (LAN Wi-Fi)
                                        v
+-------------------------------------------------------------------------------+
|                    BACKEND (Python Django)                                    |
|  - Django REST Framework : index des cours et annuaire des nœuds              |
|  - Django Channels (WebSockets) : signalement SDP/ICE WebRTC et présences     |
|  - Base de données : PostgreSQL / SQLite (métadonnées uniquement)             |
+-------------------------------------------------------------------------------+
```

Le backend fournit les API et la signalisation; les octets de fichiers sont transférés directement entre pairs.

---

## Structure du dépôt

Le backend Django et le client Flet sont dans le même dépôt. Le client, les services et les moteurs P2P se trouvent à la racine; il n'y a pas de dossier `frontend/`.

```text
backend/
  manage.py, config/             # Serveur Django, API REST et Channels
  apps/                          # Authentification, catalogue, réseau, chat, signalisation
  requirements.txt
core/
  p2p/                           # Manifeste, stockage reprenable, TCP, scheduler
  discovery/                     # Découverte UDP des pairs
services/                        # Client backend, téléchargement, partage
tests/                           # Tests backend, moteur, services et vues
main.py                         # Point d'entrée et navigation Flet
theme.py                        # Palette, styles et configuration du thème
data.py                         # Ressources de démonstration du catalogue
compat.py                       # Helpers Flet, notifications et presse-papiers
components/
  campusshare_ui.py             # Cartes, tuiles, badges et éléments partagés
  sidebar.py, topbar.py, resource_card.py
  course_header.py, filter_bar.py
views/
  courses_view.py               # Catalogue, recherche et téléchargement
  calls_view.py                 # Maquette d'appel et signalisation
  settings_view.py              # Connexion, découverte et réglages
  chat_view.py, placeholder_view.py
requirements.txt                # Dépendances du client Flet
```

---

## Backend, protocole P2P et signalisation

Le backend fournit l'index des ressources, les comptes et l'annuaire des pairs. Les fichiers sont découpés en blocs vérifiés par SHA-256 puis transférés directement entre clients en TCP; le cache local permet de reprendre après une coupure.

La signalisation de salle échange les messages SDP/ICE via REST ou WebSocket. Le transport des flux audio/vidéo et du partage d'écran par WebRTC reste à intégrer dans le client desktop.

### API REST et WebSockets

### REST (principaux endpoints)

| Méthode | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/v1/auth/register/`, `/login/`, `/refresh/`, `GET /me/` | Authentification JWT |
| `GET/POST` | `/api/v1/repository/resources/` et routes associées | Catalogue, manifestes, seeders, annonce de blocs |
| `GET/POST` | `/api/v1/network/nodes/`, `/peers/`, heartbeat/delete | Registre des nœuds LAN |
| `GET/POST` | `/api/v1/chat/<ue_code>/messages/` | Historique et envoi des messages de discussion par UE |
| `GET/POST` | `/api/v1/signaling/<room_id>/messages/` | Messages de signalisation par salle (polling/REST) |

### WebSockets (Channels)

| Route | Description |
| --- | --- |
| `ws://<server_ip>:8000/ws/chat/<ue_code>/` | Discussion temps réel par UE (auth JWT via `?token=`) |
| `ws://<server_ip>:8000/ws/signaling/<room_id>/` | Relais/persistance des messages de signalisation (SDP/ICE, auth JWT via `?token=`) |

> Le client Flet utilise actuellement REST/polling pour la signalisation; WebRTC média n'est pas encore intégré au client desktop.

---

## Installation

### Prérequis

- Python 3.10 ou plus récent
- Git
- Internet requis une fois pour installer les paquets; l'interface peut ensuite s'ouvrir sans serveur LAN.

### Installer les dépendances

Depuis la racine du dépôt, crée l'environnement et installe séparément les dépendances du client et du backend :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

### Lancer le backend

```powershell
.\.venv\Scripts\python.exe backend\manage.py migrate
.\.venv\Scripts\python.exe backend\manage.py test
.\.venv\Scripts\python.exe backend\manage.py runserver 0.0.0.0:8000
```

Le backend démarre avec SQLite et le modèle utilisateur CampusShare (étudiant,
enseignant, administrateur). Le secret de développement ne doit jamais être
utilisé en production : définir `DJANGO_SECRET_KEY` et `DJANGO_DEBUG=false`
dans l'environnement de déploiement. Le serveur écoute sur toutes les
interfaces du LAN, port **8000**.

### API d'authentification

Toutes les routes sont préfixées par `/api/v1/auth/`. L'inscription publique
crée un compte étudiant; les rôles enseignant et administrateur doivent être
attribués par une personne autorisée.

| Méthode | Route | Accès | Description |
| --- | --- | --- | --- |
| `POST` | `/api/v1/auth/register/` | Public | Créer un compte étudiant (`username`, `email`, `password`). |
| `POST` | `/api/v1/auth/login/` | Public | Obtenir les jetons JWT (`username`, `password`). |
| `POST` | `/api/v1/auth/refresh/` | Public | Renouveler le jeton d'accès (`refresh`). |
| `GET` | `/api/v1/auth/me/` | JWT requis | Consulter son profil avec `Authorization: Bearer <access>`. |

### API du catalogue

Toutes les routes requièrent un JWT. Les ressources sont indexées par le
backend; le contenu des fichiers n'y est pas téléversé. La publication est
réservée aux enseignants et administrateurs. Les étudiants peuvent consulter
les ressources publiées et rechercher avec `course_code`, `category` ou `q`.
Le manifeste contient les empreintes SHA-256 des blocs en hexadécimal minuscule;
l'empreinte racine est le SHA-256 de la concaténation de leurs octets décodés.

| Méthode | Route | Description |
| --- | --- | --- |
| `GET` | `/api/v1/repository/resources/` | Catalogue paginé et recherche. |
| `POST` | `/api/v1/repository/resources/` | Publier les métadonnées et le manifeste SHA-256. |
| `GET` | `/api/v1/repository/resources/{id}/` | Détail d'une ressource publiée. |
| `PATCH` | `/api/v1/repository/resources/{id}/` | Modifier sa ressource (enseignant propriétaire) ou une ressource (administrateur). |
| `DELETE` | `/api/v1/repository/resources/{id}/` | Retirer sa ressource ou une ressource (administrateur). |
| `GET` | `/api/v1/repository/resources/{id}/manifest/` | Récupérer les tailles de blocs et empreintes. |
| `GET` | `/api/v1/repository/resources/{id}/seeders/` | Pairs actifs qui annoncent des blocs de cette ressource. |
| `POST` | `/api/v1/repository/seeders/announce/` | Annoncer ou mettre à jour le bitfield d'un nœud possédé. |

### API du registre réseau

Toutes les routes requièrent un JWT. Un appareil s'enregistre avec une clé
publique hexadécimale, une adresse IP privée et un port TCP. Le délai
d'expiration du heartbeat est de 90 secondes par défaut et peut être réglé avec
`PEER_HEARTBEAT_TIMEOUT_SECONDS`. En production, exécuter périodiquement
`python manage.py prune_stale_nodes` pour marquer hors ligne les nœuds expirés.

| Méthode | Route | Accès | Description |
| --- | --- | --- | --- |
| `POST` | `/api/v1/network/nodes/` | JWT requis | Enregistrer un appareil pour le compte connecté. |
| `GET` | `/api/v1/network/nodes/` | JWT requis | Lister ses propres appareils enregistrés. |
| `POST` | `/api/v1/network/nodes/{id}/heartbeat/` | Propriétaire | Actualiser la présence de son appareil. |
| `DELETE` | `/api/v1/network/nodes/{id}/` | Propriétaire | Désenregistrer son appareil. |
| `GET` | `/api/v1/network/peers/` | JWT requis | Lister les appareils actifs, sans exposer leurs clés publiques. |

### 2. Client Flet

L'interface Flet se lance depuis la racine du dépôt :

```bash
.\.venv\Scripts\python.exe main.py
```

La fenêtre Flet s'ouvre sur le catalogue. Utilise la barre latérale pour afficher **Appels locaux** ou **Paramètres**.

Dans **Paramètres**, saisir l'adresse LAN du backend, puis se connecter avec
son compte. Le catalogue réel se charge depuis l'écran **Cours & TP**. Le
bouton de téléchargement demande les seeders au backend puis transfère les
blocs directement en TCP; les fichiers sont enregistrés dans
`~/CampusShare/downloads` et le cache reprenable dans `~/CampusShare/cache`.
Pour qu'une ressource soit téléchargeable, au moins un appareil doit être
enregistré et annoncer ses blocs via l'API du registre et l'endpoint
`/api/v1/repository/seeders/announce/`.

Après un téléchargement terminé, CampusShare demande si tu veux partager cette
ressource. Le partage n'est activé qu'après confirmation; le consentement est
mémorisé localement dans `~/CampusShare/state.json` pour permettre de
ré-annoncer automatiquement les fichiers complets déjà présents dans le cache
lors des connexions suivantes. Le serveur TCP local et les annonces/heartbeats
s'arrêtent à la fermeture de l'application et le nœud local est désenregistré.

L'adresse IPv4 privée et l'identité du nœud sont gérées automatiquement. Si la
détection choisit la mauvaise interface ou échoue, définis `CAMPUSSHARE_NODE_IP`
avec l'adresse LAN de cet ordinateur avant de lancer `main.py`.

### Moteur P2P par blocs

Le noyau réseau indépendant de Flet se trouve dans `core/p2p/`. Il calcule un
manifeste SHA-256, sert les blocs disponibles en TCP sur une adresse du LAN,
vérifie chaque bloc reçu et conserve les blocs validés dans un fichier `.part`
avec un journal atomique de reprise. Les fichiers finaux sont renommés après
validation complète. L'ordonnanceur interroge le bitfield de chaque pair,
priorise les blocs rares, répartit les requêtes avec une limite par pair et
réessaie un bloc auprès d'un autre seeder après un échec. Le serveur TCP local
peut distribuer plusieurs ressources sur le même port; seuls les fichiers
téléchargés et explicitement acceptés sont annoncés aux autres appareils.

Exécuter les tests du moteur depuis la racine du dépôt :

```bash
python -m unittest discover -s tests -v
```

Le pair serveur doit être explicitement lié à son adresse LAN, par exemple
`192.168.1.25`; le client refuse les destinations IP publiques.

---

## Feuille de route (état)

- [x] Backend Django, authentification JWT, catalogue et registre réseau.
- [x] Transfert TCP P2P par blocs, manifeste SHA-256, cache reprenable et scheduler multi-pairs.
- [x] Intégration du client (catalogue, téléchargement, partage avec consentement) et découverte UDP.
- [x] Écrans Flet de catalogue, paramètres et aperçu des appels; signalisation via REST/polling.
- [ ] Client média WebRTC complet (audio, vidéo et partage d'écran).
- [ ] Validation multi-appareils sur LAN réel, tests de charge et packaging.

Les éléments non cochés nécessitent des tests sur du matériel/réseau réel ou l'intégration de composants média.

---

## Licence et crédits

Projet développé par **Alexandre Dumas** et l'équipe Ingénierie Logicielle, **Groupe 9**.

Distribué sous licence MIT. Libre d'utilisation pour les établissements d'enseignement supérieur.
