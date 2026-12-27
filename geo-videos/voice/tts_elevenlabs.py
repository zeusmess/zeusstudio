"""Voice lines for one episode with the ElevenLabs API.
usage: ELEVENLABS_API_KEY=... python3 voice/tts_elevenlabs.py <slug> [--voice VOICE_ID]
Reads voice/scripts/<slug>.json ({"story": [[t, text], ...]}) and writes voice/lines/<slug>/00.mp3, 01.mp3, ...
Existing files are kept (delete one to redo that line)."""
import json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
slug = sys.argv[1]
voice = sys.argv[sys.argv.index('--voice') + 1] if '--voice' in sys.argv else os.environ.get('ELEVEN_VOICE_ID', 'HHqFol5XDXIv6VsJiEGS')
key = os.environ.get('ELEVENLABS_API_KEY') or sys.exit('set ELEVENLABS_API_KEY first (ElevenLabs > Profile > API keys)')
lines = json.load(open(os.path.join(HERE, 'scripts', f'{slug}.json')))['story']
out = os.path.join(HERE, 'lines', slug); os.makedirs(out, exist_ok=True)
for j, (_, text) in enumerate(lines):
    p = os.path.join(out, f'{j:02d}.mp3')
    if os.path.exists(p): continue
    body = json.dumps({'text': text, 'model_id': 'eleven_multilingual_v2',
                       'voice_settings': {'stability': .45, 'similarity_boost': .8, 'style': .35}}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128', body,
                                 {'xi-api-key': key, 'Content-Type': 'application/json'})
    open(p, 'wb').write(urllib.request.urlopen(req).read()); print('ok', p)
