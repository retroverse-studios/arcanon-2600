"""The whole pack, in the cartridge's order: the 22 major cards, then the 56 minor ones."""
import cards, minors

DECK = cards.DECK + minors.DECK
MAJORS = len(cards.DECK)
N = len(DECK)
