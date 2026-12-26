---
name: feedback-mass-radius-units
description: Which mass and radius units each kind of world uses on content pages.
metadata:
  type: feedback
---

On 2026-12-26 the user noticed that pages mixed Earth, Jupiter, solar and other units, and chose the rule for giants: "Jupiter first, Earth in parentheses: 3.8 M♃ (1,208 M⊕)".

**Why:** the unit used to depend on which system a page belonged to, not on the kind of world.
**How to apply:**
- Gas giants (about 60 M⊕ and up) and brown dwarfs: M♃ and R♃ first, Earth units in parentheses.
- Rocky planets, ice giants, mini-Neptunes, dwarf planets: M⊕ and R⊕ first; kg and km in parentheses if given.
- Moons: M⊕ first, lunar masses in parentheses. Moon tables give radii in km.
- Stars and black holes: M☉ and R☉.
- The Earth symbol is ⊕, never 🜨.
- Exceptions that stay in Earth units: page properties (`mass_earth`, `radius_earth`), `List of Planets.md`, comparison tables with an Earth-unit column, and the Sol System pages. Brown dwarf properties use `mass_sun` and `radius_sun`.
- Conversions: 1 M♃ = 317.83 M⊕; R♃ = 71,492 km (equatorial) = 11.22 R⊕; 1 lunar mass = 0.0123 M⊕.
