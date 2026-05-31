# ======================================================================
# game_catbase3.py
# ======================================================================


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/item_pack.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias


class PurchasedPack:
    def __init__(self, purchased: bool):
        self.purchased = purchased

    @staticmethod
    def init() -> PurchasedPack:
        return PurchasedPack(False)

    @staticmethod
    def read(stream: core.Data) -> PurchasedPack:
        purchased = stream.read_bool()
        return PurchasedPack(purchased)

    def write(self, stream: core.Data):
        stream.write_bool(self.purchased)

    def serialize(self) -> bool:
        return self.purchased

    @staticmethod
    def deserialize(data: bool) -> PurchasedPack:
        return PurchasedPack(data)

    def __repr__(self) -> str:
        return f"PurchasedPack(purchased={self.purchased!r})"

    def __str__(self) -> str:
        return self.__repr__()


class PurchaseSet:
    def __init__(self, purchases: dict[str, PurchasedPack]):
        self.purchases = purchases

    @staticmethod
    def init() -> PurchaseSet:
        return PurchaseSet({})

    @staticmethod
    def read(stream: core.Data) -> PurchaseSet:
        total = stream.read_int()
        purchases: dict[str, PurchasedPack] = {}
        for _ in range(total):
            key = stream.read_string()
            purchases[key] = PurchasedPack.read(stream)
        return PurchaseSet(purchases)

    def write(self, stream: core.Data):
        stream.write_int(len(self.purchases))
        for key, purchase in self.purchases.items():
            stream.write_string(key)
            purchase.write(stream)

    def serialize(self) -> dict[str, Any]:
        return {
            key: purchase.serialize()
            for key, purchase in self.purchases.items()
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> PurchaseSet:
        return PurchaseSet(
            {
                key: PurchasedPack.deserialize(purchase)
                for key, purchase in data.items()
            },
        )

    def __repr__(self) -> str:
        return f"PurchaseSet(purchases={self.purchases!r})"

    def __str__(self) -> str:
        return self.__repr__()


class Purchases:
    def __init__(self, purchases: dict[int, PurchaseSet]):
        self.purchases = purchases

    @staticmethod
    def init() -> Purchases:
        return Purchases({})

    @staticmethod
    def read(stream: core.Data) -> Purchases:
        total = stream.read_int()
        purchases: dict[int, PurchaseSet] = {}
        for _ in range(total):
            key = stream.read_int()
            purchases[key] = PurchaseSet.read(stream)

        return Purchases(purchases)

    def write(self, stream: core.Data):
        stream.write_int(len(self.purchases))
        for key, purchase in self.purchases.items():
            stream.write_int(key)
            purchase.write(stream)

    def serialize(self) -> dict[int, Any]:
        return {
            key: purchase.serialize()
            for key, purchase in self.purchases.items()
        }

    @staticmethod
    def deserialize(data: dict[int, Any]) -> Purchases:
        return Purchases(
            {
                key: PurchaseSet.deserialize(purchase)
                for key, purchase in data.items()
            },
        )

    def __repr__(self) -> str:
        return f"Purchases(purchases={self.purchases!r})"

    def __str__(self) -> str:
        return self.__repr__()


class ItemPack:
    def __init__(self, purchases: Purchases):
        self.purchases = purchases
        self.displayed_packs: dict[int, bool] = {}
        self.three_days_started: bool = False
        self.three_days_end_timestamp: float = 0.0

    @staticmethod
    def init() -> ItemPack:
        return ItemPack(Purchases.init())

    @staticmethod
    def read(stream: core.Data) -> ItemPack:
        return ItemPack(Purchases.read(stream))

    def write(self, stream: core.Data):
        self.purchases.write(stream)

    def read_displayed_packs(self, stream: core.Data) -> None:
        total = stream.read_int()
        displayed_packs: dict[int, bool] = {}
        for _ in range(total):
            key = stream.read_int()
            displayed_packs[key] = stream.read_bool()

        self.displayed_packs = displayed_packs

    def write_displayed_packs(self, stream: core.Data) -> None:
        stream.write_int(len(self.displayed_packs))
        for key, displayed in self.displayed_packs.items():
            stream.write_int(key)
            stream.write_bool(displayed)

    def read_three_days(self, stream: core.Data) -> None:
        self.three_days_started = stream.read_bool()
        self.three_days_end_timestamp = stream.read_double()

    def write_three_days(self, stream: core.Data) -> None:
        stream.write_bool(self.three_days_started)
        stream.write_double(self.three_days_end_timestamp)

    def serialize(self) -> dict[str, Any]:
        return {
            "purchases": self.purchases.serialize(),
            "displayed_packs": self.displayed_packs,
            "three_days_started": self.three_days_started,
            "three_days_end_timestamp": self.three_days_end_timestamp,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> ItemPack:
        item_pack = ItemPack(Purchases.deserialize(data.get("purchases", {})))
        item_pack.displayed_packs = data.get("displayed_packs", {})
        item_pack.three_days_started = data.get("three_days_started", False)
        item_pack.three_days_end_timestamp = data.get(
            "three_days_end_timestamp", 0.0
        )
        return item_pack

    def __repr__(self) -> str:
        return f"ItemPack(purchases={self.purchases!r}, displayed_packs={self.displayed_packs!r}, three_days_started={self.three_days_started!r}, three_days_end_timestamp={self.three_days_end_timestamp!r})"

    def __str__(self) -> str:
        return self.__repr__()


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/scheme_items.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias
from cli_main import dialog_creator, color  # was: from bcsfe.cli


class SchemeDataItem:
    def __init__(
        self,
        id: int,
        type: int,
        type_id: int,
        item_id: int,
        number: int,
        type_id2: int | None = None,
        item_id2: int | None = None,
        number2: int | None = None,
        type_id3: int | None = None,
        item_id3: int | None = None,
        number3: int | None = None,
    ):
        self.id = id
        self.type = type
        self.type_id = type_id
        self.item_id = item_id
        self.number = number
        self.type_id2 = type_id2
        self.item_id2 = item_id2
        self.number2 = number2
        self.type_id3 = type_id3
        self.item_id3 = item_id3
        self.number3 = number3

    def is_cat(self) -> bool:
        return self.type_id == 1

    def get_name(self, localizable: core.Localizable) -> str | None:
        key = f"scheme_popup_{self.id}"
        name = localizable.get(key)
        if name is None:
            return None
        return name.replace("<flash>,", "").replace("<flash>", "")


class SchemeItems:
    def __init__(self, to_obtain: list[int], received: list[int]):
        self.to_obtain = to_obtain
        self.received = received

    @staticmethod
    def init() -> SchemeItems:
        return SchemeItems([], [])

    @staticmethod
    def read(stream: core.Data) -> SchemeItems:
        total = stream.read_int()
        to_obtain: list[int] = []
        for _ in range(total):
            to_obtain.append(stream.read_int())

        total = stream.read_int()
        received: list[int] = []
        for _ in range(total):
            received.append(stream.read_int())

        return SchemeItems(to_obtain, received)

    def write(self, stream: core.Data):
        stream.write_int(len(self.to_obtain))
        for item in self.to_obtain:
            stream.write_int(item)

        stream.write_int(len(self.received))
        for item in self.received:
            stream.write_int(item)

    def serialize(self) -> dict[str, list[int]]:
        return {"to_obtain": self.to_obtain, "received": self.received}

    @staticmethod
    def deserialize(data: dict[str, list[int]]) -> SchemeItems:
        return SchemeItems(data.get("to_obtain", []), data.get("received", []))

    def __repr__(self) -> str:
        return f"SchemeItems(to_obtain={self.to_obtain!r}, received={self.received!r})"

    def __str__(self) -> str:
        return self.__repr__()

    def edit(self, save_file: core.SaveFile):
        item_names = core.core_data.get_gatya_item_names(save_file)
        localizable = save_file.get_localizable()
        scheme_data = core.core_data.get_game_data_getter(save_file).download(
            "DataLocal", "schemeItemData.tsv"
        )
        if scheme_data is None:
            return
        csv = core.CSV(scheme_data, "\t")
        scheme_items: dict[int, SchemeDataItem] = {}
        for line in csv.lines[1:]:
            scheme_items[line[0].to_int()] = SchemeDataItem(
                line[0].to_int(),
                line[1].to_int(),
                line[2].to_int(),
                line[3].to_int(),
                line[4].to_int(),
                line[5].to_int(),
                line[6].to_int(),
                line[7].to_int(),
                line[8].to_int(),
                line[9].to_int(),
                line[10].to_int(),
            )

        options: list[str] = []
        for item in scheme_items.values():
            scheme_name = item.get_name(localizable)
            if scheme_name is None:
                return
            string = "\n\t"
            if item.is_cat():
                cat_names = core.Cat.get_names(item.item_id, save_file)
                if cat_names:
                    cat_name = cat_names[0]
                    string += scheme_name.replace("%@", cat_name)
            else:
                item_name = item_names.get_name(item.item_id)
                if item_name:
                    string += scheme_name
                    first_index = string.find("%@")
                    second_index = string.find("%@", first_index + 1)
                    string = (
                        string[:first_index]
                        + str(item.number)
                        + " "
                        + item_name
                        + string[second_index + 2 :]
                    )
            string = string.replace("<br>", "\n\t")
            options.append(string)

        choice = dialog_creator.ChoiceInput.from_reduced(
            ["gain_scheme_items", "remove_scheme_items"],
            dialog="gain_remove_scheme_items",
        ).single_choice()
        if choice is None:
            return

        choice -= 1

        if choice == 0:
            self.add_scheme_items(options, scheme_items)
        elif choice == 1:
            self.remove_scheme_items(options, scheme_items)

    def add_scheme_items(
        self,
        options: list[str],
        scheme_items: dict[int, SchemeDataItem],
    ):
        scheme_ids, _ = dialog_creator.ChoiceInput.from_reduced(
            options,
            dialog="scheme_items_select_gain",
        ).multiple_choice()
        if scheme_ids is None:
            return
        for option_id in scheme_ids:
            scheme_id = list(scheme_items.keys())[option_id]
            if scheme_id not in self.to_obtain:
                self.to_obtain.append(scheme_id)
            if scheme_id in self.received:
                self.received.remove(scheme_id)

        color.ColoredText.localize("scheme_items_edit_success")

    def remove_scheme_items(
        self,
        options: list[str],
        scheme_items: dict[int, SchemeDataItem],
    ):
        scheme_ids, _ = dialog_creator.ChoiceInput.from_reduced(
            options,
            dialog="scheme_items_select_remove",
        ).multiple_choice()
        if scheme_ids is None:
            return
        for option_id in scheme_ids:
            scheme_id = list(scheme_items.keys())[option_id]
            if scheme_id in self.to_obtain:
                self.to_obtain.remove(scheme_id)
            if scheme_id in self.received:
                self.received.remove(scheme_id)

        color.ColoredText.localize("scheme_items_edit_success")


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/login_bonuses.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias


class Login:
    def __init__(self, count: int):
        self.count = count

    @staticmethod
    def init() -> Login:
        return Login(0)

    @staticmethod
    def read(stream: core.Data) -> Login:
        count = stream.read_int()
        return Login(count)

    def write(self, stream: core.Data):
        stream.write_int(self.count)

    def serialize(self) -> int:
        return self.count

    @staticmethod
    def deserialize(data: int) -> Login:
        return Login(data)

    def __repr__(self):
        return f"Login({self.count})"

    def __str__(self):
        return f"Login({self.count})"


class Logins:
    def __init__(self, logins: list[Login]):
        self.logins = logins

    @staticmethod
    def init() -> Logins:
        return Logins([])

    @staticmethod
    def read(stream: core.Data) -> Logins:
        total = stream.read_int()
        logins: list[Login] = []
        for _ in range(total):
            logins.append(Login.read(stream))
        return Logins(logins)

    def write(self, stream: core.Data):
        stream.write_int(len(self.logins))
        for login in self.logins:
            login.write(stream)

    def serialize(self) -> list[int]:
        return [login.serialize() for login in self.logins]

    @staticmethod
    def deserialize(data: list[int]) -> Logins:
        return Logins([Login.deserialize(login) for login in data])

    def __repr__(self):
        return f"Logins({self.logins})"

    def __str__(self):
        return f"Logins({self.logins})"


class LoginSets:
    def __init__(self, logins: list[Logins]):
        self.logins = logins

    @staticmethod
    def init() -> LoginSets:
        return LoginSets([])

    @staticmethod
    def read(stream: core.Data) -> LoginSets:
        total = stream.read_int()
        logins: list[Logins] = []
        for _ in range(total):
            logins.append(Logins.read(stream))
        return LoginSets(logins)

    def write(self, stream: core.Data):
        stream.write_int(len(self.logins))
        for login in self.logins:
            login.write(stream)

    def serialize(self) -> list[list[int]]:
        return [login.serialize() for login in self.logins]

    @staticmethod
    def deserialize(data: list[list[int]]) -> LoginSets:
        return LoginSets([Logins.deserialize(login) for login in data])

    def __repr__(self):
        return f"LoginSets({self.logins})"

    def __str__(self):
        return f"LoginSets({self.logins})"


class LoginBonus:
    def __init__(
        self,
        old_logins: LoginSets | None = None,
        logins: dict[int, Login] | None = None,
    ):
        self.old_logins = old_logins
        self.logins = logins

    @staticmethod
    def init(gv: core.GameVersion) -> LoginBonus:
        if gv < 80000:
            return LoginBonus(old_logins=LoginSets.init())
        else:
            return LoginBonus(logins={})

    @staticmethod
    def read(stream: core.Data, gv: core.GameVersion) -> LoginBonus:
        if gv < 80000:
            logins_old = LoginSets.read(stream)
            return LoginBonus(logins_old)
        else:
            total = stream.read_int()
            logins: dict[int, Login] = {}
            for _ in range(total):
                id = stream.read_int()
                logins[id] = Login.read(stream)
            return LoginBonus(logins=logins)

    def write(self, stream: core.Data, gv: core.GameVersion):
        if gv < 80000:
            (self.old_logins or LoginSets([])).write(stream)
        elif gv >= 80000:
            logins = self.logins or {}
            stream.write_int(len(logins))
            for id, login in logins.items():
                stream.write_int(id)
                login.write(stream)

    def serialize(
        self,
    ) -> dict[str, Any]:
        if self.old_logins is not None:
            return {"old_logins": self.old_logins.serialize()}
        elif self.logins is not None:
            return {
                "logins": {
                    id: login.serialize() for id, login in self.logins.items()
                }
            }
        else:
            return {}

    @staticmethod
    def deserialize(data: dict[str, Any]) -> LoginBonus:
        if "old_logins" in data:
            return LoginBonus(
                old_logins=LoginSets.deserialize(data["old_logins"])
            )
        elif "logins" in data:
            return LoginBonus(
                logins={
                    int(id): Login.deserialize(login)
                    for id, login in data["logins"].items()
                }
            )
        else:
            return LoginBonus()

    def __repr__(self):
        return f"LoginBonus({self.old_logins}, {self.logins})"

    def __str__(self):
        return f"LoginBonus({self.old_logins}, {self.logins})"

    def get_login(self, id: int) -> Login | None:
        if self.logins is not None:
            return self.logins.get(id)
        else:
            return None


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/officer_pass.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias
from cli_main import color  # was: from bcsfe.cli


class OfficerPass:
    def __init__(self, play_time: int):
        self.play_time = play_time
        self.gold_pass = core.NyankoClub.init()
        self.cat_id = 0
        self.cat_form = 0

    @staticmethod
    def init() -> OfficerPass:
        return OfficerPass(0)

    @staticmethod
    def read(data: core.Data) -> OfficerPass:
        play_time = data.read_int()
        return OfficerPass(play_time)

    def write(self, data: core.Data):
        if self.play_time > 2**31 - 1:
            self.play_time = 2**31 - 1
        data.write_int(self.play_time)

    def read_gold_pass(self, data: core.Data, gv: core.GameVersion):
        self.gold_pass = core.NyankoClub.read(data, gv)

    def write_gold_pass(self, data: core.Data, gv: core.GameVersion):
        self.gold_pass.write(data, gv)

    def read_cat_data(self, data: core.Data):
        self.cat_id = data.read_short()
        self.cat_form = data.read_short()

    def write_cat_data(self, data: core.Data):
        data.write_short(self.cat_id)
        data.write_short(self.cat_form)

    def serialize(self) -> dict[str, Any]:
        return {
            "play_time": self.play_time,
            "gold_pass": self.gold_pass.serialize(),
            "cat_id": self.cat_id,
            "cat_form": self.cat_form,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> OfficerPass:
        officer_pass = OfficerPass(
            data.get("play_time", 0),
        )
        officer_pass.gold_pass = core.NyankoClub.deserialize(
            data.get("gold_pass", {})
        )
        officer_pass.cat_id = data.get("cat_id", 0)
        officer_pass.cat_form = data.get("cat_form", 0)
        return officer_pass

    def __repr__(self):
        return f"OfficerPass({self.play_time}, {self.gold_pass}, {self.cat_id}, {self.cat_form})"

    def __str__(self):
        return self.__repr__()

    def reset(self, save_file: core.SaveFile):
        self.cat_id = 0
        self.cat_form = 0
        self.play_time = 0
        self.gold_pass.remove_gold_pass(save_file)

    @staticmethod
    def fix_crash(save_file: core.SaveFile):
        officer_pass = save_file.officer_pass
        officer_pass.reset(save_file)

        color.ColoredText.localize("officer_pass_fixed")


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/matatabi.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias


class Fruit:
    def __init__(
        self,
        id: int,
        seed: bool,
        group: int,
        sort: int,
        require: int | None = None,
        text: str | None = None,
        grow_up: list[int] | None = None,
    ):
        self.id = id
        self.seed = seed
        self.group = group
        self.sort = sort
        self.require = require
        self.text = text
        self.grow_up = grow_up


class Matatabi:
    def __init__(self, save_file: core.SaveFile):
        self.save_file = save_file
        self.matatabi = self.__get_matatabi()
        self.gatya_item_names = core.core_data.get_gatya_item_names(
            self.save_file
        )

    def __get_matatabi(self) -> list[Fruit] | None:
        gdg = core.core_data.get_game_data_getter(self.save_file)
        data = gdg.download("DataLocal", "Matatabi.tsv")
        if data is None:
            return None
        csv = core.CSV(data, "\t")
        matatabi: list[Fruit] = []
        for line in csv.lines[1:]:
            id = line[0].to_int()
            seed = line[1].to_bool()
            group = line[2].to_int()
            sort = line[3].to_int()
            if len(line) > 4:
                require = line[4].to_int()
            else:
                require = None
            if len(line) > 5:
                text = line[5].to_str()
            else:
                text = None
            if len(line) > 6:
                grow_up = [item.to_int() for item in line[6:]]
            else:
                grow_up = None
            matatabi.append(
                Fruit(id, seed, group, sort, require, text, grow_up)
            )

        return matatabi

    def get_names(self) -> list[str | None] | None:
        if self.matatabi is None:
            return None

        ids = [fruit.id for fruit in self.matatabi]
        names = [self.gatya_item_names.get_name(id) for id in ids]
        return names


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/my_sale.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias


class MySale:
    def __init__(self, dict_1: dict[int, int], dict_2: dict[int, bool]):
        self.dict_1 = dict_1
        self.dict_2 = dict_2

    @staticmethod
    def init() -> MySale:
        return MySale({}, {})

    @staticmethod
    def read_bonus_hash(stream: core.Data):
        variable_length = stream.read_variable_length_int()
        dict_1 = {}
        for _ in range(variable_length):
            key = stream.read_variable_length_int()
            value = stream.read_variable_length_int()
            dict_1[key] = value

        variable_length = stream.read_variable_length_int()
        dict_2 = {}
        for _ in range(variable_length):
            key = stream.read_variable_length_int()
            value = stream.read_byte()
            dict_2[key] = value

        return MySale(dict_1, dict_2)

    def write_bonus_hash(self, stream: core.Data):
        stream.write_variable_length_int(len(self.dict_1))
        for key, value in self.dict_1.items():
            stream.write_variable_length_int(key)
            stream.write_variable_length_int(value)

        stream.write_variable_length_int(len(self.dict_2))
        for key, value in self.dict_2.items():
            stream.write_variable_length_int(key)
            stream.write_byte(value)

    def serialize(self) -> dict[str, Any]:
        return {
            "dict_1": self.dict_1,
            "dict_2": self.dict_2,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> MySale:
        return MySale(data.get("dict_1", {}), data.get("dict_2", {}))

    def __repr__(self) -> str:
        return f"MySale(dict_1={self.dict_1}, dict_2={self.dict_2})"

    def __str__(self) -> str:
        return f"MySale(dict_1={self.dict_1}, dict_2={self.dict_2})"


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/beacon_base.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias


class BeaconEventListScene:
    def __init__(
        self,
        int_dict: dict[int, int],
        str_dict: dict[int, list[str]],
        bool_dict: dict[int, bool],
    ):
        self.int_array = int_dict
        self.str_array = str_dict
        self.bool_array = bool_dict

    @staticmethod
    def init() -> BeaconEventListScene:
        return BeaconEventListScene({}, {}, {})

    @staticmethod
    def read(stream: core.Data) -> BeaconEventListScene:
        int_dict = {}
        str_dict = {}
        bool_dict = {}
        for _ in range(stream.read_int()):
            int_dict[stream.read_int()] = stream.read_int()
        for _ in range(stream.read_int()):
            str_dict[stream.read_int()] = stream.read_string_list()
        for _ in range(stream.read_int()):
            bool_dict[stream.read_int()] = stream.read_bool()
        return BeaconEventListScene(int_dict, str_dict, bool_dict)

    def write(self, stream: core.Data):
        stream.write_int(len(self.int_array))
        for key, value in self.int_array.items():
            stream.write_int(key)
            stream.write_int(value)
        stream.write_int(len(self.str_array))
        for key, value in self.str_array.items():
            stream.write_int(key)
            stream.write_string_list(value)
        stream.write_int(len(self.bool_array))
        for key, value in self.bool_array.items():
            stream.write_int(key)
            stream.write_bool(value)

    def serialize(self) -> dict[str, Any]:
        return {
            "int_array": self.int_array,
            "str_array": self.str_array,
            "bool_array": self.bool_array,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> BeaconEventListScene:
        return BeaconEventListScene(
            data.get("int_array", []),
            data.get("str_array", []),
            data.get("bool_array", []),
        )

    def __repr__(self):
        return f"BeaconEventListScene({self.int_array}, {self.str_array}, {self.bool_array})"

    def __str__(self):
        return f"BeaconEventListScene({self.int_array}, {self.str_array}, {self.bool_array})"


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/playtime.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from dataclasses import dataclass

import core_init as core  # core alias
from cli_main import color, dialog_creator  # was: from bcsfe.cli


@dataclass
class PlayTime:
    frames: int

    @staticmethod
    def get_fps() -> int:
        return 30

    @property
    def seconds(self) -> int:
        return self.frames // self.get_fps()

    @property
    def minutes(self) -> int:
        return self.seconds // 60

    @property
    def hours(self) -> int:
        return self.minutes // 60

    @property
    def just_seconds(self) -> int:
        return self.seconds % 60

    @property
    def just_minutes(self) -> int:
        return self.minutes % 60

    @property
    def just_hours(self) -> int:
        return self.hours % 60

    @staticmethod
    def from_hours(hours: int) -> PlayTime:
        return PlayTime(hours * 60 * 60 * PlayTime.get_fps())

    @staticmethod
    def from_minutes(minutes: int) -> PlayTime:
        return PlayTime(minutes * 60 * PlayTime.get_fps())

    @staticmethod
    def from_seconds(seconds: int) -> PlayTime:
        return PlayTime(seconds * PlayTime.get_fps())

    @staticmethod
    def from_hours_mins_secs(
        hours: int, minutes: int, seconds: int
    ) -> PlayTime:
        return (
            PlayTime.from_hours(hours)
            + PlayTime.from_minutes(minutes)
            + PlayTime.from_seconds(seconds)
        )

    def __add__(self, other: PlayTime) -> PlayTime:
        return PlayTime(self.frames + other.frames)


def edit(save_file: core.SaveFile):
    play_time = PlayTime(save_file.officer_pass.play_time)
    color.ColoredText.localize(
        "playtime_current",
        hours=play_time.hours,
        minutes=play_time.just_minutes,
        seconds=play_time.just_seconds,
        frames=play_time.frames,
    )
    hours, _ = dialog_creator.IntInput().get_input("playtime_hours_prompt", {})
    if hours is None:
        return
    minutes, _ = dialog_creator.IntInput().get_input(
        "playtime_minutes_prompt", {}
    )
    if minutes is None:
        return
    seconds, _ = dialog_creator.IntInput().get_input(
        "playtime_seconds_prompt", {}
    )
    if seconds is None:
        return

    play_time = PlayTime.from_hours_mins_secs(hours, minutes, seconds)
    save_file.officer_pass.play_time = play_time.frames
    color.ColoredText.localize(
        "playtime_edited",
        hours=play_time.hours,
        minutes=play_time.just_minutes,
        seconds=play_time.just_seconds,
        frames=play_time.frames,
    )


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/unlock_popups.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias


class Popup:
    def __init__(self, seen: bool):
        self.seen = seen

    @staticmethod
    def init() -> Popup:
        return Popup(False)

    @staticmethod
    def read(stream: core.Data) -> Popup:
        seen = stream.read_bool()
        return Popup(seen)

    def write(self, stream: core.Data):
        stream.write_bool(self.seen)

    def serialize(self) -> bool:
        return self.seen

    @staticmethod
    def deserialize(data: bool) -> Popup:
        return Popup(data)

    def __repr__(self) -> str:
        return f"Popup(seen={self.seen!r})"

    def __str__(self) -> str:
        return self.__repr__()


class UnlockPopups:
    def __init__(self, popups: dict[int, Popup]):
        self.popups = popups

    @staticmethod
    def init() -> UnlockPopups:
        return UnlockPopups({})

    @staticmethod
    def read(stream: core.Data) -> UnlockPopups:
        total = stream.read_int()
        popups: dict[int, Popup] = {}
        for _ in range(total):
            key = stream.read_int()
            popups[key] = Popup.read(stream)
        return UnlockPopups(popups)

    def write(self, stream: core.Data):
        stream.write_int(len(self.popups))
        for key, popup in self.popups.items():
            stream.write_int(key)
            popup.write(stream)

    def serialize(self) -> dict[int, bool]:
        return {key: popup.serialize() for key, popup in self.popups.items()}

    @staticmethod
    def deserialize(data: dict[int, bool]) -> UnlockPopups:
        return UnlockPopups(
            {int(key): Popup.deserialize(popup) for key, popup in data.items()}
        )

    def __repr__(self) -> str:
        return f"Popups(popups={self.popups!r})"

    def __str__(self) -> str:
        return self.__repr__()


class UnlockPopupLine:
    def __init__(
        self,
        popup_id: int,
        enabled: bool,
        conditions: int,
        stage: int,
        map_conditions: int,
        user_rank: int,
        get_char_id1: int,
        get_char_id2: int,
        os_id: int,
        unlock_eye_1_id: int,
        add_level1: int,
        unlock_eye_2_id: int,
        add_level2: int,
        unlock_plus_id: int,
        add_level: int,
        skill_id: int,
        item_id: int,
        num: int,
        help_enabled: bool,
    ):
        self.popup_id = popup_id
        self.enabled = enabled
        self.conditions = conditions
        self.stage = stage
        self.map_conditions = map_conditions
        self.user_rank = user_rank
        self.get_char_id1 = get_char_id1
        self.get_char_id2 = get_char_id2
        self.os_id = os_id
        self.unlock_eye_1_id = unlock_eye_1_id
        self.add_level1 = add_level1
        self.unlock_eye_2_id = unlock_eye_2_id
        self.add_level2 = add_level2
        self.unlock_plus_id = unlock_plus_id
        self.add_level = add_level
        self.skill_id = skill_id
        self.item_id = item_id
        self.num = num
        self.help_enabled = help_enabled

    @staticmethod
    def from_csv_row(row: core.Row) -> UnlockPopupLine:
        return UnlockPopupLine(
            row.next_int(),
            row.next_bool(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_int(),
            row.next_bool(),
        )


class UnlockPopupData:
    def __init__(self, popups: list[UnlockPopupLine]):
        self.popups = popups

    @staticmethod
    def from_csv(csv: core.CSV) -> UnlockPopupData:
        popups: list[UnlockPopupLine] = []
        for line in csv.lines[1:]:
            popups.append(UnlockPopupLine.from_csv_row(line))

        return UnlockPopupData(popups)

    @staticmethod
    def from_save(save_file: core.SaveFile) -> UnlockPopupData | None:
        gdg = core.core_data.get_game_data_getter(save_file)
        data = gdg.download("DataLocal", "unlockPopup.tsv")
        if data is None:
            return None

        csv = core.CSV(data, "\t")

        return UnlockPopupData.from_csv(csv)
