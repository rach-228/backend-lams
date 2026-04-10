import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'style_evaluation.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.db import connection

def fix_comment_table():
    with connection.cursor() as cursor:
        try:
            # Supprimer le champ 'text' s'il existe
            cursor.execute("ALTER TABLE api_comment DROP COLUMN IF EXISTS text;")
            print("✅ Champ 'text' supprimé avec succès")
        except Exception as e:
            print(f"ℹ️ Erreur (normal si champ n'existe pas): {e}")
        
        # Vérifier les champs restants
        cursor.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'api_comment' 
            ORDER BY ordinal_position;
        """)
        
        columns = cursor.fetchall()
        print("\n📋 Structure actuelle de api_comment:")
        for col in columns:
            print(f"  - {col[0]} ({col[1]})")

if __name__ == "__main__":
    fix_comment_table()
