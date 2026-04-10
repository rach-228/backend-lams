#!/usr/bin/env python
import os, sys, django
sys.path.append('C:/Users/rachc/style_evaluation')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.db import connection

print("AJOUT DU CHAMP MANQUANT detected_style")

try:
    with connection.cursor() as cursor:
        # Vérifier si le champ existe déjà
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'api_evaluation' 
            AND column_name = 'detected_style'
        """)
        result = cursor.fetchone()
        
        if result:
            print("Le champ detected_style existe déjà dans la BDD")
        else:
            print("Ajout du champ detected_style...")
            cursor.execute("""
                ALTER TABLE api_evaluation 
                ADD COLUMN detected_style VARCHAR(50) NULL
            """)
            print("Champ detected_style ajouté avec succès")
            
except Exception as e:
    print(f"Erreur: {e}")

print("Terminé")
