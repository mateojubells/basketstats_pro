"""
BasketStats Pro - Servicio de Autenticación
=============================================
Gestión de usuarios con Supabase Auth.
"""

from typing import Optional, Tuple
from dataclasses import dataclass

# Intentar importar gotrue, usar Exception genérico si no está disponible
try:
    from gotrue.errors import AuthApiError
except ImportError:
    AuthApiError = Exception  # type: ignore

from database.connection import get_supabase_client


@dataclass
class User:
    """Representa un usuario autenticado."""
    id: str
    email: str
    display_name: Optional[str] = None


class AuthService:
    """
    Servicio de autenticación con Supabase.
    """
    
    def __init__(self):
        self._client = None
    
    @property
    def client(self):
        """Lazy loading del cliente Supabase."""
        if self._client is None:
            self._client = get_supabase_client()
        return self._client
    
    def sign_up(
        self, 
        email: str, 
        password: str,
        display_name: Optional[str] = None
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        Registra un nuevo usuario.
        
        Args:
            email: Email del usuario
            password: Contraseña
            display_name: Nombre para mostrar
        
        Returns:
            Tupla (User, None) si éxito, o (None, error_message) si falla
        """
        try:
            response = self.client.auth.sign_up({
                "email": email,
                "password": password,
                "options": {
                    "data": {
                        "display_name": display_name or email.split("@")[0]
                    }
                }
            })
            
            if response.user:
                return User(
                    id=response.user.id,
                    email=response.user.email,
                    display_name=display_name
                ), None
            
            return None, "No se pudo crear el usuario"
            
        except AuthApiError as e:
            return None, self._parse_auth_error(e)
        except Exception as e:
            return None, f"Error inesperado: {str(e)}"
    
    def sign_in(
        self, 
        email: str, 
        password: str
    ) -> Tuple[Optional[User], Optional[str]]:
        """
        Inicia sesión con email y contraseña.
        
        Args:
            email: Email del usuario
            password: Contraseña
        
        Returns:
            Tupla (User, None) si éxito, o (None, error_message) si falla
        """
        try:
            response = self.client.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            
            if response.user:
                user_meta = response.user.user_metadata or {}
                return User(
                    id=response.user.id,
                    email=response.user.email,
                    display_name=user_meta.get("display_name")
                ), None
            
            return None, "Credenciales inválidas"
            
        except AuthApiError as e:
            return None, self._parse_auth_error(e)
        except Exception as e:
            return None, f"Error inesperado: {str(e)}"
    
    def sign_out(self) -> bool:
        """
        Cierra la sesión del usuario actual.
        
        Returns:
            True si éxito
        """
        try:
            self.client.auth.sign_out()
            return True
        except Exception:
            return False
    
    def get_session(self) -> Optional[User]:
        """
        Obtiene el usuario de la sesión actual.
        
        Returns:
            User si hay sesión activa, None si no
        """
        try:
            response = self.client.auth.get_session()
            
            if response and response.user:
                user_meta = response.user.user_metadata or {}
                return User(
                    id=response.user.id,
                    email=response.user.email,
                    display_name=user_meta.get("display_name")
                )
            
            return None
        except Exception:
            return None
    
    def refresh_session(self) -> Optional[User]:
        """
        Refresca la sesión del usuario.
        
        Returns:
            User actualizado o None
        """
        try:
            response = self.client.auth.refresh_session()
            
            if response and response.user:
                user_meta = response.user.user_metadata or {}
                return User(
                    id=response.user.id,
                    email=response.user.email,
                    display_name=user_meta.get("display_name")
                )
            
            return None
        except Exception:
            return None
    
    def _parse_auth_error(self, error: Exception) -> str:
        """
        Parsea errores de autenticación a mensajes amigables.
        """
        message = str(error).lower()
        
        if "email" in message and "already" in message:
            return "Este email ya está registrado"
        elif "invalid" in message and "credentials" in message:
            return "Email o contraseña incorrectos"
        elif "password" in message:
            return "La contraseña debe tener al menos 6 caracteres"
        elif "rate" in message:
            return "Demasiados intentos. Espera un momento"
        else:
            return f"Error de autenticación: {error}"


# Instancia global
auth_service = AuthService()
