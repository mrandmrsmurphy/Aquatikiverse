---
type: "encyclopedia"
aliases:
  - "Stellar physics"
tags:
  - "aquatikiverse"
  - "encyclopedia"
  - "physics"
status: "draft"
cover: "Hertzsprung_Russell_ESO.png"
---

# Stars

![[images/Hertzsprung_Russell_ESO.png]]

*Hertzsprung–Russell diagram: stellar luminosity against surface temperature. The Sun and Thrírlitir’s stars are main-sequence stars. Credit: [ESO](https://www.eso.org/public/images/eso0728c/). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).*

## Summary

A star is a ball of gas held together by gravity and powered by nuclear fusion. Almost everything about a main-sequence star follows from its **mass**: heavier stars are hotter, far brighter and shorter-lived. The [[Sun]] is the reference star, and the three stars of [[Thrírlitir]] show how the range works.

## The main sequence

During most of its life a star fuses hydrogen into helium in its core and sits on the *main sequence*. Its mass sets its core temperature, which sets the fusion rate and so the luminosity. For stars similar to the Sun,

$$L \propto M^{3.5}$$

(roughly; the exponent is about 4 for heavier stars and 2.3 for the lightest). Since the fuel supply grows with $M$ while the burn rate grows as $M^{3.5}$, the **lifetime** scales as $M/L$. In solar units:

$$t \approx 10 \text{ Gyr} \times \frac{M}{L}$$

A star of 1.3 M☉ and 2.5 L☉ lasts about 5 Gyr, while a 0.4 M☉ red dwarf with 0.04 L☉ lasts many tens of billions of years or more.

## Spectral types

| Type | Temperature | Typical mass | Color |
| --- | --- | --- | --- |
| F | 6,000–7,500 K | 1.1–1.6 M☉ | yellow-white |
| G | 5,300–6,000 K | 0.9–1.1 M☉ | yellow (the Sun is G2) |
| K | 3,900–5,300 K | 0.6–0.9 M☉ | orange |
| M | 2,400–3,900 K | 0.08–0.6 M☉ | red |

A star's spectrum is close to a blackbody: its peak wavelength is

$$\lambda_\text{max} = \frac{2.898 \times 10^6 \text{ nm K}}{T}$$

so the Sun (5,772 K) peaks near 500 nm (green), a 3,800 K red dwarf near 760 nm and a 6,250 K F star near 460 nm. Hotter stars put proportionally more energy into ultraviolet, which matters for ozone and for life; cooler stars put more into the near-infrared.

Luminosity follows from radius and temperature:

$$L = 4 \pi R^2 \sigma T^4 \qquad \text{or} \qquad \frac{L}{L_\odot} = \left(\frac{R}{R_\odot}\right)^2 \left(\frac{T}{5772 \text{ K}}\right)^4$$

The [[Sun]] has $R$ = 695,700 km and $T$ = 5,772 K. Thrírlitir C (0.464 R☉, 3,800 K) gives 0.0405 L☉.

## Habitable zones

The distance at which a planet receives the same flux as Earth scales as $\sqrt{L}$, so a star's "Earth-like" distance in AU is

$$a \approx \sqrt{\frac{L}{L_\odot}}$$

The conservative habitable zone is a band around that distance (its inner edge set by a runaway-greenhouse limit, its outer edge by the limit of CO₂ greenhouse warming; about 0.95–1.68 AU for the Sun) and shifts with the star's spectrum. Faint red dwarfs have close, narrow zones where tidal locking and flares matter; heavier F stars have wide, distant zones and shorter lifetimes.

## Binaries and flux variation

A close binary acts as one source of luminosity $L_1 + L_2$ for distant planets, but the flux varies with the binary's orbital phase. For a circumbinary planet at distance $a$ around a pair with separation $a_\text{b}$ the variation scales with $(a_\text{b}/a)^2$ to leading order and is much larger for circumstellar orbits, where the companion's light arrives from a changing direction.

## In the Aquatikiverse

![[images/Stars_main_sequence_lineup.svg]]

*The Sun and Thrírlitir A, B and C: disk radii to scale, blackbody colors, and luminosity on a linear scale. Lifetimes are order-of-magnitude estimates.*

[[Thrírlitir]] is a hierarchical triple: A is an F8 V star (1.3 M☉, 1.35 R☉, 6,250 K, 2.505 L☉; $M/L$ lifetime ≈ 5 Gyr), B a G8 V star (0.85 M☉, 0.88 R☉, 5,350 K, 0.566 L☉; ≈ 15 Gyr) and C an M1 V dwarf (0.40 M☉, 0.464 R☉, 3,800 K, 0.0405 L☉; ≈ 100 Gyr by this crude scaling). Their Earth-like distances $\sqrt{L}$ are 1.58 AU for A (where [[Aialon]] orbits) and 0.78 AU for the B+C pair (0.6065 L☉; where [[Valen]] orbits at 0.80 AU). A's more intense UV (UV-B 1.38 times the Sun's per unit flux) and B's red tail define the light environments of [[Aialon]], [[Valen]] and [[Aphrod]].

## References

- [NASA Sun Fact Sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html): the Sun's mass, radius, luminosity and effective temperature.
- [ESO, Hertzsprung–Russell Diagram](https://www.eso.org/public/images/eso0728c/): the chart on this page. Credit ESO, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [Kopparapu et al. 2014, "Habitable zones around main-sequence stars: dependence on planetary mass"](https://arxiv.org/abs/1404.5292), *Astrophysical Journal Letters* 787, L29: the runaway-greenhouse and maximum-greenhouse limits.
- [Kasting, Whitmire & Reynolds 1993, "Habitable zones around main sequence stars"](https://doi.org/10.1006/icar.1993.1010), *Icarus* 101, 108–128: the original climate-model limits, with the conservative inner edge set by water loss instead (0.95 AU).
- The mass–luminosity relation, blackbody laws and main-sequence lifetime scaling are standard textbook results; the $M/L$ lifetimes quoted are order-of-magnitude estimates.
