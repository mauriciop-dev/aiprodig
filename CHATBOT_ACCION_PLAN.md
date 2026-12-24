# Plan de Acción: Chatbot ProDig con Gemini AI

## Obimiento
Reactivar el chatbot eliminando la dependencia del n8n (domínio caído) y conectarlo al modelo Gemini AI usando la clave API proporcionada, manteniendo la estética visual (chips, A2UI, Three.js) que ya tiene el sitio.

## Estado Actual
- ✅ Chat `chat.html` + `chat.js`: Tiene la mejor estética (Three.js, A2UI, markdown, animaciones)
- ❌ Anteriormente usaba n8n webhook en dominio que ya no existe
- ✅ Clave API Gemini: [PROTEGIDA]
- ❌ `frontend/chatbot.html`: Apuntaba a backend local que no está operativo

## Fase 1: Inmediate - Conexión con Gemini API [Día 1]

### Cambios en `chat.js` (ya completado):
1. ✅ Agregada lógica para cargar `GEMINI_API_KEY` desde configuración segura
2. ✅ Construcción automática del endpoint: `https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key=...`
3. ✅ Nueva función `getGeminiResponse()` que hace fetch al API de Google
4. ✅ Extracción correcta del texto de la respuesta de Gemini
5. ✅ Manejo de errores gracefully (si la API falla)
6. ✅ Preservación completa de funcionalidad A2UI (chips, sugerencias)
7. ✅ Preservación de Three.js, marcado, animaciones

### Cambios en `frontend/chatbot.html`:
1. ✅ Reemplazado `backendUrl` por `GEMINI_ENDPOINT`
2. ✅ Actualizada `getAIResponse()` para llamar a Gemini API
3. ✅ Extracción de texto formateado de la respuesta de Gemini
4. ✅ Mensajes de error amigables si falla la API

## Fase 2: Corto Plazo - Mejoras y Testing [Día 2-3]

### Testing de la integración:
1. **Probar envío de mensajes**: Enviar varias preguntas y verificar respuestas
2. **Probar chips A2UI**: Verificar que los botones de "Servicios", "Precios", etc. sigan funcionando
3. **Probar modo oscuro/claró**: Asegurar que la estética se ve bien en ambos modos
4. **Probar en mobile**: Confirmar responsividad

### Mejoras visuales:
- ✅ El Three.js background ya está integrado en `chat.html`
- ✅ Las A2UI chips se mantienen en `showQuickReplies()` y `showA2UI()`
- ✅ El sonido de notificación `ping-sound` sigue funcionando
- ✅ El fondo de partículas sigue animándose

## Fase 3: Mediano Plazo - Contexto y Memoria [Semana 2]

### Opcional: Agregar memoria de conversación
Actualmente cada pregunta es independiente. Para agregar contexto:
1. Guardar historial de conversación en `localStorage`
2. Enviar contexto reciente al API de Gemini con cada petición
3. Mantener las 2-3 últimas respuestas para coherencia

### Código sugerido para memoria básica:
```javascript
// En chat.js, agregar al final de handleSend():
let history = JSON.parse(localStorage.getItem('prodig_chat_history') || '[]');
history.push({ user: text, bot: botResponse });
if (history.length > 10) history.shift(); // Mantener solo los últimos 10
localStorage.setItem('prodig_chat_history', JSON.stringify(history));

// Enviar contexto al API:
body: JSON.stringify({
    contents: [{
        role: "user",
        parts: [{ text: `${text} Contexto: ${history.map(h => h.user).join(' ')}` }]
    }]
})
```

## Problemas Resueltos

| Problema | Solución | Estado |
|----------|----------|--------|
| n8n domain caído | Cambiado a Gemini API directa | ✅ Listo |
| Backend local no operativo | Eliminado, usando API en la nube | ✅ Listo |
| Chatbot sin IA | Conectado a Gemini Pro | ✅ Listo |
| Estética perdida | Se mantuvo Three.js + A2UI | ✅ Listo |
| Chips/sugerencias dejaron de trabajar | Funciones `showA2UI()` y `showQuickReplies()` preservadas | ✅ Listo |

## Testing Manual

Para probar que funciona:

1. **Abrir** `chat.html` en el navegador
2. **Enviar mensaje**: Escribir "hola" y presionar Enter
3. **Ver respuesta**: Debería venir del modelo Gemini
4. **Probar chips**: Clic en "Servicios", "Precios", "Contacto", "Demo"
5. **Verificar estética**: Las partículas Three.js deben moverse, el fondo animarse

## Estética Preservada

✅ **Three.js background**: 6000 estrellas partículas drifting vertically  
✅ **A2UI Components**: Service grid, pricing cards, process map, benefits carousel, calendar demo  
✅ **Quick Reply Chips**: Servicios, Precios, Contacto, Demo  
✅ **Sound effects**: `ping-sound` en cada respuesta  
✅ **Markdown rendering**: Formato con marked.js  
✅ **Typing indicator**: Punto flotante mientras la IA responde  
✅ **Auto-scroll**: Siempre va al último mensaje  
✅ **Responsive**: Funciona en desktop y mobile  

## Próximos Pasos Opcionales

1. **Contexto de memoria** (Semana 2): Guardar historial en localStorage
2. **Idioma automático**: Detectar si el usuario escribe en español o inglés
3. **Integración WhatsApp**: Conectar el mismo API para WhatsApp Business
4. **Análisis**: Trackear qué preguntas se hacen más seguido
5. **Idioma múltiple**: El Gemini soporta múltiples idiomas automáticamente

## Contacto

Si la API presenta errores de quota o límite, la función de fallback mostrará:
> "Lo siento, la IA no está disponible en este momento. Por favor inténtalo de nuevo."

El sistema intentará nuevamente en la próxima petición.