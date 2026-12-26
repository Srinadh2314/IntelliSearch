"""Original moonlit botanical artwork for the SearchIQ header."""

import base64
import random


def garden_art():
    rng = random.Random(17)
    plants = []
    # Layered stems grow in from the edges of the illustration.
    for x, y, angle, scale, shade in [
        (12, 325, 32, 1.0, "#244b37"), (80, 340, 18, .9, "#315d42"),
        (160, 340, -12, .7, "#315d42"), (600, 330, -32, 1.2, "#315d42"),
        (560, 340, -12, .85, "#49734d"), (630, 220, -35, .8, "#315d42"),
        (610, -30, 155, 1.0, "#244b37"), (460, -35, 175, .65, "#315d42"),
        (325, -45, 193, .65, "#244b37"), (50, -40, 155, .65, "#244b37"),
    ]:
        leaves = []
        for level in range(1, 7):
            height = -level * 21
            for side in (-1, 1):
                rotation = side * (48 + rng.randrange(12))
                size = .8 + rng.random() * .35
                leaves.append(
                    f'<use href="#leaf" transform="translate({level * 1.6:.1f} {height}) '
                    f'rotate({rotation}) scale({size:.2f})"/>'
                )
        plants.append(
            f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})" fill="{shade}">'
            '<path d="M0 0 Q18 -65 10 -145" fill="none" stroke="#527957" stroke-width="1.6"/>'
            + "".join(leaves) + '</g>'
        )
    lights = []
    for _ in range(52):
        x, y = rng.randrange(12, 610), rng.randrange(12, 310)
        r = rng.choice([1, 1.5, 2, 2.5])
        delay = rng.randrange(0, 50) / 10
        lights.append(f'<circle class="firefly" style="animation-delay:-{delay}s" '
                      f'cx="{x}" cy="{y}" r="{r}" fill="#c7f5a2" opacity=".7"/>')
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 320" preserveAspectRatio="xMidYMid slice">
      <defs>
        <style>
          .firefly { animation: shimmer 5s ease-in-out infinite alternate; }
          @keyframes shimmer { from { opacity:.25; } to { opacity:.9; } }
          @media (prefers-reduced-motion: reduce) { .firefly { animation:none; } }
        </style>
        <radialGradient id="mist"><stop stop-color="#315f46"/><stop offset="1" stop-color="#101d16" stop-opacity="0"/></radialGradient>
        <radialGradient id="moon"><stop stop-color="#d8edba"/><stop offset="1" stop-color="#82ad83"/></radialGradient>
        <filter id="glow" x="-60%" y="-80%" width="220%" height="260%"><feGaussianBlur stdDeviation="7"/></filter>
        <g id="leaf">
          <path d="M0 0 Q-15 -13 0 -31 Q14 -15 0 0Z"/>
          <path d="M0 -1 Q-2 -14 0 -27" fill="none" stroke="#9cb98a" stroke-opacity=".32" stroke-width=".8"/>
        </g>
        <path id="ribbon" d="M112 246 C180 270 208 293 267 238 S366 117 422 147 S489 240 444 260 S383 243 368 228"/>
      </defs>
      <ellipse cx="347" cy="150" rx="300" ry="175" fill="url(#mist)" opacity=".75"/>
      <circle cx="454" cy="67" r="42" fill="#9ccc87" opacity=".24" filter="url(#glow)"/>
      <circle cx="454" cy="67" r="29" fill="url(#moon)" opacity=".73"/>
      <circle cx="466" cy="59" r="27" fill="#17291d" opacity=".52"/>
      <g opacity=".85">""" + "".join(plants) + """</g>
      <g fill="none" stroke-linecap="round">
        <use href="#ribbon" stroke="#6fe8a3" stroke-width="16" opacity=".8" filter="url(#glow)"/>
        <use href="#ribbon" stroke="#69d99e" stroke-width="8" opacity=".8"/>
        <use href="#ribbon" stroke="#c9f5b9" stroke-width="2.5" opacity=".9"/>
      </g>
      <g>""" + "".join(lights) + "</g></svg>"
    return base64.b64encode(svg.encode()).decode()
