# Quantum Cube Avatar

A mood-driven avatar made of 1000 rough coal blocks, with a glowing pixel face. It assembles itself,
never quite sits still, and comes apart a little when it gets agitated. One HTML file, raw WebGL2, no
dependencies, with a chat front-end for a local language model.

![The cube in its neutral mood](docs/hero.jpg)

## Features

- 1000 separately simulated blocks, each with its own scratches and imperfections
- 5 second self-assembly, then a subtle unstable "quantum" jitter
- Glowing face that lights the surrounding blocks, bloom, soft shadow and glitch effects
- 15 moods and 8 gestures, controlled through a JavaScript API or `postMessage`
- Chat where the model picks its own mood, strength and gestures
- Pictures, text files and code files as attachments

![Self-assembly](docs/assembly.jpg)

## Moods

| Happy | LOL | Nerd | Love |
|:---:|:---:|:---:|:---:|
| ![Happy](docs/mood-happy.jpg) | ![LOL](docs/mood-lol.jpg) | ![Nerd](docs/mood-nerd.jpg) | ![Love](docs/mood-love.jpg) |
| **Sad** | **Angry** | **Overwhelmed** | **Sleeping** |
| ![Sad](docs/mood-sad.jpg) | ![Angry](docs/mood-angry.jpg) | ![Overwhelmed](docs/mood-overwhelmed.jpg) | ![Sleeping](docs/mood-sleeping.jpg) |

Also: `neutral`, `excited`, `surprised`, `thinking`, `listening`, `confused` and `scared`.

Gestures: `nod`, `shake`, `bounce`, `spin`, `pulse`, `glitch`, `wink` and `laugh`.

## Quick start

**Avatar only:** open `quantum-cube.html` in a browser with WebGL2.

**With chat** you need:

- Python 3 (standard library only)
- A model server with an OpenAI-compatible API, by default at `http://127.0.0.1:8080`
- A vision-capable model, if you want to send pictures

```
python quantum-cube-server.py
```

Then open <http://127.0.0.1:8123>. On Windows you can double-click `StartAvatar.bat` instead.
If your server needs an API key, enter it under the connection settings.

The small Python server serves the page and forwards requests to the model, so the model server needs
no CORS setting. Use `--backend host:port` for another model server and `--port` for another port.

![Chat with a code file, in nerd mood](docs/chat.jpg)

The mood and gesture buttons are meant for demos and are hidden by default. Press **H** or the button
at the top left to show them. **Shift+H** hides everything.

### Other devices on your network

```
python quantum-cube-server.py --lan
```

Or double-click `StartAvatar-LAN.bat`, then open one of the addresses it prints. This uses plain HTTP,
so keys, messages and files are not encrypted. Use it only on a network you trust.

## Using the avatar in your own project

```js
QuantumCube.setMood('angry', { intensity: 0.8, duration: 4 });
QuantumCube.gesture('nod');
QuantumCube.speak('Hello there!');          // talking mouth
QuantumCube.setBackground('transparent');   // 'sky', 'dark' or 'transparent'
QuantumCube.on('moodchange', e => console.log(e.mood));
```

### Embed in an iframe

```html
<iframe id="cube" src="quantum-cube.html?embed=1&bg=transparent"></iframe>
<script>
  const cube = document.getElementById('cube');
  cube.onload = () => cube.contentWindow.postMessage({ type: 'qcube', cmd: 'setMood', args: ['happy'] }, '*');
</script>
```

Add `&parent=https://your.site` to accept commands from that origin only.

### Connect a language model

```js
const systemPrompt = QuantumCube.getInstructions();   // teaches the model the avatar
// while the reply streams in, pass everything received so far
const cleanText = QuantumCube.readReply(replySoFar, isFinished);
```

The model writes tags such as `[happy:0.6]` or `[wink]`. `readReply` acts on them and removes them
from the text, leaving code blocks untouched.

The full API is listed at the top of `quantum-cube.html`.

## Tested with

Chrome on Windows with an RTX 4070 Super, and a local Qwen model served by Strata. Safari, Firefox,
macOS and mid-range GPUs have not been tested yet. Rendering resolution drops automatically if the
frame rate gets low.
