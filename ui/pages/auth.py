"""
BasketStats Pro - Página de Autenticación
==========================================
Login y registro de usuarios.
"""

import streamlit as st
from auth import auth_service
from auth.session import set_user


def render_auth_page():
    """
    Renderiza la página de autenticación (Login/Register).
    """
    st.set_page_config(
        page_title="BasketStats Pro - Login",
        page_icon="🏀",
        layout="centered"
    )
    
    # Header centrado
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0;">
            <h1 style="font-size: 4rem; margin: 0;">🏀</h1>
            <h1 style="margin: 0.5rem 0;">BasketStats Pro</h1>
            <p style="color: gray;">Análisis inteligente de estadísticas de baloncesto</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Tabs para Login/Register
    tab_login, tab_register = st.tabs(["🔐 Iniciar Sesión", "📝 Registrarse"])
    
    with tab_login:
        render_login_form()
    
    with tab_register:
        render_register_form()
    
    # Footer
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0; color: gray;">
            <hr>
            <small>BasketStats Pro v2.0 - Potenciado por IA</small>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_login_form():
    """
    Renderiza el formulario de login.
    """
    with st.form("login_form"):
        st.subheader("Accede a tu cuenta")
        
        email = st.text_input(
            "Email",
            placeholder="tu@email.com",
            key="login_email"
        )
        
        password = st.text_input(
            "Contraseña",
            type="password",
            placeholder="••••••••",
            key="login_password"
        )
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            submit = st.form_submit_button(
                "Iniciar Sesión",
                type="primary",
                use_container_width=True
            )
        
        with col2:
            st.form_submit_button(
                "¿Olvidaste tu contraseña?",
                disabled=True,
                use_container_width=True
            )
        
        if submit:
            if not email or not password:
                st.error("Por favor, completa todos los campos")
                return
            
            with st.spinner("Iniciando sesión..."):
                user, error = auth_service.sign_in(email, password)
                
                if user:
                    set_user(user)
                    st.success(f"¡Bienvenido, {user.display_name or user.email}!")
                    st.rerun()
                else:
                    st.error(error)


def render_register_form():
    """
    Renderiza el formulario de registro.
    """
    with st.form("register_form"):
        st.subheader("Crea tu cuenta")
        
        display_name = st.text_input(
            "Nombre",
            placeholder="Tu nombre",
            key="register_name"
        )
        
        email = st.text_input(
            "Email",
            placeholder="tu@email.com",
            key="register_email"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            password = st.text_input(
                "Contraseña",
                type="password",
                placeholder="Mínimo 6 caracteres",
                key="register_password"
            )
        
        with col2:
            password_confirm = st.text_input(
                "Confirmar Contraseña",
                type="password",
                placeholder="Repite la contraseña",
                key="register_password_confirm"
            )
        
        terms = st.checkbox(
            "Acepto los términos y condiciones",
            key="accept_terms"
        )
        
        submit = st.form_submit_button(
            "Crear Cuenta",
            type="primary",
            use_container_width=True
        )
        
        if submit:
            # Validaciones
            if not email or not password or not display_name:
                st.error("Por favor, completa todos los campos")
                return
            
            if password != password_confirm:
                st.error("Las contraseñas no coinciden")
                return
            
            if len(password) < 6:
                st.error("La contraseña debe tener al menos 6 caracteres")
                return
            
            if not terms:
                st.error("Debes aceptar los términos y condiciones")
                return
            
            with st.spinner("Creando cuenta..."):
                user, error = auth_service.sign_up(email, password, display_name)
                
                if user:
                    st.success("¡Cuenta creada! Revisa tu email para confirmar tu cuenta.")
                    st.info("Una vez confirmado, podrás iniciar sesión.")
                else:
                    st.error(error)


def render_user_menu(user):
    """
    Renderiza el menú de usuario en el sidebar.
    
    Args:
        user: Usuario autenticado
    """
    from auth.session import logout
    
    st.markdown(f"""
    <div style="text-align: center; padding: 0.5rem; background: #262730; border-radius: 10px;">
        <p style="margin: 0;">👤 {user.display_name or user.email}</p>
        <small style="color: gray;">{user.email}</small>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🚪 Cerrar Sesión", use_container_width=True):
        logout()
