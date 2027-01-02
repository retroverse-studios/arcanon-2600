# The art

`fool.png` is the painting at the top of the web page, and on the box and the labels: `juggernautXL_v9` through `limn`, at 1344 by 768, seed 16. It was picked from 22, because in most of the others the dog had multiplied, or was wearing the clothes. The page trims its edges, and [`tools/compose_print.py`](../tools/compose_print.py) cuts the box's tall picture out of the left half. It sets all the lettering too, because image models cannot spell.

**Words:** A cheerful young traveller in a feathered cap and a red tunic, carrying a small cloth bundle tied to a stick over the shoulder, strides with one foot over the very edge of a high cliff, looking up at the sky, one small white dog jumping at their heels, an enormous golden sun low behind, blue and violet dawn sky with stars fading, sea of cloud far below. Painted 1980s video game box art, gouache on board, dramatic cinematic light, rich colour, wide view, no text, no letters, no logos.

`box.png` was on the first box and labels, until Michael asked for them to match the page: the same model, at 896 by 1152, seed 21, picked from twelve.

**Words:** A cheerful young traveller in a feathered cap and a red tunic, carrying a small cloth bundle tied to a stick over the shoulder, strides with one foot over the very edge of a high cliff, looking up at the sky, one small white dog jumping at their heels, an enormous golden sun low behind, blue and violet dawn sky with stars fading, sea of cloud far below. Painted 1980s video game box art, gouache on board, dramatic cinematic light, rich colour, tall view, no text, no letters, no logos.

[`tools/deck.py`](../tools/deck.py) makes the packs to cut out and the posters, from the cartridge's own drawings and lettering. No image model had a part in those.

`cards.png` and `all-cards.png` are the cartridge's own cards, drawn by [`tools/cards.py`](../tools/cards.py) and [`tools/minors.py`](../tools/minors.py) in the colours of a television. `title.png` is the title screen, from an emulator.
