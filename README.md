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
- Free-form sculpting and movement, designed by the model itself
- Custom pixel faces and accessories (ears, hats, wings), also designed by the model
- Pictures, text files and code files as attachments
- A scripted [demo show](#demo-show) that needs no model

![Self-assembly](docs/assembly.jpg)

## Moods

| Happy | LOL | Nerd | Love |
|:---:|:---:|:---:|:---:|
| ![Happy](docs/mood-happy.jpg) | ![LOL](docs/mood-lol.jpg) | ![Nerd](docs/mood-nerd.jpg) | ![Love](docs/mood-love.jpg) |
| **Sad** | **Angry** | **Overwhelmed** | **Sleeping** |
| ![Sad](docs/mood-sad.jpg) | ![Angry](docs/mood-angry.jpg) | ![Overwhelmed](docs/mood-overwhelmed.jpg) | ![Sleeping](docs/mood-sleeping.jpg) |

Also: `neutral`, `excited`, `surprised`, `thinking`, `listening`, `confused` and `scared`.

Gestures: `nod`, `shake`, `bounce`, `spin`, `pulse`, `glitch`, `wink` and `laugh`.

## Sculpting and movement

The model can rebuild the blocks into its own shapes and choreograph its own movements. Both of
these were designed by the local Qwen model:

| "Can you sculpt a tree for me?" | "Now a rocket taking off, and make it fly!" |
|:---:|:---:|
| ![A sculpted tree](docs/sculpt-tree.jpg) | ![A sculpted rocket](docs/sculpt-rocket.jpg) |

It writes simple build commands (`box`, `ball`, `line`, `dot`, `cut`, `mirror` or rows of pixel art)
on a 15×15×15 grid, and timed steps for movement:

```
[sculpt]
box 6 0 6 8 3 8 brown
ball 7 8 7 4 green
dot 7 12 7 white
[/sculpt]
[move]
step 0.4 x=-6 y=5 roll=20
step 1 x=0 y=0 roll=0 turn=360
[/move]
```

A quick reply tends to give crude shapes, so the chat then asks the model to redo a sculpture with
thinking turned on, which takes about a minute. Press **Stop** to keep the first version, or turn this
off under the connection settings. Results vary: not every shape is recognisable.

The same is available from code with `QuantumCube.sculpt()`, `clearSculpture()`, `move()` and
`stopMoving()`.

## Faces and accessories

Without leaving its cube shape, the model can draw its own 10×10 face and wear things:

```
[face pink]
..........
.##....##.
####..####
.##....##.
..........
..........
.#......#.
..#....#..
...####...
..........
[/face]
[deco]
art 4 7
.x......x.
xkx....xkx
xkkx..xkkx
end
[/deco]
```

A face lasts until your next message. Accessories stay until they are replaced, removed with
`[deco][/deco]`, or the cube is sculpted. From code: `QuantumCube.setFace()`, `clearFace()`,
`decorate()` and `clearDecorations()`.

| Cat ears and a custom face | A top hat |
|:---:|:---:|
| ![Cat ears](docs/deco-ears.jpg) | ![Top hat](docs/deco-hat.jpg) |

## Demo show

A two-minute scripted performance of what the avatar can do: moods, custom faces, dress-up, painted
3D scenes, animation and choreography. It needs no model or server. It was written by GitHub
Copilot, not by the local model, to show what a capable artist can do with the same tags.

| A sunset with depth | A flapping butterfly | A swimming clownfish |
|:---:|:---:|:---:|
| ![Sunset](docs/demo-sunset.jpg) | ![Butterfly](docs/demo-butterfly.jpg) | ![Clownfish](docs/demo-fish.jpg) |

Open `quantum-cube.html?demo=1`, or press **D** in the page (on a phone: **Show controls**, then
**Demo show**). Use `?demo=loop` to repeat it, for example on a display, and add `&embed=1` to hide
the chat and controls. **D** or **Esc** stops it.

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

### Cloud models

The local server is the default. You can also pick **OpenAI**, **Anthropic Claude**, **Google Gemini**,
**Groq**, **Mistral**, **OpenRouter**, **DeepSeek**, **xAI** or **Together AI** under **Model service**
in the connection settings, then enter your API key and a model name. This works from the plain HTML
file, without the Python server.

Only Groq and Gemini have been tried with a real key. The others were checked only as far as the
provider rejecting a fake key, so their default model names and request settings are untested.

- Your messages and attachments are sent to the provider.
- Read the provider's terms first. The [Gemini API](https://ai.google.dev/gemini-api/terms), for
  example, may not be used in apps that people under 18 are likely to use.
- The key is typed into the page, and **Remember key** stores it in the browser. Never put a key in the
  HTML file itself. Each new tab starts on the local server again.
- Free tiers have tight limits. If the detailed second pass makes sculptures worse or hits a limit,
  untick **Redo sculptures in more detail**.

To keep a key out of the browser, the Python server can add it instead. Put it in a file ending in
`.key` (git ignores these), then start a second copy on its own port and leave **Model service** on
**Local server**:

```
python quantum-cube-server.py --port 8124 --model openai/gpt-oss-120b --key-file groq.key --backend https://api.groq.com/openai/v1
python quantum-cube-server.py --port 8124 --model gemini-3.5-flash-lite --key-file gemini.key --backend https://generativelanguage.googleapis.com/v1beta/openai
```

Open <http://127.0.0.1:8124>. A key file cannot be combined with `--lan`.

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

The model writes tags such as `[happy:0.6]` or `[wink]`, and `[sculpt]`, `[deco]`, `[face]` or `[move]` blocks.
`readReply` acts on them and removes them from the text, leaving code blocks untouched.

The full API is listed at the top of `quantum-cube.html`.

## Tested with

Chrome on Windows with an RTX 4070 Super, and a local Qwen model served by Strata. Safari, Firefox,
macOS and mid-range GPUs have not been tested yet. Rendering resolution drops automatically if the
frame rate gets low.
