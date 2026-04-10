#!/usr/bin/env python
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'style_evaluation.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.db import connection

def fix_comment_field():
    """Corrige le problème de champ text vs content dans api_comment"""
    
    with connection.cursor() as cursor:
        # Vérifier si le champ 'text' existe encore
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'api_comment' AND column_name = 'text';
        """)
        
        text_field_exists = cursor.fetchone()
        
        if text_field_exists:
            print("✅ Champ 'text' trouvé, suppression en cours...")
            
            # Supprimer le champ 'text' s'il existe
            cursor.execute("ALTER TABLE api_comment DROP COLUMN text;")
            print("✅ Champ 'text' supprimé avec succès")
        else:
            print("✅ Champ 'text' n'existe pas, tout est bon")
        
        # Vérifier que 'content' existe bien
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'api_comment' AND column_name = 'content';
        """)
        
        content_field_exists = cursor.fetchone()
        
        if content_field_exists:
            print("✅ Champ 'content' existe bien")
        else:
            print("❌ Champ 'content' manquant, problème !")
    
    print("🎯 Correction terminée !")

if __name__ == "__main__":
    fix_comment_field()
