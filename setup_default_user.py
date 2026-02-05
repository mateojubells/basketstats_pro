#!/usr/bin/env python
"""
Setup Default User in Supabase
Crea el usuario por defecto necesario para que funcione la aplicación
"""

from config.settings import settings
from database.connection import get_cached_supabase_client

def setup_default_user():
    """Crea el usuario por defecto en Supabase."""
    
    try:
        client = get_cached_supabase_client()
        default_user_id = settings.app.default_user_id
        
        print(f"🔧 Configurando usuario predeterminado: {default_user_id}")
        
        # Verificar si la tabla users existe
        try:
            response = client.table("users").select("id").eq("id", default_user_id).execute()
            
            if response.data:
                print(f"✅ Usuario ya existe: {default_user_id}")
                return True
            
            # Insertar el usuario por defecto
            print(f"📝 Creando usuario: {default_user_id}")
            response = client.table("users").insert({
                "id": default_user_id,
                "email": "default@basketstats.local"
            }).execute()
            
            print(f"✅ Usuario creado exitosamente")
            return True
            
        except Exception as e:
            # Si la tabla no existe, intenta crearla
            print(f"⚠️ Tabla 'users' no encontrada. Creando...")
            
            # Esto fallará porque no tenemos permisos SQL directos desde Python
            # Pero informamos al usuario
            print("""
❌ Error: No se puede crear la tabla 'users' desde Python.

📋 Por favor, ejecuta en SQL Editor de Supabase:

```sql
CREATE TABLE users (
  id UUID PRIMARY KEY,
  email TEXT UNIQUE,
  created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO users (id, email) 
VALUES ('00000000-0000-0000-0000-000000000001', 'default@basketstats.local');
```
            """)
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    import sys
    success = setup_default_user()
    sys.exit(0 if success else 1)
