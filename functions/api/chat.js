export async function onRequestOptions() {
  return new Response(null, {
    status: 204,
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
    },
  });
}

export async function onRequestPost(context) {
  const headers = {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*',
  };

  try {
    const body = await context.request.json();
    const message = body?.message || body?.chatInput;

    if (!message) {
      return new Response(JSON.stringify({ error: 'Missing message' }), {
        status: 400,
        headers,
      });
    }

    const apiKey =
      context.env.GEMINI_API_KEY || context.env.NEXT_PUBLIC_GEMINI_API_KEY;

    if (!apiKey) {
      return new Response(
        JSON.stringify({
          error: 'GEMINI_API_KEY no configurada en Cloudflare Pages',
        }),
        { status: 500, headers }
      );
    }

    const response = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=${apiKey}`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          contents: [{ role: 'user', parts: [{ text: message }] }],
        }),
      }
    );

    const data = await response.json();

    if (data.error) {
      console.error('Gemini API Error details:', data.error);
      return new Response(
        JSON.stringify({ error: data.error.message || 'Error de Gemini API' }),
        { status: 500, headers }
      );
    }

    const text =
      data.candidates?.[0]?.content?.parts?.[0]?.text ||
      'Respuesta recibida de la IA, pero sin contenido legible.';

    return new Response(JSON.stringify({ text, output: text }), {
      status: 200,
      headers,
    });
  } catch (error) {
    console.error('Error calling Gemini Pages Function:', error);
    return new Response(
      JSON.stringify({ error: error.message || 'Error interno en /api/chat' }),
      { status: 500, headers }
    );
  }
}
