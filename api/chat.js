export default async function handler(req, res) {
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  const { message } = req.body;
  const apiKey = process.env.NEXT_PUBLIC_GEMINI_API_KEY || process.env.GEMINI_API_KEY;

  if (!apiKey) {
    return res.status(500).json({ error: 'Gemini API key not configured on server (check Vercel Environment Variables)' });
  }

  try {
    // Usamos gemini-1.5-flash que es el modelo actual recomendado y más estable
    const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=${apiKey}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        contents: [{ role: 'user', parts: [{ text: message }] }]
      })
    });

    const data = await response.json();
    
    if (data.error) {
      console.error('Gemini API Error details:', data.error);
      return res.status(500).json({ error: data.error.message || 'Error from Gemini API' });
    }
    
    if (data.candidates && data.candidates[0]?.content?.parts?.[0]?.text) {
      return res.status(200).json({ text: data.candidates[0].content.parts[0].text });
    }

    return res.status(200).json({ text: "Respuesta recibida de la IA, pero sin contenido legible." });
  } catch (error) {
    console.error('Error calling Gemini serverless function:', error);
    return res.status(500).json({ error: error.message || 'Failed to communicate with AI model' });
  }
}
