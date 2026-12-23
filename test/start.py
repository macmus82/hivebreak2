"""Starts a game anywhere for the other tests: area, depth (6: the giant), weapons, no help from outside."""
from bot import *
def start(area=1, depth=1, w=(0, 7), hard=0, seed=1, marks=0, rom=ROM, watch=True):
    g = GB(rom, dirty=seed)
    if watch: g.watch(at='_frame')
    g.run(150+seed); d = [0, 0, area, hard, depth, 2, 1, *range(6), *w, 9, 9, 9, 9, 0, *[marks]*12, 0, 0, 255, 15, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    for i, v in enumerate(d): g.set('sv', v, i)
    g.tap('s'); g.run(30); g.tap('a'); m = 0
    while g.get('wy') != 128 and m < 400: g.run(1); m += 1
    assert g.get('area') == area, g.get('area'); return g
def step(g, keys='', n=1):
    """n steps of the game"""
    for _ in range(n):
        t = g.get('tick'); k = 0
        while g.get('tick') == t and k < 12: g.run(1, keys); k += 1
