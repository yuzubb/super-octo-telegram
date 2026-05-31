# ======================================================================
# game_catbase1.py
# ======================================================================


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/gatya.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import enum
from typing import Any, Callable
import core_init as core  # core alias
from cli_main import dialog_creator, color  # was: from bcsfe.cli


class Gatya:
    def __init__(self, rare_seed: int, normal_seed: int):
        self.rare_seed = rare_seed
        self.normal_seed = normal_seed
        self.event_seed = 0
        self.stepup_stage_3_cooldown = 0
        self.previous_normal_roll = 0
        self.previous_normal_roll_type = 0
        self.previous_rare_roll = 0
        self.previous_rare_roll_type = 0
        self.unknown1 = False
        self.roll_single = False
        self.roll_multi = False
        self.trade_progress = 0
        self.step_up_stages: dict[int, int] = {}
        self.stepup_durations: dict[int, float] = {}

        self.gatya_data_set: GatyaDataSet | None = None

    @staticmethod
    def init() -> Gatya:
        return Gatya(0, 0)

    @staticmethod
    def read_rare_normal_seed(data: core.Data, gv: core.GameVersion) -> Gatya:
        if gv < 33:
            return Gatya(data.read_ulong(), data.read_ulong())
        return Gatya(data.read_uint(), data.read_uint())

    def read_event_seed(self, data: core.Data, gv: core.GameVersion):
        if gv < 33:
            self.event_seed = data.read_ulong()
        else:
            self.event_seed = data.read_uint()

    def write_rare_normal_seed(self, data: core.Data):
        data.write_uint(self.rare_seed)
        data.write_uint(self.normal_seed)

    def write_event_seed(self, data: core.Data):
        data.write_uint(self.event_seed)

    def read2(self, data: core.Data):
        self.stepup_stage_3_cooldown = data.read_int()
        self.previous_normal_roll = data.read_int()
        self.previous_normal_roll_type = data.read_int()
        self.previous_rare_roll = data.read_int()
        self.previous_rare_roll_type = data.read_int()
        self.unknown1 = data.read_bool()
        self.roll_single = data.read_bool()
        self.roll_multi = data.read_bool()

    def write2(self, data: core.Data):
        data.write_int(self.stepup_stage_3_cooldown)
        data.write_int(self.previous_normal_roll)
        data.write_int(self.previous_normal_roll_type)
        data.write_int(self.previous_rare_roll)
        data.write_int(self.previous_rare_roll_type)
        data.write_bool(self.unknown1)
        data.write_bool(self.roll_single)
        data.write_bool(self.roll_multi)

    def read_trade_progress(self, data: core.Data):
        self.trade_progress = data.read_int()

    def write_trade_progress(self, data: core.Data):
        data.write_int(self.trade_progress)

    def read_stepup(self, data: core.Data):
        self.step_up_stages: dict[int, int] = {}
        total = data.read_int()
        for _ in range(total):
            key = data.read_int()
            self.step_up_stages[key] = data.read_int()

        self.stepup_durations: dict[int, float] = {}
        total = data.read_int()
        for _ in range(total):
            key = data.read_int()
            self.stepup_durations[key] = data.read_double()

    def write_stepup(self, data: core.Data):
        data.write_int(len(self.step_up_stages))
        for id, stage in self.step_up_stages.items():
            data.write_int(id)
            data.write_int(stage)

        data.write_int(len(self.stepup_durations))
        for id, duration in self.stepup_durations.items():
            data.write_int(id)
            data.write_double(duration)

    def serialize(self) -> dict[str, Any]:
        return {
            "rare_seed": self.rare_seed,
            "normal_seed": self.normal_seed,
            "stepup_stage_3_cooldown": self.stepup_stage_3_cooldown,
            "previous_normal_roll": self.previous_normal_roll,
            "previous_normal_roll_type": self.previous_normal_roll_type,
            "previous_rare_roll": self.previous_rare_roll,
            "previous_rare_roll_type": self.previous_rare_roll_type,
            "unknown1": self.unknown1,
            "roll_single": self.roll_single,
            "roll_multi": self.roll_multi,
            "trade_progress": self.trade_progress,
            "event_seed": self.event_seed,
            "step_up_stages": self.step_up_stages,
            "stepup_durations": self.stepup_durations,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Gatya:
        gatya = Gatya(data.get("rare_seed", 0), data.get("normal_seed", 0))
        gatya.stepup_stage_3_cooldown = data.get("stepup_stage_3_cooldown", 0)
        gatya.previous_normal_roll = data.get("previous_normal_roll", 0)
        gatya.previous_normal_roll_type = data.get("previous_normal_roll_type", 0)
        gatya.previous_rare_roll = data.get("previous_rare_roll", 0)
        gatya.previous_rare_roll_type = data.get("previous_rare_roll_type", 0)
        gatya.unknown1 = data.get("unknown1", False)
        gatya.roll_single = data.get("roll_single", False)
        gatya.roll_multi = data.get("roll_multi", False)
        gatya.trade_progress = data.get("trade_progress", 0)
        gatya.event_seed = data.get("event_seed", 0)
        gatya.step_up_stages = data.get("step_up_stages", {})
        gatya.stepup_durations = data.get("stepup_durations", {})
        return gatya

    def __repr__(self) -> str:
        return f"Gatya({self.serialize()})"

    def __str__(self) -> str:
        return f"Gatya({self.serialize()})"

    def edit_rare_gatya_seed(self):
        self.rare_seed = dialog_creator.SingleEditor(
            "rare_gatya_seed",
            self.rare_seed,
            None,
            localized_item=True,
            signed=False,
        ).edit()

    def edit_normal_gatya_seed(self):
        self.normal_seed = dialog_creator.SingleEditor(
            "normal_gatya_seed",
            self.normal_seed,
            None,
            localized_item=True,
            signed=False,
        ).edit()

    def edit_event_gatya_seed(self):
        self.event_seed = dialog_creator.SingleEditor(
            "event_gatya_seed",
            self.event_seed,
            None,
            localized_item=True,
            signed=False,
        ).edit()

    def read_gatya_data_set(self, save_file: core.SaveFile) -> GatyaDataSet:
        if self.gatya_data_set is not None:
            return self.gatya_data_set
        self.gatya_data_set = GatyaDataSet(save_file)
        return self.gatya_data_set


class GatyaDataSet:
    def __init__(self, save_file: core.SaveFile):
        self.save_file = save_file
        self.gatya_data_set = self.load_gatya_data_set("R", 1)

    def load_gatya_data_set(self, rarity: str, id: int) -> list[list[int]] | None:
        file_name = f"GatyaDataSet{rarity.upper()[0]}{id}.csv"
        gdg = core.core_data.get_game_data_getter(self.save_file)
        data = gdg.download("DataLocal", file_name)
        if data is None:
            return None
        csv = core.CSV(data)
        dt: list[list[int]] = []
        for line in csv:
            cat_ids: list[int] = []
            for cat_id in line:
                cat_id = cat_id.to_int()
                if cat_id != -1:
                    cat_ids.append(cat_id)
            dt.append(cat_ids)
        return dt

    def get_cat_ids(self, gatya_id: int) -> list[int] | None:
        if self.gatya_data_set is None:
            return None
        try:
            return self.gatya_data_set[gatya_id]
        except IndexError:
            return None


class GatyaInfo:
    def __init__(self, gatya_id: int, cc: core.CountryCode, type_str: str = "R"):
        self.gatya_id = gatya_id
        self.cc = cc
        self.gatya_data_set: GatyaDataSet | None = None
        self.type = type_str
        self.data: core.Data | None = None

    def get_id_str(self) -> str:
        return f"{self.gatya_id:03}"

    def get_cc_str(self) -> str:
        if self.cc == core.CountryCode("jp"):
            return ""
        return self.cc.get_patching_code() + "/"

    def get_url(self) -> str:
        return f"https://ponosgames.com/information/appli/battlecats/gacha/rare/{self.get_cc_str()}{self.type}{self.get_id_str()}.html"

    def download_data(self) -> core.Data | None:
        url = self.get_url()

        response = core.RequestHandler(url).get()
        if response is None:
            return
        data = core.Data(response.content)

        self.save_data(data)
        return data

    def get_file_path(self) -> core.Path:
        return (
            core.Path.get_documents_folder()
            .add("other_game_data")
            .add(self.cc.get_code())
            .add("gatya_info")
            .generate_dirs()
            .add(f"{self.type}{self.get_id_str()}.html")
        )

    def save_data(self, data: core.Data):
        try:
            data.to_file(self.get_file_path())
        except Exception as e:
            color.ColoredText.localize("save_gatya_error", error=e)
        self.data = data

    def load_data_from_file(self) -> core.Data | None:
        if not self.get_file_path().exists():
            return None
        return core.Data.from_file(self.get_file_path())

    def get_data(self) -> core.Data | None:
        if self.data is not None:
            return self.data
        data = self.load_data_from_file()
        if data is None:
            data = self.download_data()
        return data

    def get_name(self) -> str | None:
        data = self.get_data()
        if data is None:
            return None
        # find <h2>...</h2>
        data = data.get_bytes()
        h2 = data.find(b"<h2>")
        if h2 == -1:
            return None
        h2_end = data.find(b"</h2>", h2)
        if h2_end == -1:
            return None
        text = data[h2 + 4 : h2_end].decode("utf-8")
        # remove <span...</span>
        span = text.find("<span")
        if span == -1:
            return text
        span_end = text.find("</span>", span)
        if span_end == -1:
            return text
        return text[:span] + text[span_end + 7 :]


class GatyaInfos:
    def __init__(self, save_file: core.SaveFile, type_str: str = "R", set_id: int = 1):
        self.save_file = save_file
        self.type = type_str
        self.set_id = set_id
        self.gatya_data_set = GatyaDataSet(save_file).load_gatya_data_set(
            type_str, set_id
        )
        self.infos: list[GatyaInfo] = []
        self.got_all = False

    def get_all(
        self,
        threaded: bool = True,
        print_progress: bool = True,
        max_threads: int = 16,
    ):
        if self.gatya_data_set is None:
            return
        all_ids = len(self.gatya_data_set)
        if threaded:
            funcs: list[Callable[..., Any]] = []
            args: list[list[Any]] = []
            for id in range(all_ids):
                funcs.append(self.get)
                args.append([id, print_progress])
            core.thread_run_many(funcs, args, max_threads=max_threads)

        else:
            for id in range(all_ids):
                self.infos.append(self.get(id, print_progress=print_progress))

        self.got_all = True

    def get(self, gatya_id: int, print_progress: bool):
        if print_progress:
            color.ColoredText.localize(
                "gatya_info_progress",
                current=len(self.infos or []) + 1,
                total=len(self.gatya_data_set or []),
            )
        info = GatyaInfo(gatya_id, self.save_file.cc, self.type)
        info.get_data()
        self.infos.append(info)
        return info

    def get_info(self, gatya_id: int) -> GatyaInfo | None:
        if self.infos:
            return self.infos[gatya_id]
        return None

    def get_all_names(self) -> dict[int, str]:
        if not self.got_all:
            self.get_all(True, max_threads=64)
        names: dict[int, str] = {}
        for info in self.infos:
            names[
                info.gatya_id
            ] = info.get_name() or core.core_data.local_manager.get_key(
                "unknown_banner"
            )

        return names


class GatyaDataOptionSet:
    def __init__(
        self,
        id: int,
        banner_on: bool,
        ticket_item_id: int,
        anim_id: int,
        button_cut_id: int,
        series_id: int,
        menu_cut_id: int,
        char_id: int | None,
        wait_maanim: bool | None,
    ):
        self.id = id
        self.banner_on = banner_on
        self.ticket_item_id = ticket_item_id
        self.anim_id = anim_id
        self.button_cut_id = button_cut_id
        self.series_id = series_id
        self.menu_cut_id = menu_cut_id
        self.char_id = char_id
        self.wait_maanim = wait_maanim

    @staticmethod
    def from_csv_row(row: core.Row) -> GatyaDataOptionSet:
        return GatyaDataOptionSet(
            row.next_int(),
            row.next_bool(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int_opt(),
            row.next_bool_opt(),
        )


class GatyaEventType(enum.Enum):
    NORMAL = "N"
    RARE = "R"
    EVENT = "E"


class GatyaDataOption:
    def __init__(self, sets: list[GatyaDataOptionSet]):
        self.sets = sets

    def get(self, set_id: int) -> GatyaDataOptionSet | None:
        for gset in self.sets:
            if gset.id == set_id:
                return gset

        return None

    @staticmethod
    def from_csv(csv: core.CSV) -> GatyaDataOption:
        sets: list[GatyaDataOptionSet] = []
        csv.read_line()  # skip headers
        for row in csv:
            sets.append(GatyaDataOptionSet.from_csv_row(row))

        return GatyaDataOption(sets)

    @staticmethod
    def from_data(data: core.Data) -> GatyaDataOption:
        return GatyaDataOption.from_csv(core.CSV(data, "\t"))

    @staticmethod
    def get_filename(event_type: GatyaEventType) -> str:
        return f"GatyaData_Option_Set{event_type.value}.tsv"

    @staticmethod
    def read(
        save_file: core.SaveFile, e_type: GatyaEventType
    ) -> GatyaDataOption | None:
        gdg = core.core_data.get_game_data_getter(save_file)

        data = gdg.download("DataLocal", GatyaDataOption.get_filename(e_type))
        if data is None:
            return None

        return GatyaDataOption.from_data(data)


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/gatya_item.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import enum
import core_init as core  # core alias


class GatyaItemNames:
    def __init__(self, save_file: core.SaveFile):
        self.save_file = save_file
        self.names = self.__get_names()

    def __get_names(self) -> list[str] | None:
        gdg = core.core_data.get_game_data_getter(self.save_file)
        data = gdg.download("resLocal", "GatyaitemName.csv")
        if data is None:
            return None
        csv = core.CSV(
            data, core.Delimeter.from_country_code_res(self.save_file.cc)
        )
        names: list[str] = []
        for line in csv:
            names.append(line[0].to_str())

        return names

    def get_name(self, index: int) -> str | None:
        if self.names is None:
            return None
        try:
            return self.names[index]
        except IndexError:
            return core.core_data.local_manager.get_key(
                "gatya_item_unknown_name", index=index
            )


class GatyaItemBuyItem:
    def __init__(
        self,
        id: int,
        rarity: int,
        reflect_or_storage: bool,
        price: int,
        stage_drop_id: int,
        quantity: int,
        server_id: int,
        category: int,
        index: int,
        src_item_id: int,
        main_menu_type: int,
        gatya_ticket_id: int,
        comment: str,
    ):
        self.id = id
        self.rarity = rarity
        self.reflect_or_storage = reflect_or_storage
        self.price = price
        self.stage_drop_id = stage_drop_id
        self.quantity = quantity
        self.server_id = server_id
        self.category = category
        self.index = index
        self.src_item_id = src_item_id
        self.main_menu_type = main_menu_type
        self.gatya_ticket_id = gatya_ticket_id
        self.comment = comment

class GatyaItemCategory(enum.Enum):
    MISC = 0
    EVENT_TICKETS = 1
    SPECIAL_SKILLS = 2
    BATTLE_ITEMS = 3
    EVOLVE_ITEMS = 4
    CATSEYES = 5
    CATAMINS = 6
    BASE_MATERIALS = 7
    LUCKY_TICKETS_1 = 8
    ENDLESS_ITEMS = 9
    LUCKY_TICKETS_2 = 10
    LABYRINTH_MEDALS = 11
    TREASURE_CHESTS = 12

class GatyaItemBuy:
    def __init__(self, save_file: core.SaveFile):
        self.save_file = save_file
        self.buy = self.get_buy()

    def get_buy(self) -> list[GatyaItemBuyItem] | None:
        gdg = core.core_data.get_game_data_getter(self.save_file)
        data = gdg.download("DataLocal", "Gatyaitembuy.csv")
        if data is None:
            return None
        csv = core.CSV(data)
        buy: list[GatyaItemBuyItem] = []
        for i, line in enumerate(csv.lines[1:]):
            try:
                buy.append(
                    GatyaItemBuyItem(
                        i,
                        line[0].to_int(),
                        line[1].to_bool(),
                        line[2].to_int(),
                        line[3].to_int(),
                        line[4].to_int(),
                        line[5].to_int(),
                        line[6].to_int(),
                        line[7].to_int(),
                        line[8].to_int(),
                        line[9].to_int(),
                        line[10].to_int(),
                        line[11].to_str(),
                    )
                )
            except IndexError:
                pass

        return buy

    def sort_by_index(self, items: list[GatyaItemBuyItem]):
        items.sort(key=lambda x: x.index)
        return items

    def get_by_category(self, category: int | GatyaItemCategory) -> list[GatyaItemBuyItem] | None:
        if self.buy is None:
            return None
        if isinstance(category, GatyaItemCategory):
            category = category.value
        return self.sort_by_index(
            [item for item in self.buy if item.category == category]
        )

    def get_names_by_category(self, category: int | GatyaItemCategory) -> list[tuple[GatyaItemBuyItem, str | None]] | None:
        items = self.get_by_category(category)
        if items is None:
            return None

        names = GatyaItemNames(self.save_file)

        return [(item, names.get_name(item.id)) for item in items]

    def get(self, item_id: int) -> GatyaItemBuyItem | None:
        if self.buy is None:
            return None
        if item_id < 0 or item_id >= len(self.buy):
            return None

        return self.buy[item_id]

    def get_by_server_id(self, server_id: int) -> GatyaItemBuyItem | None:
        if self.buy is None:
            return None
        for item in self.buy:
            if item.server_id == server_id:
                return item

        return None


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/gambling.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias
from typing import Any

from cli_main import color  # was: from bcsfe.cli


class GamblingEvent:
    def __init__(
        self,
        completed: dict[int, bool],
        values: dict[int, dict[int, int]],
        start_times: dict[int, int | float],
    ):
        self.completed = completed
        self.values = values
        self.start_times = start_times

    @staticmethod
    def init() -> GamblingEvent:
        return GamblingEvent({}, {}, {})

    @staticmethod
    def read(data: core.Data, game_version: core.GameVersion) -> GamblingEvent:
        total = data.read_short()
        completed: dict[int, bool] = {}

        for _ in range(total):
            key = data.read_short()
            completed[key] = data.read_bool()

        total = data.read_short()
        values: dict[int, dict[int, int]] = {}

        for _ in range(total):
            key = data.read_short()
            if key not in values:
                values[key] = {}

            total2 = data.read_short()
            for _ in range(total2):
                key2 = data.read_short()

                values[key][key2] = data.read_short()

        total = data.read_short()
        start_times: dict[int, int | float] = {}

        for _ in range(total):
            key = data.read_short()

            if game_version < 90100:
                value = data.read_double()
            else:
                value = data.read_int()

            start_times[key] = value

        return GamblingEvent(completed, values, start_times)

    def write(self, data: core.Data, game_version: core.GameVersion):
        data.write_short(len(self.completed))
        data.write_short_bool_dict(self.completed, write_length=False)

        data.write_short(len(self.values))

        for key, value in self.values.items():
            data.write_short(key)
            data.write_short(len(value))

            for key2, value2 in value.items():
                data.write_short(key2)
                data.write_short(value2)

        data.write_short(len(self.start_times))
        for key, value in self.start_times.items():
            data.write_short(key)

            # this is a bad conversion, since float is timestamp i assume and int as the date as YYYMMDD. FIXME
            if game_version < 90100:
                data.write_double(float(value))
            else:
                data.write_int(int(value))

    def serialize(self) -> dict[str, Any]:
        return {
            "completed": self.completed,
            "values": self.values,
            "start_times": self.start_times,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> GamblingEvent:
        return GamblingEvent(
            data.get("completed", {}),
            data.get("values", {}),
            data.get("start_times", {}),
        )

    def reset(self):
        self.completed = {}
        self.values = {}
        # TODO: check start times
        self.start_times = {}

    @staticmethod
    def reset_events(save_file: core.SaveFile):
        save_file.wildcat_slots.reset()
        color.ColoredText.localize("reset_wildcat_slots")
        save_file.cat_scratcher.reset()
        color.ColoredText.localize("reset_cat_scratcher")


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/drop_chara.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from dataclasses import dataclass

import core_init as core  # core alias


@dataclass
class Drop:
    stage_id: int
    save_id: int
    chara_id: int


class CharaDrop:
    def __init__(self, save_file: core.SaveFile):
        self.save_file = save_file
        self.drops = self.get_drops()

    def get_drops(self) -> list[Drop] | None:
        gdg = core.core_data.get_game_data_getter(self.save_file)
        data = gdg.download("DataLocal", "drop_chara.csv")
        if data is None:
            return None
        csv = core.CSV(data)
        drops: list[Drop] = []
        for line in csv.lines[1:]:
            drops.append(
                Drop(
                    stage_id=line[0].to_int(),
                    save_id=line[1].to_int(),
                    chara_id=line[2].to_int(),
                )
            )

        return drops

    def get_drop(self, stage_id: int) -> Drop | None:
        if self.drops is None:
            return None
        for drop in self.drops:
            if drop.stage_id == stage_id:
                return drop

        return None

    def get_drops_from_chara_id(self, chara_id: int) -> list[Drop] | None:
        if self.drops is None:
            return None
        drops: list[Drop] = []
        for drop in self.drops:
            if drop.chara_id == chara_id:
                drops.append(drop)

        return drops

    def unlock_drops_from_cat_id(self, cat_id: int) -> None:
        drops = self.get_drops_from_chara_id(cat_id)
        if drops is None:
            return
        for drop in drops:
            try:
                self.save_file.unit_drops[drop.save_id] = 1
            except IndexError:
                pass

    def remove_drops_from_cat_id(self, cat_id: int) -> None:
        drops = self.get_drops_from_chara_id(cat_id)
        if drops is None:
            return
        for drop in drops:
            try:
                self.save_file.unit_drops[drop.save_id] = 0
            except IndexError:
                pass


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/powerup.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations

import core_init as core  # core alias


class PowerUpHelper:
    def __init__(self, cat: core.Cat, save_file: core.SaveFile):
        self.cat = cat
        self.save_file = save_file
        self.unit_limit = self.save_file.cats.read_unitlimit(
            self.save_file
        ).get_unit_limit(self.cat.id)
        self.all_unit_buy = self.save_file.cats.read_unitbuy(self.save_file)
        self.unit_buy = self.all_unit_buy.get_unit_buy(self.cat.id)
        self.rank_gifts = self.save_file.user_rank_rewards.read_rank_gifts(
            self.save_file
        )
        self.max_upgrade_level = self.__get_max_upgrade_level_check()

    def get_current_max_level(self) -> int | None:
        if self.unit_buy is None:
            return None
        return min(
            self.unit_buy.original_max_levels[0] + self.max_upgrade_level,
            self.unit_buy.max_upgrade_level_catseye,
        )

    def has_strict_upgrade(self) -> bool:
        return core.core_data.config.get_bool(core.ConfigKey.STRICT_UPGRADE)

    def get_upgrade_state_check(self) -> int:
        if not self.has_strict_upgrade():
            return 100000
        return self.save_file.upgrade_state

    def get_user_rank_check(self) -> int:
        if not self.has_strict_upgrade():
            return 1000000
        return self.save_file.calculate_user_rank()

    def __get_max_upgrade_level_check(self) -> int:
        if self.unit_limit is None:
            return self.cat.max_upgrade_level.base

        rewards = self.save_file.user_rank_rewards
        self.cat.max_upgrade_level.reset()

        strict_upgrade = self.has_strict_upgrade()

        for reward_id in range(len(rewards.rewards)):
            rank_gift = self.rank_gifts.get_by_id(reward_id)
            if rank_gift is None:
                continue
            user_rank_reward = rewards.rewards[reward_id]
            if not user_rank_reward.claimed and strict_upgrade:
                continue
            for present in rank_gift.rewards:
                if present[0] >= 1000 and present[0] <= 1599:
                    for limit in self.unit_limit.values:
                        if limit == present[0]:
                            self.cat.max_upgrade_level.increment_base(
                                present[1]
                            )
                elif present[0] >= 4000 and present[0] <= 4599:
                    for limit in self.unit_limit.values:
                        if limit == present[0]:
                            self.cat.max_upgrade_level.increment_plus(
                                present[1]
                            )

        return self.cat.max_upgrade_level.base

    def can_power_up(self) -> bool:
        if self.unit_buy is None:
            return False
        base_level = self.cat.upgrade.get_base()
        current_max_level = self.get_current_max_level()
        if current_max_level is None:
            return False

        if base_level >= current_max_level or (
            (
                self.get_upgrade_state_check() > 1
                or base_level == self.unit_buy.unknown_22
            )
            and self.get_upgrade_state_check() < 2
        ):
            return (
                self.unit_buy.rarity != 0
                and base_level >= self.unit_buy.max_upgrade_level_no_catseye
                and base_level < self.unit_buy.max_upgrade_level_catseye
                and base_level < current_max_level
            )
        return True

    def can_use_catseye(self) -> bool:
        if self.unit_buy is None:
            return False

        base_level = self.cat.upgrade.get_base()
        return (
            self.unit_buy.rarity != 0
            and base_level >= self.unit_buy.max_upgrade_level_no_catseye
            and self.unit_buy.max_upgrade_level_no_catseye != -1
            and self.get_user_rank_check() >= 1600
        )

    def upgrade_cat(self, force: bool = False) -> bool:
        if force:
            self.cat.upgrade_base(self.save_file)
            return True
        if self.unit_buy is None:
            return False
        current_max_level = self.get_current_max_level()
        if current_max_level is None:
            return False

        if self.can_power_up():
            self.cat.upgrade_base(self.save_file)
            return True

        if (
            self.can_use_catseye()
            and self.unit_buy.max_upgrade_level_no_catseye <= current_max_level
        ):
            if (
                self.cat.upgrade.get_base()
                < self.unit_buy.max_upgrade_level_catseye
            ):
                self.cat.upgrade_base(self.save_file)
                self.cat.catseyes_used += 1
                self.cat.max_upgrade_level.upgrade()
                return True
            return False
        return False

    def get_max_max_base_upgrade_level(self) -> int:
        max_level = 0
        if self.all_unit_buy.unit_buy is None:
            return 90
        for unit_buy in self.all_unit_buy.unit_buy:
            if unit_buy.max_upgrade_level_catseye > max_level:
                max_level = unit_buy.max_upgrade_level_catseye
        return max_level

    def get_max_max_plus_upgrade_level(self) -> int:
        max_level = 0
        if self.all_unit_buy.unit_buy is None:
            return 90
        for unit_buy in self.all_unit_buy.unit_buy:
            if unit_buy.max_plus_upgrade_level > max_level:
                max_level = unit_buy.max_plus_upgrade_level
        return max_level

    def get_max_possible_base(self) -> int:
        if self.unit_buy is None:
            return 90
        return self.unit_buy.max_upgrade_level_catseye

    def get_max_possible_plus(self) -> int:
        if self.unit_buy is None:
            return 90
        return self.unit_buy.max_plus_upgrade_level

    def reset_upgrade(self):
        self.cat.upgrade.base = 0
        self.cat.catseyes_used = 0

    def upgrade_by(self, amount: int):
        if amount == -1:
            return
        for _ in range(amount):
            did_upgrade = self.upgrade_cat()
            if not did_upgrade:
                break

    def max_upgrade(self):
        while self.upgrade_cat():
            pass


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/upgrade.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import random
from typing import Any
import core_init as core  # core alias
from cli_main import color  # was: from bcsfe.cli


class Upgrade:
    def __init__(self, plus: int, base: int):
        self.plus = plus
        self.base = base

        self.base_range = None
        self.plus_range = None

    def get_base(self) -> int:
        return self.base + 1

    def get_total(self) -> int:
        return self.get_base() + self.get_plus()

    def get_plus(self) -> int:
        return self.plus

    def upgrade(self):
        self.base += 1

    def increment_base(self, amount: int):
        self.base += amount

    def increment_plus(self, amount: int):
        self.plus += amount

    def get_random_base(self, max_base: int | None = None) -> int:
        if self.base_range is None:
            return self.base
        base = random.randint(self.base_range[0], self.base_range[1])
        if max_base is not None:
            base = min(base, max_base)
        return base

    def get_random_plus(self, max_plus: int | None = None) -> int:
        if self.plus_range is None:
            return self.plus
        plus = random.randint(self.plus_range[0], self.plus_range[1])
        if max_plus is not None:
            plus = min(plus, max_plus)
        return plus

    @staticmethod
    def read(stream: core.Data) -> Upgrade:
        plus = stream.read_ushort()
        base = stream.read_ushort()

        return Upgrade(plus, base)

    def write(self, stream: core.Data):
        stream.write_ushort(self.plus)
        stream.write_ushort(self.base)

    def serialize(self) -> dict[str, Any]:
        return {
            "plus": self.plus,
            "base": self.base,
        }

    @staticmethod
    def init() -> Upgrade:
        return Upgrade(0, 0)

    def reset(self):
        self.plus = 0
        self.base = 0

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Upgrade:
        return Upgrade(data.get("plus", 0), data.get("base", 0))

    def __repr__(self) -> str:
        return f"Upgrade(plus={self.plus}, base={self.base})"

    def __str__(self) -> str:
        return f"Upgrade(plus={self.plus}, base={self.base})"

    @staticmethod
    def get_user_upgrade(
        max_pos_base: int,
        max_pos_plus: int,
    ) -> tuple[Upgrade | None, bool]:
        disable_maxes = core.core_data.config.get_bool(core.ConfigKey.DISABLE_MAXES)
        if disable_maxes:
            max_pos_base = 50_000
            max_pos_plus = 50_000
        color.ColoredText.localize(
            "max_upgrade", max_base=max_pos_base + 1, max_plus=max_pos_plus
        )
        usr_input = color.ColoredInput().localize("upgrade_input")
        if usr_input == core.core_data.local_manager.get_key("quit_key"):
            return None, True
        # example:
        # 10+20 = Upgrade(base=9, plus=20)
        # 10+ = Upgrade(base=9, plus=-1) # -1 means no change
        # +20 = Upgrade(base=-1, plus=20) # -1 means no change
        # 10 = Upgrade(base=9, plus=0)
        # 5-10+20-30 = Upgrade(base=random.randint(4, 9), plus=random.randint(20, 30))
        # 5-10+ = Upgrade(base=random.randint(4, 9), plus=-1)
        # +20-30 = Upgrade(base=-1, plus=random.randint(20, 30))
        # max+max = Upgrade(base=50000, plus=50000)

        parts = usr_input.split("+")
        if len(parts) == 1:
            base = parts[0]
            plus = "0"
        else:
            base = parts[0]
            plus = parts[1]

        min_base, max_base = None, None
        min_plus, max_plus = None, None

        max_text = core.core_data.local_manager.get_key("max")

        if not base:
            base_int = -1
        else:
            range_parts = base.split("-")
            if len(range_parts) == 1:
                if range_parts[0].strip() == max_text:
                    min_base = max_pos_base
                    max_base = max_pos_base
                else:
                    try:
                        min_base = int(range_parts[0]) - 1
                        max_base = min_base
                    except ValueError:
                        color.ColoredText.localize("invalid_upgrade_base", base=base)
                        return None, False
            else:
                try:
                    min_base = int(range_parts[0]) - 1
                    max_base = int(range_parts[1]) - 1
                except ValueError:
                    color.ColoredText.localize(
                        "invalid_upgrade_base_random",
                        min=range_parts[0],
                        max=range_parts[1],
                    )
                    return None, False

            base_int = (min_base + max_base) // 2

        if not plus:
            plus_int = -1
        else:
            range_parts = plus.split("-")
            if len(range_parts) == 1:
                if range_parts[0].strip() == max_text:
                    min_plus = max_pos_plus
                    max_plus = max_pos_plus
                else:
                    try:
                        min_plus = int(range_parts[0])
                        max_plus = min_plus
                    except ValueError:
                        color.ColoredText.localize("invalid_upgrade_plus", plus=plus)
                        return None, False
            else:
                try:
                    min_plus = int(range_parts[0])
                    max_plus = int(range_parts[1])
                except ValueError:
                    color.ColoredText.localize(
                        "invalid_upgrade_plus_random",
                        min=range_parts[0],
                        max=range_parts[1],
                    )
                    return None, False

            plus_int = (min_plus + max_plus) // 2

        upgrade = Upgrade(plus_int, base_int)
        upgrade.base_range = (
            max(0, min(min_base or base_int, max_pos_base)),
            max(0, min(max_base or base_int, max_pos_base)),
        )
        upgrade.plus_range = (
            max(0, min(min_plus or plus_int, max_pos_plus)),
            max(0, min(max_plus or plus_int, max_pos_plus)),
        )
        return upgrade, False

    def copy(self) -> Upgrade:
        upgrade = Upgrade(self.plus, self.base)
        upgrade.base_range = self.base_range
        upgrade.plus_range = self.plus_range
        return upgrade
