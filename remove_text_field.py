import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'style_evaluation.settings')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.db import connection

def remove_text_field():
    with connection.cursor() as cursor:
        try:
            # Supprimer le champ 'text' s'il existe
            cursor.execute("ALTER TABLE api_comment DROP COLUMN IF EXISTS text;")
            print("✅ Champ 'text' supprimé avec succès")
            
            # Vérifier la structure finale
            cursor.execute("""
                SELECT column_name, data_type, is_nullable 
                FROM information_schema.columns 
                WHERE table_name = 'api_comment' 
                ORDER BY ordinal_position;
            """)
            
            columns = cursor.fetchall()
            print("\n📋 Structure finale de api_comment:")
            for col in columns:
                print(f"  - {col[0]} ({col[1]}) - NULL: {col[2]}")
                
        except Exception as e:
            print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    remove_text_field()
