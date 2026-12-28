# ARCANON for the Atari 2600. `make` builds the cartridge; `make test` checks
# it. The framework is the lab kit, copied into kit/: see kit/KIT.md.

NAME     := arcanon
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc $(KIT)/src/*.inc)

all: $(ROM)

$(GEN)/font.inc: tools/font.py $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) tools/font.py $@
$(GEN)/cards.inc: tools/data.py tools/font.py tools/cards.py tools/minors.py tools/pack.py tools/readings.py tools/minor_words.py tools/past_words.py tools/reader.py tools/reader_voices.py tools/title.py tools/qr.py tools/ink.py
	@mkdir -p $(GEN)
	$(PY) tools/data.py $(GEN)

$(GEN)/how_pic.inc: tools/how.py tools/font.py words/how.txt
	@mkdir -p $(GEN)
	$(PY) tools/how.py $@

$(ROM): $(SRC) $(GEN)/font.inc $(GEN)/cards.inc $(GEN)/how_pic.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 131072 ]; then echo "FAIL: ROM is $$size bytes, not 131072"; exit 1; fi

test: $(ROM)
	$(PY) $(KIT)/tools/vendor.py --check .
	$(CC) -O2 -o build/fair tests/fair.c
	$(PY) tests/test_game.py
	$(PY) tests/test_how.py
	$(PY) tests/test_ink.py
	$(MAKE) test-report

# The web page's readings, in site/report/, against the same Python. Needs Node.
test-report:
	@mkdir -p build
	$(PY) tools/web_data.py build/data.js
	cmp build/data.js site/report/data.js
	node tests/test_report.mjs

# The web page's copies of the ROM and the cards, the things to print, and its
# document pages. Needs Pillow, pandoc, Chrome, pdftoppm and the studio's landing-kit beside this folder.
site: $(ROM)
	cp $(ROM) site/$(NAME).bin
	cp $(ROM) downloads/$(NAME).bin
	$(PY) tools/site_art.py
	$(PY) tools/web_data.py site/report/data.js
	$(PY) tools/compose_print.py site/print
	$(PY) tools/deck.py site/print
	node ../landing-kit/pages.mjs
	node ../landing-kit/pages.mjs check

.PHONY: all test test-report site
.DELETE_ON_ERROR:
