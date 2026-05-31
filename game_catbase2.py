# ======================================================================
# game_catbase2.py
# ======================================================================


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/mission.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any

import core_init as core  # core alias
from cli_main import color, dialog_creator  # was: from bcsfe.cli


class Mission:
    def __init__(
        self,
        clear_state: int | None = None,
        requirement: int | None = None,
        progress_type: int | None = None,
        gamatoto_value: int | None = None,
        nyancombo_value: int | None = None,
        user_rank_value: int | None = None,
        expiry_value: int | None = None,
        preparing_value: int | bool | None = None,
    ):
        self.clear_state = clear_state
        self.requirement = requirement
        self.progress_type = progress_type
        self.gamatoto_value = gamatoto_value
        self.nyancombo_value = nyancombo_value
        self.user_rank_value = user_rank_value
        self.expiry_value = expiry_value
        self.preparing_value = preparing_value

    @staticmethod
    def init() -> Mission:
        return Mission(
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
        )

    def serialize(self) -> dict[str, Any]:
        return {
            "clear_state": self.clear_state,
            "requirement": self.requirement,
            "progress_type": self.progress_type,
            "gamatoto_value": self.gamatoto_value,
            "nyancombo_value": self.nyancombo_value,
            "user_rank_value": self.user_rank_value,
            "expiry_value": self.expiry_value,
            "preparing_value": self.preparing_value,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Mission:
        return Mission(
            data["clear_state"],
            data["requirement"],
            data["progress_type"],
            data["gamatoto_value"],
            data["nyancombo_value"],
            data["user_rank_value"],
            data["expiry_value"],
            data["preparing_value"],
        )

    def __repr__(self):
        return f"Mission({self.clear_state}, {self.requirement}, {self.progress_type}, {self.gamatoto_value}, {self.nyancombo_value}, {self.user_rank_value}, {self.expiry_value}, {self.preparing_value})"

    def __str__(self):
        return self.__repr__()


class Missions:
    def __init__(
        self,
        clear_states: dict[int, int],
        requirements: dict[int, int],
        progress_types: dict[int, int],
        gamatoto_values: dict[int, int],
        nyancombo_values: dict[int, int],
        user_rank_values: dict[int, int],
        expiry_values: dict[int, int],
        preparing_values: dict[int, int | bool],
    ):
        self.clear_states = clear_states
        self.requirements = requirements
        self.progress_types = progress_types
        self.gamatoto_values = gamatoto_values
        self.nyancombo_values = nyancombo_values
        self.user_rank_values = user_rank_values
        self.expiry_values = expiry_values
        self.preparing_values = preparing_values
        self.weekly_missions: dict[int, bool] = {}

    @staticmethod
    def init() -> Missions:
        return Missions(
            {},
            {},
            {},
            {},
            {},
            {},
            {},
            {},
        )

    @staticmethod
    def read(stream: core.Data, gv: core.GameVersion) -> Missions:
        clear_states: dict[int, int] = stream.read_int_int_dict()
        requirements: dict[int, int] = stream.read_int_int_dict()
        progress_types: dict[int, int] = stream.read_int_int_dict()
        gamatoto_values: dict[int, int] = stream.read_int_int_dict()
        nyancombo_values: dict[int, int] = stream.read_int_int_dict()
        user_rank_values: dict[int, int] = stream.read_int_int_dict()
        expiry_values: dict[int, int] = stream.read_int_int_dict()
        preparing_values: dict[int, int | bool] = {}

        for _ in range(stream.read_int()):
            key = stream.read_int()
            if gv < 90300:
                preparing_values[key] = stream.read_bool()
            else:
                preparing_values[key] = stream.read_int()

        return Missions(
            clear_states,
            requirements,
            progress_types,
            gamatoto_values,
            nyancombo_values,
            user_rank_values,
            expiry_values,
            preparing_values,
        )

    def write(self, stream: core.Data, gv: core.GameVersion):
        stream.write_int_int_dict(self.clear_states)
        stream.write_int_int_dict(self.requirements)
        stream.write_int_int_dict(self.progress_types)
        stream.write_int_int_dict(self.gamatoto_values)
        stream.write_int_int_dict(self.nyancombo_values)
        stream.write_int_int_dict(self.user_rank_values)
        stream.write_int_int_dict(self.expiry_values)

        stream.write_int(len(self.preparing_values))
        for key, value in self.preparing_values.items():
            stream.write_int(key)
            if gv < 90300:
                stream.write_bool(bool(value))
            else:
                stream.write_int(int(value))

    def read_weekly_missions(self, stream: core.Data):
        self.weekly_missions: dict[int, bool] = {}
        for _ in range(stream.read_int()):
            key = stream.read_int()
            self.weekly_missions[key] = stream.read_bool()

    def write_weekly_missions(self, stream: core.Data):
        stream.write_int(len(self.weekly_missions))
        for key, value in self.weekly_missions.items():
            stream.write_int(key)
            stream.write_bool(value)

    def serialize(self) -> dict[str, Any]:
        return {
            "clear_states": self.clear_states,
            "requirements": self.requirements,
            "progress_types": self.progress_types,
            "gamatoto_values": self.gamatoto_values,
            "nyancombo_values": self.nyancombo_values,
            "user_rank_values": self.user_rank_values,
            "expiry_values": self.expiry_values,
            "preparing_values": self.preparing_values,
            "weekly_missions": self.weekly_missions,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]):
        missions = Missions(
            data.get("clear_states", {}),
            data.get("requirements", {}),
            data.get("progress_types", {}),
            data.get("gamatoto_values", {}),
            data.get("nyancombo_values", {}),
            data.get("user_rank_values", {}),
            data.get("expiry_values", {}),
            data.get("preparing_values", {}),
        )
        missions.weekly_missions = data.get("weekly_missions", {})
        return missions

    def __repr__(self):
        return f"<Missions {self.serialize()}>"

    def __str__(self):
        return self.__repr__()

    @staticmethod
    def edit_missions(save_file: core.SaveFile):
        missions = save_file.missions

        names = core.core_data.get_mission_names(save_file)
        conditions = core.core_data.get_mission_conditions(save_file)
        if names.names is None or conditions.conditions is None:
            return
        options: list[str] = []
        mssion_ids: list[int] = []
        for mission_id, name in names.names.items():
            if mission_id in missions.clear_states:
                name = name.split("<br>")[0]
                condition = conditions.conditions.get(mission_id)
                if not condition:
                    continue
                name = name.replace("%d", str(condition.progress_count))
                if "%@" in name and len(condition.conditions_value) > 2:
                    name = name.replace(
                        "%@", str(condition.conditions_value[2])
                    )
                options.append(name)
                mssion_ids.append(mission_id)

        re_claim = dialog_creator.ChoiceInput.from_reduced(
            ["complete_reward", "complete_claim", "uncomplete"],
            dialog="select_mission_claim",
            single_choice=True,
        ).single_choice()
        if re_claim is None:
            return
        re_claim -= 1

        choices, _ = dialog_creator.ChoiceInput.from_reduced(
            options, dialog="select_missions"
        ).multiple_choice(localized_options=False)
        if choices is None:
            return
        for choice in choices:
            mission_id = mssion_ids[choice]
            if re_claim == 0:
                missions.clear_states[mission_id] = 2
                condition = conditions.get_condition(mission_id)
                if condition is not None:
                    missions.requirements[mission_id] = condition.progress_count
            elif re_claim == 1:
                missions.clear_states[mission_id] = 4
                condition = conditions.get_condition(mission_id)
                if condition is not None:
                    missions.requirements[mission_id] = condition.progress_count
            elif re_claim == 2:
                missions.clear_states[mission_id] = 0
                if mission_id in missions.requirements:
                    missions.requirements[mission_id] = 0

        color.ColoredText.localize("missions_edited")


class MissionCondition:
    def __init__(
        self,
        mission_id: int,
        mission_type: int,
        conditions_type: int,
        progress_count: int,
        conditions_value: list[int],
    ):
        self.mission_id = mission_id
        self.mission_type = mission_type
        self.conditions_type = conditions_type
        self.progress_count = progress_count
        self.conditions_value = conditions_value


class MissionConditions:
    def __init__(self, save: core.SaveFile):
        self.save = save
        self.conditions = self.get_conditions()

    def get_conditions(self) -> dict[int, MissionCondition] | None:
        file_name = "Mission_Condition.csv"
        gdg = core.core_data.get_game_data_getter(self.save)
        file = gdg.download("DataLocal", file_name)
        if file is None:
            return None
        csv = core.CSV(file)
        conditions: dict[int, MissionCondition] = {}
        for row in csv:
            conditions[row[0].to_int()] = MissionCondition(
                row[0].to_int(),
                row[1].to_int(),
                row[2].to_int(),
                row[3].to_int(),
                row[4:].to_int_list(),
            )
        return conditions

    def get_condition(self, mission_id: int) -> MissionCondition | None:
        if self.conditions is None:
            return None
        return self.conditions.get(mission_id)


class MissionNames:
    def __init__(self, save: core.SaveFile):
        self.save = save
        self.names = self.get_names()

    def get_names(self) -> dict[int, str] | None:
        file_name = "Mission_Name.csv"
        gdg = core.core_data.get_game_data_getter(self.save)
        file = gdg.download("resLocal", file_name)
        if file is None:
            return None
        csv = core.CSV(
            file, delimiter=core.Delimeter.from_country_code_res(self.save.cc)
        )
        names: dict[int, str] = {}
        for row in csv:
            names[row[0].to_int()] = row[1].to_str()
        return names


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/medals.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias
from cli_main import color, dialog_creator  # was: from bcsfe.cli


class Medals:
    def __init__(
        self,
        u1: int,
        u2: int,
        u3: int,
        medal_data_1: list[int],
        medal_data_2: dict[int, int],
        ub: bool,
    ):
        self.u1 = u1
        self.u2 = u2
        self.u3 = u3
        self.medal_data_1 = medal_data_1
        self.medal_data_2 = medal_data_2
        self.ub = ub

    @staticmethod
    def init() -> Medals:
        return Medals(0, 0, 0, [], {}, False)

    @staticmethod
    def read(data: core.Data) -> Medals:
        u1 = data.read_int()
        u2 = data.read_int()
        u3 = data.read_int()
        total_medals = data.read_short()
        medal_data_1 = data.read_short_list(total_medals)
        total_medals = data.read_short()
        medal_data_2: dict[int, int] = {}
        for _ in range(total_medals):
            key = data.read_short()
            value = data.read_byte()
            medal_data_2[key] = value
        ub = data.read_bool()
        return Medals(u1, u2, u3, medal_data_1, medal_data_2, ub)

    def write(self, data: core.Data) -> None:
        data.write_int(self.u1)
        data.write_int(self.u2)
        data.write_int(self.u3)
        data.write_short(len(self.medal_data_1))
        data.write_short_list(self.medal_data_1, write_length=False)
        data.write_short(len(self.medal_data_2))
        for key, value in self.medal_data_2.items():
            data.write_short(key)
            data.write_byte(value)
        data.write_bool(self.ub)

    def serialize(self) -> dict[str, Any]:
        return {
            "u1": self.u1,
            "u2": self.u2,
            "u3": self.u3,
            "medal_data_1": self.medal_data_1,
            "medal_data_2": self.medal_data_2,
            "ub": self.ub,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Medals:
        return Medals(
            data.get("u1", 0),
            data.get("u2", 0),
            data.get("u3", 0),
            data.get("medal_data_1", []),
            data.get("medal_data_2", {}),
            data.get("ub", False),
        )

    def __repr__(self) -> str:
        return (
            f"Medals(u1={self.u1}, u2={self.u2}, u3={self.u3}, "
            f"medal_data_1={self.medal_data_1}, medal_data_2={self.medal_data_2}, "
            f"ub={self.ub})"
        )

    def __str__(self) -> str:
        return self.__repr__()

    def has_medal(self, medal_id: int) -> bool:
        return medal_id in self.medal_data_1

    @staticmethod
    def edit_medals(save_file: core.SaveFile):
        medals = save_file.medals
        medal_names = core.core_data.get_medal_names(save_file)
        if medal_names.medal_names is None:
            return
        options = ["add_medals", "remove_medals"]
        choice = dialog_creator.ChoiceInput.from_reduced(
            options, dialog="medal_add_remove_dialog", single_choice=True
        ).single_choice()
        if choice is None:
            return
        choice -= 1
        add_medals = choice == 0

        medals_to_choose_from: list[tuple[int, str]] = []
        for i, medal in enumerate(medal_names.medal_names):
            if len(medal) == 0:
                continue
            if medals.has_medal(i) == add_medals:
                continue
            key = "medal_string"
            string = core.core_data.local_manager.get_key(
                key, medal_name=medal[0], medal_req=medal[1]
            )
            medals_to_choose_from.append((i, string))
        if len(medals_to_choose_from) == 0:
            return
        options = [medal[1] for medal in medals_to_choose_from]
        choices, _ = dialog_creator.ChoiceInput.from_reduced(
            options, dialog="select_medals"
        ).multiple_choice()
        if choices is None:
            return
        for choice in choices:
            medal_id = medals_to_choose_from[choice][0]
            if add_medals:
                medals.add_medal(medal_id)
            else:
                medals.remove_medal(medal_id)

        if add_medals:
            color.ColoredText.localize("medals_added")
        else:
            color.ColoredText.localize("medals_removed")

    def add_medal(self, medal_id: int) -> None:
        if self.has_medal(medal_id):
            return
        self.medal_data_1.append(medal_id)
        self.medal_data_2[medal_id] = 0

    def remove_medal(self, medal_id: int) -> None:
        if medal_id in self.medal_data_2:
            del self.medal_data_2[medal_id]
        if medal_id in self.medal_data_1:
            self.medal_data_1.remove(medal_id)


class MedalNames:
    def __init__(self, save_file: core.SaveFile):
        self.save_file = save_file
        self.medal_names = self.get_medal_names()

    def get_medal_names(self) -> list[list[str]] | None:
        file_name = "medalname.tsv"
        gdg = core.core_data.get_game_data_getter(self.save_file)
        data = gdg.download("resLocal", file_name)
        if data is None:
            return None
        csv = core.CSV(data, delimiter="\t")
        names: list[list[str]] = []
        for row in csv:
            names.append(row.to_str_list())
        return names

    def get_medal_name(self, medal_id: int) -> list[str] | None:
        if self.medal_names is None:
            return None
        if medal_id < 0 or medal_id >= len(self.medal_names):
            return []
        return self.medal_names[medal_id]


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/special_skill.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations, division
import core_init as core  # core alias

from typing import Any

from cli_main import dialog_creator, color  # was: from bcsfe.cli


class SpecialSkill:
    def __init__(self, upg: core.Upgrade):
        self.upgrade = upg
        self.seen = 0
        self.max_upgrade_level = core.Upgrade(0, 0)

    @staticmethod
    def init() -> SpecialSkill:
        return SpecialSkill(core.Upgrade(0, 0))

    @staticmethod
    def read_upgrade(stream: core.Data) -> SpecialSkill:
        up = core.Upgrade.read(stream)
        return SpecialSkill(up)

    def write_upgrade(self, stream: core.Data):
        self.upgrade.write(stream)

    def read_seen(self, stream: core.Data):
        self.seen = stream.read_int()

    def write_seen(self, stream: core.Data):
        stream.write_int(self.seen)

    def read_max_upgrade_level(self, stream: core.Data):
        level = core.Upgrade.read(stream)
        self.max_upgrade_level = level

    def write_max_upgrade_level(self, stream: core.Data):
        self.max_upgrade_level.write(stream)

    def serialize(self) -> dict[str, Any]:
        return {
            "upgrade": self.upgrade.serialize(),
            "seen": self.seen,
            "max_upgrade_level": self.max_upgrade_level.serialize(),
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> SpecialSkill:
        skill = SpecialSkill(core.Upgrade.deserialize(data.get("upgrade", {})))
        skill.seen = data.get("seen", 0)
        skill.max_upgrade_level = core.Upgrade.deserialize(
            data.get("max_upgrade_level", {})
        )
        return skill

    def __repr__(self) -> str:
        return f"Skill(upgrade={self.upgrade}, seen={self.seen}, max_upgrade_level={self.max_upgrade_level})"

    def __str__(self) -> str:
        return self.__repr__()

    def set_upgrade(
        self,
        upgrade: core.Upgrade,
        only_plus: bool = False,
        max_base: int | None = None,
        max_plus: int | None = None,
    ):
        if max_base is not None:
            upgrade.base = min(upgrade.base, max_base)
        if max_plus is not None:
            upgrade.plus = min(upgrade.plus, max_plus)

        base = upgrade.base
        plus = upgrade.plus

        if base != -1 and not only_plus:
            self.upgrade.base = upgrade.get_random_base(max_base)
        if plus != -1:
            self.upgrade.plus = upgrade.get_random_plus(max_plus)


class SpecialSkills:
    def __init__(self, skills: list[SpecialSkill]):
        self.skills = skills

    def get_upgrade(self, valid_skill_id: int) -> SpecialSkill:
        if valid_skill_id >= 1:
            valid_skill_id += 1

        return self.skills[valid_skill_id]

    def set_upgrade(
        self,
        valid_skill_id: int,
        upgrade: core.Upgrade,
        max_base: int | None = None,
        max_plus: int | None = None,
    ):
        u = upgrade.copy()
        valid_skills = self.get_valid_skills()
        valid_skills[valid_skill_id].set_upgrade(
            u, max_base=max_base, max_plus=max_plus
        )

        if (
            valid_skill_id == 0
        ):  # if it is a cat cannon power upgrade, mirror the upgrade to the hidden cat cannon power special skill
            self.skills[1].set_upgrade(u, max_base=max_base, max_plus=max_plus)

    @staticmethod
    def init() -> SpecialSkills:
        skills = [SpecialSkill.init() for _ in range(11)]
        return SpecialSkills(skills)

    def get_valid_skills(self) -> list[SpecialSkill]:
        new_skills: list[SpecialSkill] = []
        for i, skill in enumerate(self.skills):
            if i == 1:
                continue
            new_skills.append(skill)

        return new_skills

    @staticmethod
    def read_upgrades(stream: core.Data) -> SpecialSkills:
        total_skills = 11

        skills: list[SpecialSkill] = []
        for _ in range(total_skills):
            skills.append(SpecialSkill.read_upgrade(stream))

        return SpecialSkills(skills)

    def write_upgrades(self, stream: core.Data):
        for skill in self.skills:
            skill.write_upgrade(stream)

    def read_gatya_seen(self, stream: core.Data):
        for skill in self.get_valid_skills():
            skill.read_seen(stream)

    def write_gatya_seen(self, stream: core.Data):
        for skill in self.get_valid_skills():
            skill.write_seen(stream)

    def read_max_upgrade_levels(self, stream: core.Data):
        for skill in self.skills:
            skill.read_max_upgrade_level(stream)

    def write_max_upgrade_levels(self, stream: core.Data):
        for skill in self.skills:
            skill.write_max_upgrade_level(stream)

    def serialize(self) -> list[dict[str, Any]]:
        return [skill.serialize() for skill in self.skills]

    @staticmethod
    def deserialize(data: list[dict[str, Any]]) -> SpecialSkills:
        skills = SpecialSkills([])
        for skill in data:
            skills.skills.append(SpecialSkill.deserialize(skill))

        return skills

    def __repr__(self) -> str:
        return f"Skills(skills={self.skills})"

    def __str__(self) -> str:
        return f"Skills(skills={self.skills})"

    def edit(self, save_file: core.SaveFile):
        names_o = core.core_data.get_gatya_item_names(save_file)
        items = core.core_data.get_gatya_item_buy(save_file).get_by_category(2)
        if items is None:
            return
        names: list[str] = []
        for item in items:
            name = names_o.get_name(item.id)
            if name is None:
                return
            names.append(name)
        ids, _ = dialog_creator.ChoiceInput.from_reduced(
            names, [], {}, "special_skills_dialog"
        ).multiple_choice()
        if not ids:
            return
        skills = self.get_valid_skills()
        if len(ids) == 1:
            option_id = 0
        else:
            options: list[str] = [
                "upgrade_individual_skill",
                "upgrade_all_skills",
            ]
            option_id = dialog_creator.ChoiceInput(
                options, options, [], {}, "upgrade_skills_select_mod", True
            ).single_choice()
            if option_id is None:
                return
            option_id -= 1

        ability_data = core.core_data.get_ability_data(save_file)
        if ability_data.ability_data is None:
            return
        success = False
        if option_id == 0:
            for id in ids:
                color.ColoredText.localize(
                    "selected_skill_upgrades",
                    name=names[id],
                    base_level=skills[id].upgrade.base + 1,
                    plus_level=skills[id].upgrade.plus,
                )
                ability = ability_data.get_ability_data_item(id)
                if ability is None:
                    continue
                upgrade, should_exit = core.Upgrade.get_user_upgrade(
                    ability.max_base_level - 1, ability.max_plus_level
                )
                if should_exit:
                    return
                if upgrade is not None:
                    self.set_upgrade(id, upgrade)
                    color.ColoredText.localize(
                        "selected_skill_upgraded",
                        name=names[id],
                        base_level=skills[id].upgrade.base + 1,
                        plus_level=skills[id].upgrade.plus,
                    )
                    success = True

        elif option_id == 1:
            max_base_level = max(
                [ability.max_base_level for ability in ability_data.ability_data]
            )
            max_plus_level = max(
                [ability.max_plus_level for ability in ability_data.ability_data]
            )
            upgrade, should_exit = core.Upgrade.get_user_upgrade(
                max_base_level - 1, max_plus_level
            )
            if should_exit or upgrade is None:
                return
            disable_maxes = core.core_data.config.get_bool(core.ConfigKey.DISABLE_MAXES)
            for id in ids:
                max_base_level = ability_data.ability_data[id].max_base_level - 1
                max_plus_level = ability_data.ability_data[id].max_plus_level
                if disable_maxes:
                    max_base_level = None
                    max_plus_level = None

                self.set_upgrade(
                    id,
                    upgrade.copy(),
                    max_base=max_base_level,
                    max_plus=max_plus_level,
                )

                color.ColoredText.localize(
                    "selected_skill_upgraded",
                    name=names[id],
                    base_level=skills[id].upgrade.base + 1,
                    plus_level=skills[id].upgrade.plus,
                )
            success = True

        if success:
            color.ColoredText.localize("skills_edited")

    def get_from_id(self, id: int, only_valid: bool = True) -> SpecialSkill | None:
        if only_valid:
            skills = self.get_valid_skills()
        else:
            skills = self.skills
        if id >= len(skills) or id < 0:
            return None
        return skills[id]


class AbilityDataItem:
    def __init__(
        self,
        index: int,
        sell_price: int,
        gatya_rarity: int,
        max_base_level: int,
        max_plus_level: int,
        chapter_1_to_2_max_level: int,
    ):
        self.index = index
        self.sell_price = sell_price
        self.gatya_rarity = gatya_rarity
        self.max_base_level = max_base_level
        self.max_plus_level = max_plus_level
        self.chapter_1_to_2_max_level = chapter_1_to_2_max_level


class AbilityData:
    def __init__(self, save_file: core.SaveFile):
        self.save_file = save_file
        self.ability_data = self.get_ability_data()

    def get_ability_data(self) -> list[AbilityDataItem] | None:
        gdg = core.core_data.get_game_data_getter(self.save_file)
        data = gdg.download("DataLocal", "AbilityData.csv")
        if data is None:
            return None
        csv = core.CSV(data)
        ability_data: list[AbilityDataItem] = []
        for i, row in enumerate(csv):
            ability_data.append(
                AbilityDataItem(
                    i,
                    row[0].to_int(),
                    row[1].to_int(),
                    row[2].to_int(),
                    row[3].to_int(),
                    row[4].to_int(),
                )
            )
        return ability_data

    def get_ability_data_item(self, item_id: int) -> AbilityDataItem | None:
        if self.ability_data is None:
            return None
        return self.ability_data[item_id]


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/nyanko_club.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import datetime
import random
import time
from typing import Any

import core_init as core  # core alias
from cli_main import dialog_creator, color  # was: from bcsfe.cli


class NyankoClub:
    def __init__(
        self,
        officer_id: int,
        total_renewal_times: int,
        start_date_now: float,
        end_date_now: float,
        start_date_next: float,
        end_date_next: float,
        start_date_total: float,
        end_date_total: float,
        time_error_end: float,
        total_state_updates: int,
        login_bonus_date: float,
        claimed_rewards: dict[int, int],
        remaing_days_popup: float,
        first_popup_flag: bool,
        badge_flag: bool | None = None,
    ):
        self.officer_id = officer_id
        self.total_renewal_times = total_renewal_times
        self.start_date_now = start_date_now
        self.end_date_now = end_date_now
        self.start_date_next = start_date_next
        self.end_date_next = end_date_next
        self.start_date_total = start_date_total
        self.end_date_total = end_date_total
        self.time_error_end = time_error_end
        self.total_state_updates = total_state_updates
        self.login_bonus_date = login_bonus_date
        self.claimed_rewards = claimed_rewards
        self.remaing_days_popup = remaing_days_popup
        self.first_popup_flag = first_popup_flag
        self.badge_flag = badge_flag

    @staticmethod
    def init() -> NyankoClub:
        return NyankoClub(
            0,
            0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0,
            0.0,
            {},
            0.0,
            False,
            False,
        )

    @staticmethod
    def read(data: core.Data, gv: core.GameVersion) -> NyankoClub:
        officer_id = data.read_int()
        total_renewal_times = data.read_int()
        start_date_now = data.read_double()
        end_date_now = data.read_double()
        start_date_next = data.read_double()
        end_date_next = data.read_double()
        start_date_total = data.read_double()
        end_date_total = data.read_double()
        time_error_end = data.read_double()
        total_state_updates = data.read_int()
        login_bonus_date = data.read_double()
        claimed_rewards = data.read_int_int_dict()
        remaing_days_popup = data.read_double()
        first_popup_flag = data.read_bool()
        if gv >= 80100:
            badge_flag = data.read_bool()
        else:
            badge_flag = None
        return NyankoClub(
            officer_id,
            total_renewal_times,
            start_date_now,
            end_date_now,
            start_date_next,
            end_date_next,
            start_date_total,
            end_date_total,
            time_error_end,
            total_state_updates,
            login_bonus_date,
            claimed_rewards,
            remaing_days_popup,
            first_popup_flag,
            badge_flag,
        )

    def write(self, data: core.Data, gv: core.GameVersion):
        data.write_int(self.officer_id)
        data.write_int(self.total_renewal_times)
        data.write_double(self.start_date_now)
        data.write_double(self.end_date_now)
        data.write_double(self.start_date_next)
        data.write_double(self.end_date_next)
        data.write_double(self.start_date_total)
        data.write_double(self.end_date_total)
        data.write_double(self.time_error_end)
        data.write_int(self.total_state_updates)
        data.write_double(self.login_bonus_date)
        data.write_int_int_dict(self.claimed_rewards)
        data.write_double(self.remaing_days_popup)
        data.write_bool(self.first_popup_flag)
        if gv >= 80100:
            data.write_bool(self.badge_flag or False)

    def serialize(self) -> dict[str, Any]:
        return {
            "officer_id": self.officer_id,
            "total_renewal_times": self.total_renewal_times,
            "start_date_now": self.start_date_now,
            "end_date_now": self.end_date_now,
            "start_date_next": self.start_date_next,
            "end_date_next": self.end_date_next,
            "start_date_total": self.start_date_total,
            "end_date_total": self.end_date_total,
            "time_error_end": self.time_error_end,
            "total_state_updates": self.total_state_updates,
            "login_bonus_date": self.login_bonus_date,
            "claimed_rewards": self.claimed_rewards,
            "remaing_days_popup": self.remaing_days_popup,
            "first_popup_flag": self.first_popup_flag,
            "badge_flag": self.badge_flag,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> NyankoClub:
        return NyankoClub(
            data.get("officer_id", 0),
            data.get("total_renewal_times", 0),
            data.get("start_date_now", 0.0),
            data.get("end_date_now", 0.0),
            data.get("start_date_next", 0.0),
            data.get("end_date_next", 0.0),
            data.get("start_date_total", 0.0),
            data.get("end_date_total", 0.0),
            data.get("time_error_end", 0.0),
            data.get("total_state_updates", 0),
            data.get("login_bonus_date", 0.0),
            data.get("claimed_rewards", {}),
            data.get("remaing_days_popup", 0.0),
            data.get("first_popup_flag", False),
            data.get("badge_flag", False),
        )

    def __repr__(self):
        return f"<NyankoClub {self.officer_id}>"

    def __str__(self):
        return f"NyankoClub {self.officer_id}"

    def get_gold_pass(
        self, officer_id: int, total_days: int, save_file: core.SaveFile
    ):
        self.officer_id = officer_id
        start_date_now = int(time.time())
        end_date_now = (
            start_date_now + datetime.timedelta(days=total_days).total_seconds()
        )
        end_date_total = (
            start_date_now
            + datetime.timedelta(days=total_days * 2).total_seconds()
        )

        self.total_renewal_times = 2
        self.start_date_now = start_date_now
        self.end_date_now = end_date_now

        self.start_date_next = end_date_now
        self.end_date_next = end_date_total

        self.start_date_total = start_date_now
        self.end_date_total = end_date_total

        self.time_error_end = start_date_now

        self.total_state_updates = 2

        self.login_bonus_date = end_date_now

        self.remaing_days_popup = 0.0
        self.first_popup_flag = True
        self.badge_flag = False

        login = save_file.logins.get_login(5100)
        if login is not None:
            login.count = 0

        self.claimed_rewards = {}

    def remove_gold_pass(self, save_file: core.SaveFile):
        self.officer_id = -1
        self.total_renewal_times = 0
        self.start_date_now = 0.0
        self.end_date_now = 0.0
        self.start_date_next = 0.0
        self.end_date_next = 0.0
        self.start_date_total = 0.0
        self.end_date_total = 0.0
        self.time_error_end = 0.0
        self.total_state_updates = 0
        self.login_bonus_date = 0.0
        self.remaing_days_popup = 0.0
        self.first_popup_flag = False
        self.badge_flag = False

        login = save_file.logins.get_login(5100)
        if login is not None:
            login.count = 0

        self.claimed_rewards = {}

    @staticmethod
    def get_random_officer_id() -> int:
        return random.randint(1, 2**16 - 1)

    @staticmethod
    def edit_gold_pass(save_file: core.SaveFile):
        club = save_file.officer_pass.gold_pass

        officer_id = color.ColoredInput().localize("gold_pass_dialog").strip()
        if not officer_id:
            officer_id = NyankoClub.get_random_officer_id()

        if officer_id == "-1":
            officer_id = -1
        else:
            try:
                officer_id = int(officer_id)
            except ValueError:
                officer_id = NyankoClub.get_random_officer_id()
            officer_id = dialog_creator.IntInput().clamp_value(officer_id)

        if officer_id == -1:
            club.remove_gold_pass(save_file)
            color.ColoredText.localize("gold_pass_remove_success")
        else:
            club.get_gold_pass(officer_id, 30, save_file)
            color.ColoredText.localize("gold_pass_get_success", id=officer_id)


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/user_rank_rewards.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias
from cli_main import dialog_creator, color  # was: from bcsfe.cli


class RankGift:
    def __init__(
        self, index: int, threshold: int, rewards: list[tuple[int, int]]
    ):
        self.index = index
        self.threshold = threshold
        self.rewards = rewards

    def get_name(
        self, rank_gift_descriptions: RankGiftDescriptions
    ) -> str | None:
        return rank_gift_descriptions.get_name(self.threshold)


class RankGifts:
    def __init__(self, save_file: core.SaveFile):
        self.save_file = save_file
        self.rank_gift = self.read_rank_gift()

    def read_rank_gift(self) -> list[RankGift] | None:
        rank_gift: list[RankGift] = []
        gdg = core.core_data.get_game_data_getter(self.save_file)
        data = gdg.download("DataLocal", "rankGift.csv")
        if data is None:
            return None
        csv = core.CSV(data)
        for i, line in enumerate(csv):
            rewards: list[tuple[int, int]] = []
            for col in range(1, len(line), 2):
                value = line[col].to_int()
                if value == -1:
                    break
                rewards.append((value, line[col + 1].to_int()))
            rank_gift.append(RankGift(i, line[0].to_int(), rewards))
        return rank_gift

    def get_rank_gift(self, user_rank: int) -> RankGift | None:
        if self.rank_gift is None:
            return None
        for rank_gift in self.rank_gift:
            if rank_gift.threshold == user_rank:
                return rank_gift
        return None

    def get_all_rank_gifts(self, user_rank: int) -> list[RankGift] | None:
        if self.rank_gift is None:
            return None
        return [
            rank_gift
            for rank_gift in self.rank_gift
            if rank_gift.threshold <= user_rank
        ]

    def get_by_id(self, id: int) -> RankGift | None:
        if self.rank_gift is None:
            return None
        if id >= len(self.rank_gift) or id < 0:
            return None
        return self.rank_gift[id]

    def get_all_unlocked(self, user_rank: int) -> list[RankGift] | None:
        if self.rank_gift is None:
            return None

        return [
            rank_gift
            for rank_gift in self.rank_gift
            if rank_gift.threshold <= user_rank
        ]


class RankGiftDescription:
    def __init__(self, index: int, threshold: int, description: str):
        self.index = index
        self.threshold = threshold
        self.description = description


class RankGiftDescriptions:
    def __init__(self, save_file: core.SaveFile):
        self.save_file = save_file
        self.rank_gift_descriptions = self.read_rank_gift_descriptions()

    def read_rank_gift_descriptions(self) -> list[RankGiftDescription] | None:
        rank_gift_descriptions: list[RankGiftDescription] = []
        gdg = core.core_data.get_game_data_getter(self.save_file)
        data = gdg.download("resLocal", "user_info.tsv")
        if data is None:
            return None
        csv = core.CSV(data, delimiter="\t")
        for i, line in enumerate(csv):
            rank_gift_descriptions.append(
                RankGiftDescription(i, line[0].to_int(), line[1].to_str())
            )
        return rank_gift_descriptions

    def get_name(self, user_rank: int) -> str | None:
        if self.rank_gift_descriptions is None:
            return None
        for rank_gift_description in self.rank_gift_descriptions:
            if rank_gift_description.threshold == user_rank:
                return rank_gift_description.description
        return None


class Reward:
    def __init__(self, claimed: bool):
        self.claimed = claimed

    @staticmethod
    def init() -> Reward:
        return Reward(False)

    @staticmethod
    def read(stream: core.Data) -> Reward:
        return Reward(stream.read_bool())

    def write(self, stream: core.Data):
        stream.write_bool(self.claimed)

    def serialize(self) -> bool:
        return self.claimed

    @staticmethod
    def deserialize(data: bool) -> Reward:
        return Reward(data)

    def __repr__(self) -> str:
        return f"Reward(claimed={self.claimed})"

    def __str__(self) -> str:
        return self.__repr__()


class UserRankRewards:
    def __init__(self, rewards: list[Reward]):
        self.rewards = rewards
        self.rank_gifts: RankGifts | None = None

    def read_rank_gifts(self, save_file: core.SaveFile) -> RankGifts:
        if self.rank_gifts is None:
            self.rank_gifts = RankGifts(save_file)
        return self.rank_gifts

    @staticmethod
    def init(gv: core.GameVersion) -> UserRankRewards:
        if gv >= 30:
            total = 0
        else:
            total = 50
        rewards = [Reward.init() for _ in range(total)]
        return UserRankRewards(rewards)

    @staticmethod
    def read(stream: core.Data, gv: core.GameVersion) -> UserRankRewards:
        if gv >= 30:
            total = stream.read_int()
        else:
            total = 50
        rewards: list[Reward] = []
        for _ in range(total):
            rewards.append(Reward.read(stream))
        return UserRankRewards(rewards)

    def write(self, stream: core.Data, gv: core.GameVersion):
        if gv >= 30:
            stream.write_int(len(self.rewards))
        for reward in self.rewards:
            reward.write(stream)

    def serialize(self) -> list[bool]:
        return [reward.serialize() for reward in self.rewards]

    @staticmethod
    def deserialize(data: list[bool]) -> UserRankRewards:
        return UserRankRewards([Reward.deserialize(reward) for reward in data])

    def __repr__(self) -> str:
        return f"Rewards(rewards={self.rewards})"

    def __str__(self) -> str:
        return self.__repr__()

    def set_claimed(self, index: int, claimed: bool):
        self.rewards[index].claimed = claimed

    def edit(self, save_file: core.SaveFile):
        claim_choice = dialog_creator.ChoiceInput.from_reduced(
            ["claim", "unclaim", "fix_claimed"],
            dialog="claim_or_unclaim_ur",
            single_choice=True,
        ).single_choice()

        if claim_choice is None:
            return

        claim_choice -= 1

        rank_gifts = core.core_data.get_rank_gifts(save_file)
        if rank_gifts.rank_gift is None:
            return

        user_rank = save_file.calculate_user_rank()

        if claim_choice == 2:
            for rank_gift in rank_gifts.rank_gift:
                reward = self.rewards[rank_gift.index]
                if rank_gift.threshold > user_rank:
                    reward.claimed = False

            color.ColoredText.localize("ur_fix_claimed_success")
            return

        selected_rank_gifts: list[RankGift] = rank_gifts.rank_gift.copy()
        descriptions = core.core_data.get_rank_gift_descriptions(save_file)

        selected_rank_gifts.sort(key=lambda rank_gift: rank_gift.threshold)

        new_selected_rank_gifts: list[RankGift] = []

        for rank_gift in selected_rank_gifts:
            reward = self.rewards[rank_gift.index]
            if reward.claimed and claim_choice == 0:
                continue
            if not reward.claimed and claim_choice == 1:
                continue
            if rank_gift.threshold > user_rank:
                continue
            new_selected_rank_gifts.append(rank_gift)

        selected_rank_gifts = new_selected_rank_gifts

        selected_descriptions: list[str] = []
        for rank_gift in selected_rank_gifts:
            name = rank_gift.get_name(descriptions)
            if name is None:
                return
            description = name.replace("<br>", " ")
            # remove span tags
            start = description.find("<")
            while start != -1:
                end = description.find(">")
                description = description[:start] + description[end + 1 :]
                start = description.find("<")

            selected_descriptions.append(
                core.core_data.local_manager.get_key(
                    "ur_string",
                    description=description,
                    rank=rank_gift.threshold,
                )
            )

        ids, _ = dialog_creator.ChoiceInput.from_reduced(
            selected_descriptions, dialog="select_ur"
        ).multiple_choice(localized_options=False)
        if ids is None:
            return
        for id in ids:
            index = selected_rank_gifts[id].index
            self.set_claimed(index, claim_choice == 0)

        if claim_choice == 0:
            color.ColoredText.localize("ur_claimed_success")
        else:
            color.ColoredText.localize("ur_unclaimed_success")


def edit_user_rank_rewards(save_file: core.SaveFile):
    user_rank_rewards = save_file.user_rank_rewards
    user_rank_rewards.edit(save_file)


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/catbase/stamp.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias


class StampData:
    def __init__(
        self,
        current_stamp: int,
        collected_stamp: list[int],
        unknown: int,
        daily_reward: int,
    ):
        self.current_stamp = current_stamp
        self.collected_stamp = collected_stamp
        self.unknown = unknown
        self.daily_reward = daily_reward

    @staticmethod
    def init() -> StampData:
        return StampData(0, [0] * 30, 0, 0)

    @staticmethod
    def read(stream: core.Data) -> StampData:
        current_stamp = stream.read_int()
        collected_stamp = stream.read_int_list(30)
        unknown = stream.read_int()
        daily_reward = stream.read_int()
        return StampData(current_stamp, collected_stamp, unknown, daily_reward)

    def write(self, stream: core.Data):
        stream.write_int(self.current_stamp)
        stream.write_int_list(self.collected_stamp, write_length=False)
        stream.write_int(self.unknown)
        stream.write_int(self.daily_reward)

    def serialize(self) -> dict[str, Any]:
        return {
            "current_stamp": self.current_stamp,
            "collected_stamp": self.collected_stamp,
            "unknown": self.unknown,
            "daily_reward": self.daily_reward,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> StampData:
        return StampData(
            data.get("current_stamp", 0),
            data.get("collected_stamp", []),
            data.get("unknown", 0),
            data.get("daily_reward", 0),
        )

    def __repr__(self):
        return f"StampData({self.current_stamp}, {self.collected_stamp}, {self.unknown}, {self.daily_reward})"

    def __str__(self):
        return f"StampData({self.current_stamp}, {self.collected_stamp}, {self.unknown}, {self.daily_reward})"
