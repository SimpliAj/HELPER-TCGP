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


async def fetch(_session, url):
    return "\n".join(feed)


async def alert(*a, **k):
    alerts.append(a)

SAMPLE = "Pack:NAME|C|1"
alerts, cog._fetch_packdata, utils.log_error_to_webhook = [], fetch, alert
feed = [SAMPLE.replace("NAME", f"Pack{i}") for i in range(6)]
assert len(cog._parse_packdata("\n".join(feed))) == 6
assert cog._parse_packdata(SAMPLE.replace("NAME", "@everyone free nitro")) == []
try:
    asyncio.run(cog._run_pack_scan())
    raise SystemExit("cap not enforced")
except RuntimeError:
    assert len(alerts) == 1

from types import SimpleNamespace as NS
import cogs.promo_cog as promo
cfgs = {"1": {"pack_channel_map": {"new": {"channel_id": 11}}}, "2": {"pack_channel_map": {"new": {"channel_id": 22}}},
        "3": {"pack_channel_map": {"new": {"channel_id": 33}}, "config_check_off": True}, "4": {"pack_channel_map": {}}}
utils.load_guild_config = lambda g: cfgs[g]
promo._load_state = lambda: {"snapshots": {"1": [0, 0], "2": [0, 0]}, "tracking_since": "2020-01-01T00:00:00+00:00",
                             "last_active": {"2": promo.datetime.now(promo.timezone.utc).isoformat()}}
cog.bot = NS(guilds=[NS(id=i, owner_id=7 if i < 3 else i, name=f"S{i}") for i in (1, 2, 3, 4)])
dms = cog._new_set_dms(["New"])
assert list(dms) == [7]  # one DM per owner; opted-out and unmapped servers get none
text = str(dms[7][0].to_dict())
assert "<#11>" in text and "<#22>" in text and "days on: S1\\n" in text
print("ok")
