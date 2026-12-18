# Recorded instruments

The music engine plays these banks in place of its synthesized instruments
(see `Tools/Music/import-samples.py` and `Tools/Music/import-kit.py`, which
built them). The libraries they come from are in `C:\Epic\SampleLibraries`.

| Bank | Source | Licence |
|---|---|---|
| Violin.wav | VSCO 2 Community Edition, Solo Violin, Arco Vib (Versilian Studios) | CC0 |
| Viola.wav | VSCO 2 Community Edition, Viola Section, susvib (Versilian Studios) | CC0 |
| Cello.wav | Bigcat Cello, sustain | CC0 |
| Pluck.wav | FreePats Spanish Classical Guitar 2019-06-18 (roberto@zenvoid.org) | CC0 |
| Horn.wav | VSCO 2 Community Edition, F Horn sus, v3 (Versilian Studios) | CC0 |
| Lead.wav | VSCO 2 Community Edition, Clarinet susLong, v2 and v3 (Versilian Studios) | CC0 |
| LowDrum.wav | VCSL, Bass Drum 1 (Versilian Studios) | CC0 |
| FrameDrum.wav | VCSL, Frame Drum (Versilian Studios) | CC0 |
| Shaker.wav | VCSL, Shaker, Small (Versilian Studios) | CC0 |
| Metal.wav | VCSL, Anvil (Versilian Studios) | CC0 |
| Erhu.wav | BISA Chinese Erhu Sample Pack, vibrato one-shots | **CC BY** |

The horn and clarinet come from [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e).
Their source filenames use C3 for middle C. The banks use C4 for middle C.
The horn shares the pad stem and plays only on brass notes.

Rebuild the strings with `Tools/Music/import-samples.py` and `--bowed` to
balance the sustain across samples. Use the solo violin Arco Vib folder
with `--range 55 100`. The viola section susvib folder and Bigcat
`Programs/vc_arco_sus_map.sfz` both label middle C as C3. Use
`--root-offset 12` on those two sources, with `--range 48 88` for viola
and `--range 36 76` for cello.

## Attribution required

The erhu is licensed under Creative Commons Attribution (CC BY), so the game
must credit it wherever its credits are shown, for example:

> Erhu samples: BISA Chinese Erhu Sample Pack by Yu Chun Chan (instrumentalist),
> Josefina Ugarte (recording engineer) and Asher Deverna (editor), Berklee
> Intersectional Soundbox Archive, Berklee College of Music, licensed under
> CC BY. https://remix.berklee.edu/bisa-chinese-erhu
>
> Changes: notes retuned, trimmed, looped and resampled.

The CC0 sources need no credit, but naming them is a courtesy.
