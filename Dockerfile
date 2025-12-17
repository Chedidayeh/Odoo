# Dockerfile pour Odoo avec Gemini
# Basé sur l'image Odoo officielle

FROM odoo:18

# Installer les dépendances système
RUN apt-get update && apt-get install -y \
    python3-pip \
    git \
    && rm -rf /var/lib/apt/lists/*

# Installer google-generativeai
RUN pip install google-generativeai>=0.4.0

# Copier les addons personnalisés
COPY ./addons /mnt/extra-addons

# Définir le répertoire de travail
WORKDIR /mnt/extra-addons

# Les scripts d'entrypoint d'Odoo seront utilisés par défaut
