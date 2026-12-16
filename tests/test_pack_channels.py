"""Run: python tests/test_pack_channels.py"""
import asyncio, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import utils
from cogs.packs_cog import PacksCog, _display_name


class Chan:
    def __init__(self, name, ow="private"):
        self.name, self.overwrites = name, ow


class Cat(Chan):
    def __init__(self, name, chans, ow="catperm"):
        super().__init__(name, ow)
        self.text_channels = [Chan(c) for c in chans]

    async def create_text_channel(self, name, overwrites):
        self.text_channels.append(Chan(name, overwrites))
        return self.text_channels[-1]


class Guild:
    def __init__(self, *cats):
        self.categories = list(cats)

    async def create_category(self, name, overwrites):
        self.categories.append(Cat(name, [], overwrites))
        return self.categories[-1]


utils.config["series"] = {"C-Series": ["x"], "D-Series": ["new"]}
cog = PacksCog.__new__(PacksCog)
find = lambda g, mode, series, new: asyncio.run(cog._find_or_create_pack_channel(g, mode, series, "new", new))

g = Guild(Cat("C-Series", ["c-series-packs", "x-pack"]))
ch = find(g, "pack", "C-Series", False)
assert (ch.name, ch.overwrites) == ("new-pack", "private")
assert find(g, "pack", "C-Series", False) is ch  # no duplicate
assert find(Guild(Cat("C-Series", ["c-series-packs"])), "pack", "C-Series", False) is None  # admin removed pack channels
assert find(Guild(Cat("C-Series", [])), "series", "C-Series", False) is None  # admin removed series channel
assert find(Guild(), "pack", "C-Series", False) is None  # admin removed category
assert find(Guild(), "pack", "D-Series", True) is None  # no pack categories at all
for mode, name in (("pack", "new-pack"), ("series", "d-series-packs")):
    g = Guild(Cat("C-Series", ["c-series-packs", "x-pack"]))
    ch = find(g, mode, "D-Series", True)
    assert (ch.name, ch.overwrites, g.categories[-1].name) == (name, "private", "D-Series")
assert _display_name("LegendOfTheSilverOcean") == "Legend of the Silver Ocean"
print("ok")
