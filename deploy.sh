#!/bin/bash
# deploy.sh — Script de déploiement automatisé AutoPlateforme
# Usage : bash deploy.sh

set -e   # Arrêter si une commande échoue

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🚀 Déploiement AutoPlateforme"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

PROJECT_DIR="/var/www/autoplateforme"
VENV_DIR="$PROJECT_DIR/venv"
SETTINGS="config.settings.prod"

cd $PROJECT_DIR

echo "📦 1. Mise à jour du code source..."
git pull origin main

echo "🐍 2. Activation de l'environnement virtuel..."
source $VENV_DIR/bin/activate

echo "📚 3. Installation des dépendances..."
pip install -r requirements.txt --quiet

echo "🗃️  4. Migrations de la base de données..."
python manage.py migrate --settings=$SETTINGS --no-input

echo "🗂️  5. Collecte des fichiers statiques..."
python manage.py collectstatic --settings=$SETTINGS --no-input --clear

echo "🔍 6. Vérification de la configuration..."
python manage.py check --settings=$SETTINGS --deploy

echo "🔄 7. Redémarrage de Gunicorn..."
sudo systemctl restart autoplateforme

echo "🔄 8. Rechargement de Nginx..."
sudo systemctl reload nginx

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ✅ Déploiement terminé avec succès !"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"