import streamlit as st
from groq import Groq

# Configuración de la página
st.set_page_config(
    page_title="Bot de Historia y Cultura General", 
    page_icon="🌍", 
    layout="centered"
)

st.title("🌍 Bot de Cultura General e Historia Mundial")
st.write("Desarrollado con Streamlit y el modelo Llama 3.3 70B vía Groq.")

# Configuración en la barra lateral
with st.sidebar:
    st.header("Configuración de API")
    # Entrada segura para el API Key
    api_key = st.text_input("Ingresa tu API Key de GROQ:", type="password")
    st.markdown("---")
    st.markdown("**Modelo empleado:**")
    st.code("llama-3.3-70b-versatile")
    st.markdown("---")
    st.info("El historial de chat se mantendrá activo mientras no recargues la pestaña.")

# Inicializar el historial de chat en session_state
if "messages" not in st.session_state:
    # Se configura un system prompt para delimitar el comportamiento del LLM
    st.session_state.messages = [
        {
            "role": "system", 
            "content": "Eres un experto erudito en cultura general e historia mundial. Responde a las preguntas de manera clara, precisa, educativa y entretenida. Si te preguntan algo fuera de estos temas, guía amablemente la conversación de vuelta a la historia o la cultura."
        }
    ]

# Mostrar mensajes previos en la interfaz (omitiendo el system prompt interno)
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Capturar la entrada del usuario
if prompt := st.chat_input("Pregunta sobre historia, eventos históricos, arte o cultura..."):
    
    # Validar que exista el API Key antes de continuar
    if not api_key:
        st.warning("⚠️ Por favor, ingresa tu API Key de GROQ en la barra lateral para poder interactuar.")
        st.stop()
        
    # Añadir y mostrar el mensaje del usuario
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Conectar con Groq y generar respuesta
    try:
        client = Groq(api_key=api_key)
        
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            # Llamada a la API con streaming
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=st.session_state.messages,
                temperature=0.7, # Creatividad balanceada para historia
                max_tokens=1024,
                stream=True
            )
            
            # Procesar y renderizar la respuesta en tiempo real
            for chunk in response:
                if chunk.choices[0].delta.content is not None:
                    full_response += chunk.choices[0].delta.content
                    message_placeholder.markdown(full_response + "▌")
            
            # Limpiar el cursor de carga al finalizar
            message_placeholder.markdown(full_response)
            
        # Almacenar la respuesta final del asistente en el historial
        st.session_state.messages.append({"role": "assistant", "content": full_response})
        
    except Exception as e:
        st.error(f"Ocurrió un error en la conexión con la API: {e}")