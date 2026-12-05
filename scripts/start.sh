#!/usr/bin/env bash
set -euo pipefail

echo "=========================================="
echo "  CampusShare - Demarrage Docker"
echo "=========================================="
echo ""

# Verifier les pre-requis
for cmd in docker docker-compose; do
    if ! command -v "$cmd" &> /dev/null; then
        echo "ERREUR: $cmd n'est pas installe."
        exit 1
    fi
done

# Creer les dossies media s'ils n'existent pas
mkdir -p backend/media backend/media/resources

# Construire les images
echo "[1/3] Construction des images Docker..."
docker-compose build

# Appliquer les migrations
echo "[2/3] Migrations Django..."
docker-compose run --rm backend python manage.py migrate

# Creer les utilisateurs de demo (et1/et123, et2/et123)
echo "[3/3] Creation des comptes de demonstration..."
docker-compose run --rm -e DJANGO_SUPERUSER_PASSWORD=admin backend python -c "
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
for u in ('et1', 'et2'):
    if not User.objects.filter(username=u).exists():
        User.objects.create_user(u, password='et123', role='STUDENT')
        print(f'Utilisateur cree: {u}')
    else:
        print(f'Utilisateur existe deja: {u}')
" || true

# Lancer tous les services
echo ""
echo "Demarrage des services..."
docker-compose up
