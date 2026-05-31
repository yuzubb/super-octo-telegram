# ======================================================================
# game_map_special.py
# ======================================================================


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/aku.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias
from cli_main import color  # was: from bcsfe.cli


class Stage:
    def __init__(self, clear_times: int):
        self.clear_times = clear_times

    @staticmethod
    def init() -> Stage:
        return Stage(0)

    @staticmethod
    def read(data: core.Data) -> Stage:
        clear_times = data.read_short()
        return Stage(clear_times)

    def write(self, data: core.Data):
        data.write_short(self.clear_times)

    def serialize(self) -> int:
        return self.clear_times

    @staticmethod
    def deserialize(data: int) -> Stage:
        return Stage(
            data,
        )

    def __repr__(self):
        return f"Stage({self.clear_times})"

    def __str__(self):
        return self.__repr__()

    def clear_stage(self, clear_count: int = 1):
        self.clear_times = clear_count


class Chapter:
    def __init__(self, current_stage: int, total_stages: int = 0):
        self.current_stage = current_stage
        self.stages: list[Stage] = [Stage.init() for _ in range(total_stages)]

    @staticmethod
    def init(total_stages: int) -> Chapter:
        return Chapter(0, total_stages)

    @staticmethod
    def read_current_stage(data: core.Data):
        current_stage = data.read_byte()
        return Chapter(current_stage)

    def write_current_stage(self, data: core.Data):
        data.write_byte(self.current_stage)

    def read_stages(self, data: core.Data, total_stages: int):
        self.stages = [Stage.read(data) for _ in range(total_stages)]

    def write_stages(self, data: core.Data):
        for stage in self.stages:
            stage.write(data)

    def serialize(self) -> dict[str, Any]:
        return {
            "current_stage": self.current_stage,
            "stages": [stage.serialize() for stage in self.stages],
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Chapter:
        chapter = Chapter(data.get("current_stage", 0))
        chapter.stages = [
            Stage.deserialize(stage) for stage in data.get("stages", [])
        ]
        return chapter

    def __repr__(self):
        return f"Chapter({self.current_stage}, {self.stages})"

    def __str__(self):
        return self.__repr__()


class ChaptersStars:
    def __init__(self, chapters: list[Chapter]):
        self.chapters = chapters

    @staticmethod
    def init(total_stages: int, total_stars: int) -> ChaptersStars:
        return ChaptersStars(
            [Chapter.init(total_stages) for _ in range(total_stars)]
        )

    @staticmethod
    def read_current_stage(data: core.Data, total_stars: int):
        chapters = [
            Chapter.read_current_stage(data) for _ in range(total_stars)
        ]
        return ChaptersStars(chapters)

    def write_current_stage(self, data: core.Data):
        for chapter in self.chapters:
            chapter.write_current_stage(data)

    def read_stages(self, data: core.Data, total_stages: int):
        for chapter in self.chapters:
            chapter.read_stages(data, total_stages)

    def write_stages(self, data: core.Data):
        for chapter in self.chapters:
            chapter.write_stages(data)

    def serialize(self) -> list[dict[str, Any]]:
        return [chapter.serialize() for chapter in self.chapters]

    @staticmethod
    def deserialize(data: list[dict[str, Any]]) -> ChaptersStars:
        chapters = [Chapter.deserialize(chapter) for chapter in data]
        return ChaptersStars(chapters)

    def __repr__(self):
        return f"ChaptersStars({self.chapters})"

    def __str__(self):
        return self.__repr__()


class AkuChapters:
    def __init__(self, chapters: list[ChaptersStars]):
        self.chapters = chapters

    @staticmethod
    def init() -> AkuChapters:
        return AkuChapters([])

    @staticmethod
    def read(data: core.Data) -> AkuChapters:
        total_chapters = data.read_short()
        total_stages = data.read_byte()
        total_stars = data.read_byte()

        chapters = [
            ChaptersStars.read_current_stage(data, total_stars)
            for _ in range(total_chapters)
        ]

        for chapter in chapters:
            chapter.read_stages(data, total_stages)

        return AkuChapters(chapters)

    def write(self, data: core.Data):
        data.write_short(len(self.chapters))
        try:
            data.write_byte(len(self.chapters[0].chapters[0].stages))
        except IndexError:
            data.write_byte(0)
        try:
            data.write_byte(len(self.chapters[0].chapters))
        except IndexError:
            data.write_byte(0)

        for chapter in self.chapters:
            chapter.write_current_stage(data)

        for chapter in self.chapters:
            chapter.write_stages(data)

    def serialize(self) -> list[list[dict[str, Any]]]:
        return [chapter.serialize() for chapter in self.chapters]

    @staticmethod
    def deserialize(data: list[list[dict[str, Any]]]) -> AkuChapters:
        chapters = [ChaptersStars.deserialize(chapter) for chapter in data]
        return AkuChapters(chapters)

    def __repr__(self):
        return f"Chapters({self.chapters})"

    def __str__(self):
        return self.__repr__()

    @staticmethod
    def edit_aku_chapters(save_file: core.SaveFile):
        aku = save_file.aku
        chapter = aku.chapters[0].chapters[0]

        clear_progress = core.StoryChapters.get_selected_chapter_progress(
            max_stages=len(chapter.stages)
        )
        if clear_progress is None:
            return

        if clear_progress > 1:
            individual_clear_count = (
                core.StoryChapters.ask_if_individual_clear_counts()
            )
            if individual_clear_count is None:
                return
        else:
            individual_clear_count = True

        if individual_clear_count:
            stage_names = core.StageNames(save_file, "DM", 49).stage_names
            if stage_names is None:
                return
            for i, stage in enumerate(chapter.stages[:clear_progress]):
                stage_name = stage_names[i]
                color.ColoredText.localize(
                    "aku_current_stage", name=stage_name, id=i
                )
                clear_count = core.StoryChapters.ask_clear_count()
                if clear_count is None:
                    return
                stage.clear_stage(clear_count)
        else:
            clear_count = core.StoryChapters.ask_clear_count()
            if clear_count is None:
                return
            for stage in chapter.stages[:clear_progress]:
                stage.clear_stage(clear_count)

        for i in range(clear_progress, len(chapter.stages)):
            chapter.stages[i].clear_stage(clear_count=0)

        color.ColoredText.localize("aku_clear_success")


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/gauntlets.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias
from cli_main import edits  # was: from bcsfe.cli


class Stage:
    def __init__(self, clear_times: int):
        self.clear_times = clear_times

    @staticmethod
    def init() -> Stage:
        return Stage(0)

    @staticmethod
    def read(data: core.Data) -> Stage:
        clear_times = data.read_short()
        return Stage(clear_times)

    def write(self, data: core.Data):
        data.write_short(self.clear_times)

    def serialize(self) -> int:
        return self.clear_times

    @staticmethod
    def deserialize(data: int) -> Stage:
        return Stage(
            data,
        )

    def __repr__(self):
        return f"Stage({self.clear_times})"

    def __str__(self):
        return self.__repr__()

    def clear_stage(self, clear_amount: int = 1, ensure_cleared_only: bool = False):
        if ensure_cleared_only:
            self.clear_times = self.clear_times or clear_amount
        else:
            self.clear_times = clear_amount

    def unclear_stage(self):
        self.clear_times = 0


class Chapter:
    def __init__(self, selected_stage: int, total_stages: int = 0):
        self.selected_stage = selected_stage
        self.clear_progress = 0
        self.stages: list[Stage] = [Stage.init() for _ in range(total_stages)]
        self.chapter_unlock_state = 0
        self.total_stages = 0

    def clear_stage(
        self,
        index: int,
        clear_amount: int = 1,
        overwrite_clear_progress: bool = False,
        ensure_cleared_only: bool = False,
    ) -> bool:
        if overwrite_clear_progress:
            self.clear_progress = index + 1
        else:
            self.clear_progress = max(self.clear_progress, index + 1)
        self.stages[index].clear_stage(clear_amount, ensure_cleared_only)
        self.chapter_unlock_state = 3
        if index == self.total_stages - 1:
            return True
        return False

    def unclear_stage(self, index: int):
        self.clear_progress = min(self.clear_progress, index)
        self.stages[index].unclear_stage()
        return True

    @staticmethod
    def init(total_stages: int) -> Chapter:
        return Chapter(0, total_stages)

    @staticmethod
    def read_selected_stage(data: core.Data) -> Chapter:
        selected_stage = data.read_byte()
        return Chapter(selected_stage)

    def write_selected_stage(self, data: core.Data):
        data.write_byte(self.selected_stage)

    def read_clear_progress(self, data: core.Data):
        self.clear_progress = data.read_byte()

    def write_clear_progress(self, data: core.Data):
        data.write_byte(self.clear_progress)

    def read_stages(self, data: core.Data, total_stages: int):
        self.stages = [Stage.read(data) for _ in range(total_stages)]

    def write_stages(self, data: core.Data):
        for stage in self.stages:
            stage.write(data)

    def read_chapter_unlock_state(self, data: core.Data):
        self.chapter_unlock_state = data.read_byte()

    def write_chapter_unlock_state(self, data: core.Data):
        data.write_byte(self.chapter_unlock_state)

    def serialize(self) -> dict[str, Any]:
        return {
            "selected_stage": self.selected_stage,
            "clear_progress": self.clear_progress,
            "stages": [stage.serialize() for stage in self.stages],
            "chapter_unlock_state": self.chapter_unlock_state,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Chapter:
        chapter = Chapter(data.get("selected_stage", 0))
        chapter.clear_progress = data.get("clear_progress", 0)
        chapter.stages = [Stage.deserialize(stage) for stage in data.get("stages", [])]
        chapter.chapter_unlock_state = data.get("chapter_unlock_state", 0)
        return chapter

    def __repr__(self):
        return f"Chapter({self.selected_stage}, {self.clear_progress}, {self.stages}, {self.chapter_unlock_state})"

    def __str__(self):
        return self.__repr__()


class ChaptersStars:
    def __init__(self, chapters: list[Chapter]):
        self.chapters = chapters

    def clear_stage(
        self,
        star: int,
        stage: int,
        clear_amount: int = 1,
        overwrite_clear_progress: bool = False,
        ensure_cleared_only: bool = False,
    ) -> bool:
        finished = self.chapters[star].clear_stage(
            stage, clear_amount, overwrite_clear_progress, ensure_cleared_only
        )
        if finished:
            if star + 1 < len(self.chapters):
                self.chapters[star + 1].chapter_unlock_state = 1
        return finished

    def unclear_stage(self, star: int, stage: int):
        finished = self.chapters[star].unclear_stage(stage)
        if finished and star + 1 < len(self.chapters):
            for chapter in self.chapters[star + 1 :]:
                chapter.chapter_unlock_state = 0
        return finished

    @staticmethod
    def init(total_stages: int, total_stars: int) -> ChaptersStars:
        chapters = [Chapter.init(total_stages) for _ in range(total_stars)]
        return ChaptersStars(chapters)

    @staticmethod
    def read_selected_stage(data: core.Data, total_stars: int) -> ChaptersStars:
        chapters = [Chapter.read_selected_stage(data) for _ in range(total_stars)]
        return ChaptersStars(chapters)

    def write_selected_stage(self, data: core.Data):
        for chapter in self.chapters:
            chapter.write_selected_stage(data)

    def read_clear_progress(self, data: core.Data):
        for chapter in self.chapters:
            chapter.read_clear_progress(data)

    def write_clear_progress(self, data: core.Data):
        for chapter in self.chapters:
            chapter.write_clear_progress(data)

    def read_stages(self, data: core.Data, total_stages: int):
        for _ in range(total_stages):
            for chapter in self.chapters:
                chapter.stages.append(Stage.read(data))

    def write_stages(self, data: core.Data):
        for i in range(len(self.chapters[0].stages)):
            for chapter in self.chapters:
                chapter.stages[i].write(data)

    def read_chapter_unlock_state(self, data: core.Data):
        for chapter in self.chapters:
            chapter.read_chapter_unlock_state(data)

    def write_chapter_unlock_state(self, data: core.Data):
        for chapter in self.chapters:
            chapter.write_chapter_unlock_state(data)

    def serialize(self) -> list[dict[str, Any]]:
        return [chapter.serialize() for chapter in self.chapters]

    @staticmethod
    def deserialize(data: list[dict[str, Any]]) -> ChaptersStars:
        chapters = [Chapter.deserialize(chapter) for chapter in data]
        return ChaptersStars(chapters)

    def __repr__(self):
        return f"ChaptersStars({self.chapters})"

    def __str__(self):
        return self.__repr__()


class GauntletChapters:
    def __init__(self, chapters: list[ChaptersStars], unknown: list[int]):
        self.chapters = chapters
        self.unknown = unknown

    def clear_stage(
        self,
        map: int,
        star: int,
        stage: int,
        clear_amount: int = 1,
        overwrite_clear_progress: bool = False,
        ensure_cleared_only: bool = False,
    ) -> bool:
        finished = self.chapters[map].clear_stage(
            star, stage, clear_amount, overwrite_clear_progress, ensure_cleared_only
        )
        if finished and map + 1 < len(self.chapters):
            self.chapters[map + 1].chapters[0].chapter_unlock_state = 1

        return finished

    def unclear_stage(self, map: int, star: int, stage: int) -> bool:
        finished = self.chapters[map].unclear_stage(star, stage)
        if finished and map + 1 < len(self.chapters) and star == 0:
            for chapter in self.chapters[map + 1].chapters:
                chapter.chapter_unlock_state = 0

        return finished

    @staticmethod
    def init() -> GauntletChapters:
        return GauntletChapters([], [])

    @staticmethod
    def read(data: core.Data) -> GauntletChapters:
        total_chapters = data.read_short()
        total_stages = data.read_byte()
        total_stars = data.read_byte()

        chapters = [
            ChaptersStars.read_selected_stage(data, total_stars)
            for _ in range(total_chapters)
        ]

        for chapter in chapters:
            chapter.read_clear_progress(data)

        for chapter in chapters:
            chapter.read_stages(data, total_stages)

        for chapter in chapters:
            chapter.read_chapter_unlock_state(data)

        unknown = [data.read_byte() for _ in range(total_chapters)]

        return GauntletChapters(chapters, unknown)

    def write(self, data: core.Data):
        data.write_short(len(self.chapters))
        try:
            data.write_byte(len(self.chapters[0].chapters[0].stages))
        except IndexError:
            data.write_byte(0)
        try:
            data.write_byte(len(self.chapters[0].chapters))
        except IndexError:
            data.write_byte(0)
        for chapter in self.chapters:
            chapter.write_selected_stage(data)

        for chapter in self.chapters:
            chapter.write_clear_progress(data)

        for chapter in self.chapters:
            chapter.write_stages(data)

        for chapter in self.chapters:
            chapter.write_chapter_unlock_state(data)

        for unknown in self.unknown:
            data.write_byte(unknown)

    def serialize(self) -> dict[str, Any]:
        return {
            "chapters": [chapter.serialize() for chapter in self.chapters],
            "unknown": self.unknown,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> GauntletChapters:
        chapters = [
            ChaptersStars.deserialize(chapter) for chapter in data.get("chapters", [])
        ]
        return GauntletChapters(chapters, data.get("unknown", []))

    def __repr__(self):
        return f"Chapters({self.chapters}, {self.unknown})"

    def __str__(self):
        return self.__repr__()

    def get_total_stars(self, map: int) -> int:
        try:
            return len(self.chapters[map].chapters)
        except IndexError:
            return 0

    def get_total_stages(self, map: int, star: int) -> int:
        try:
            return len(self.chapters[map].chapters[star].stages)
        except IndexError:
            return 0

    @staticmethod
    def edit_gauntlets(save_file: core.SaveFile):
        gauntlets = save_file.gauntlets
        gauntlets.edit_chapters(save_file, "A", 24000)

    @staticmethod
    def edit_collab_gauntlets(save_file: core.SaveFile):
        gauntlets = save_file.collab_gauntlets
        gauntlets.edit_chapters(save_file, "CA", 27000)

    @staticmethod
    def edit_behemoth_culling(save_file: core.SaveFile):
        gauntlets = save_file.behemoth_culling
        gauntlets.edit_chapters(save_file, "Q", 31000)

    @staticmethod
    def edit_enigma_stages(save_file: core.SaveFile):
        save_file.enigma_clears.edit_chapters(save_file, "H", 25000)

    def edit_chapters(
        self, save_file: core.SaveFile, letter_code: str, base_index: int
    ):
        edits.map.edit_chapters(save_file, self, letter_code, base_index=base_index)

    def unclear_rest(self, stages: list[int], stars: int, id: int):
        if not stages:
            return
        for star in range(stars, self.get_total_stars(id)):
            for stage in range(max(stages), self.get_total_stages(id, star)):
                self.chapters[id].chapters[star].stages[stage].clear_times = 0
                self.chapters[id].chapters[star].clear_progress = 0

    def set_total_stages(self, map: int, total_stages: int):
        for chapter in self.chapters[map].chapters:
            chapter.total_stages = total_stages


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/enigma.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import time
from typing import Any
import core_init as core  # core alias
from cli_main import dialog_creator, color  # was: from bcsfe.cli


class Stage:
    def __init__(
        self,
        level: int,
        stage_id: int,
        decoding_satus: int,
        start_time: float,
    ):
        self.level = level
        self.stage_id = stage_id
        self.decoding_satus = decoding_satus
        self.start_time = start_time

    @staticmethod
    def init() -> Stage:
        return Stage(0, 0, 0, 0.0)

    @staticmethod
    def read(data: core.Data) -> Stage:
        level = data.read_int()
        stage_id = data.read_int()
        decoding_satus = data.read_byte()
        start_time = data.read_double()

        return Stage(level, stage_id, decoding_satus, start_time)

    def write(self, data: core.Data):
        data.write_int(self.level)
        data.write_int(self.stage_id)
        data.write_byte(self.decoding_satus)
        data.write_double(self.start_time)

    def serialize(self) -> dict[str, Any]:
        return {
            "level": self.level,
            "stage_id": self.stage_id,
            "decoding_satus": self.decoding_satus,
            "start_time": self.start_time,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Stage:
        return Stage(
            data.get("level", 0),
            data.get("stage_id", 0),
            data.get("decoding_satus", 0),
            data.get("start_time", 0.0),
        )

    def __repr__(self):
        return f"Stage({self.level}, {self.stage_id}, {self.decoding_satus}, {self.start_time})"

    def __str__(self):
        return self.__repr__()


class Enigma:
    def __init__(
        self,
        energy_since_1: int,
        energy_since_2: int,
        enigma_level: int,
        unknown_1: int,
        unknown_2: bool,
        stages: list[Stage],
        extra: tuple[int, int, int, float] | None,
    ):
        self.energy_since_1 = energy_since_1
        self.energy_since_2 = energy_since_2
        self.enigma_level = enigma_level
        self.unknown_1 = unknown_1
        self.unknown_2 = unknown_2
        self.stages = stages
        self.extra = extra

    @staticmethod
    def init() -> Enigma:
        return Enigma(0, 0, 0, 0, False, [], None)

    @staticmethod
    def read(data: core.Data, game_version: core.GameVersion) -> Enigma:
        energy_since_1 = data.read_int()
        energy_since_2 = data.read_int()
        enigma_level = data.read_byte()
        unknown_1 = data.read_byte()
        unknown_2 = data.read_bool()

        total_stages = data.read_byte()

        stages = [Stage.read(data) for _ in range(total_stages)]

        extra_data = None

        if game_version >= 140500:
            has_extra = data.read_bool()
            if has_extra:
                extra_data = (
                    data.read_int(),
                    data.read_int(),
                    data.read_byte(),
                    data.read_double(),
                )
        return Enigma(
            energy_since_1,
            energy_since_2,
            enigma_level,
            unknown_1,
            unknown_2,
            stages,
            extra_data,
        )

    def write(self, data: core.Data, game_version: core.GameVersion):
        data.write_int(self.energy_since_1)
        data.write_int(self.energy_since_2)
        data.write_byte(self.enigma_level)
        data.write_byte(self.unknown_1)
        data.write_bool(self.unknown_2)
        data.write_byte(len(self.stages))
        for stage in self.stages:
            stage.write(data)

        if game_version >= 140500:
            data.write_bool(self.extra is not None)
            if self.extra is not None:
                data.write_int(self.extra[0])
                data.write_int(self.extra[1])
                data.write_byte(self.extra[2])
                data.write_double(self.extra[3])

    def serialize(self) -> dict[str, Any]:
        return {
            "energy_since_1": self.energy_since_1,
            "energy_since_2": self.energy_since_2,
            "enigma_level": self.enigma_level,
            "unknown_1": self.unknown_1,
            "unknown_2": self.unknown_2,
            "stages": [stage.serialize() for stage in self.stages],
            "extra": self.extra,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Enigma:
        return Enigma(
            data.get("energy_since_1", 0),
            data.get("energy_since_2", 0),
            data.get("enigma_level", 0),
            data.get("unknown_1", 0),
            data.get("unknown_2", False),
            [Stage.deserialize(stage) for stage in data.get("stages", [])],
            data.get("extra", None),
        )

    def __repr__(self):
        return f"Enigma({self.energy_since_1}, {self.energy_since_2}, {self.enigma_level}, {self.unknown_1}, {self.unknown_2}, {self.stages}, {self.extra})"

    def __str__(self):
        return self.__repr__()

    def edit_enigma(self, save_file: core.SaveFile):
        names = core.MapNames(save_file, "H", base_index=25000).map_names
        names_list: list[str] = []
        keys = list(names.keys())
        keys.sort()
        for id in keys:
            name = names[id]
            if name is None:
                name = core.core_data.local_manager.get_key(
                    "unknown_enigma_name", id=id
                )
            names_list.append(name)

        base_level = 25000

        color.ColoredText.localize("current_enigma_stages")
        for stage in self.stages:
            name = names[stage.stage_id - base_level]
            if name is None:
                name = core.core_data.local_manager.get_key(
                    "unknown_enigma_name", id=stage.stage_id
                )
            color.ColoredText.localize(
                "enigma_stage", name=name, id=stage.stage_id - base_level
            )

        if self.stages:
            wipe = dialog_creator.YesNoInput().get_input_once("wipe_enigma")
            if wipe is None:
                return
            if wipe:
                for stage in self.stages:
                    id = stage.stage_id
                    save_file.event_stages.chapter_completion_count[id] = 0
                self.stages = []

        ids, _ = dialog_creator.ChoiceInput(
            names_list,
            names_list,
            [],
            {},
            "enigma_select",
        ).multiple_choice()
        if ids is None:
            return

        for enigma_id in ids:
            abs_id = enigma_id + base_level
            save_file.event_stages.chapter_completion_count[abs_id] = 0
            # TODO: level? they can go much higher than 3... not sure it really matters though
            stage = Stage(3, abs_id, 2, int(time.time()))
            self.stages.append(stage)

        color.ColoredText.localize("enigma_success")


def edit_enigma(save_file: core.SaveFile):
    save_file.enigma.edit_enigma(save_file)


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/dojo.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias
from cli_main import dialog_creator  # was: from bcsfe.cli


class Stage:
    def __init__(self, score: int):
        self.score = score

    @staticmethod
    def init() -> Stage:
        return Stage(0)

    @staticmethod
    def read(stream: core.Data) -> Stage:
        score = stream.read_int()
        return Stage(score)

    def write(self, stream: core.Data):
        stream.write_int(self.score)

    def serialize(self) -> int:
        return self.score

    @staticmethod
    def deserialize(data: int) -> Stage:
        return Stage(data)

    def __repr__(self) -> str:
        return f"Stage(score={self.score!r})"

    def __str__(self) -> str:
        return f"Stage(score={self.score!r})"


class Chapter:
    def __init__(self, stages: dict[int, Stage]):
        self.stages = stages

    def get_stage(self, stage_id: int) -> Stage:
        if stage_id not in self.stages:
            self.stages[stage_id] = Stage.init()
        return self.stages[stage_id]

    @staticmethod
    def init() -> Chapter:
        return Chapter({})

    @staticmethod
    def read(stream: core.Data) -> Chapter:
        total = stream.read_int()
        stages: dict[int, Stage] = {}
        for _ in range(total):
            stage_id = stream.read_int()
            stage = Stage.read(stream)
            stages[stage_id] = stage

        return Chapter(stages)

    def write(self, stream: core.Data):
        stream.write_int(len(self.stages))
        for stage_id, stage in self.stages.items():
            stream.write_int(stage_id)
            stage.write(stream)

    def serialize(self) -> dict[int, Any]:
        return {stage_id: stage.serialize() for stage_id, stage in self.stages.items()}

    @staticmethod
    def deserialize(data: dict[int, Any]) -> Chapter:
        return Chapter(
            {stage_id: Stage.deserialize(stage) for stage_id, stage in data.items()}
        )

    def __repr__(self) -> str:
        return f"Chapter(stages={self.stages!r})"

    def __str__(self) -> str:
        return f"Chapter(stages={self.stages!r})"


class Chapters:
    def __init__(self, chapters: dict[int, Chapter]):
        self.chapters = chapters

    def get_stage(self, chapter_id: int, stage_id: int) -> Stage:
        if chapter_id not in self.chapters:
            self.chapters[chapter_id] = Chapter.init()
        return self.chapters[chapter_id].get_stage(stage_id)

    @staticmethod
    def init() -> Chapters:
        return Chapters({})

    @staticmethod
    def read(stream: core.Data) -> Chapters:
        total = stream.read_int()
        chapters: dict[int, Chapter] = {}
        for _ in range(total):
            chapter_id = stream.read_int()
            chapter = Chapter.read(stream)
            chapters[chapter_id] = chapter

        return Chapters(chapters)

    def write(self, stream: core.Data):
        stream.write_int(len(self.chapters))
        for chapter_id, chapter in self.chapters.items():
            stream.write_int(chapter_id)
            chapter.write(stream)

    def serialize(self) -> dict[int, Any]:
        return {
            chapter_id: chapter.serialize()
            for chapter_id, chapter in self.chapters.items()
        }

    @staticmethod
    def deserialize(data: dict[int, Any]) -> Chapters:
        return Chapters(
            {
                chapter_id: Chapter.deserialize(chapter)
                for chapter_id, chapter in data.items()
            }
        )

    def __repr__(self) -> str:
        return f"Chapters(chapters={self.chapters!r})"

    def __str__(self) -> str:
        return f"Chapters(chapters={self.chapters!r})"


class Ranking:
    def __init__(
        self,
        score: int,
        ranking: int,
        has_submitted: bool,
        has_completed: bool,
        has_seen_results: bool,
        start_date: int,
        end_date: int,
        event_number: int,
        should_show_rank_description: bool,
        should_show_start_message: bool,
        submit_error_flag: bool,
        other: str | None,
    ):
        self.score = score
        self.ranking = ranking
        self.has_submitted = has_submitted
        self.has_completed = has_completed
        self.has_seen_results = has_seen_results
        self.start_date = start_date
        self.end_date = end_date
        self.event_number = event_number
        self.should_show_rank_description = should_show_rank_description
        self.should_show_start_message = should_show_start_message
        self.submit_error_flag = submit_error_flag
        self.did_win_rewards = False
        self.other = other

    @staticmethod
    def init() -> Ranking:
        return Ranking(
            0,
            0,
            False,
            False,
            False,
            0,
            0,
            0,
            False,
            False,
            False,
            None,
        )

    @staticmethod
    def read(stream: core.Data, game_version: core.GameVersion) -> Ranking:
        score = stream.read_int()
        ranking = stream.read_int()
        has_submitted = stream.read_bool()
        has_completed = stream.read_bool()
        has_seen_results = stream.read_bool()
        start_date = stream.read_int()
        end_date = stream.read_int()
        event_number = stream.read_int()
        should_show_rank_description = stream.read_bool()
        should_show_start_message = stream.read_bool()
        submit_error_flag = stream.read_bool()

        if game_version >= 140500:
            # game seems to do more that just this, may break in the future
            other = stream.read_string()
        else:
            other = None
        return Ranking(
            score,
            ranking,
            has_submitted,
            has_completed,
            has_seen_results,
            start_date,
            end_date,
            event_number,
            should_show_rank_description,
            should_show_start_message,
            submit_error_flag,
            other,
        )

    def write(self, stream: core.Data, game_version: core.GameVersion):
        stream.write_int(self.score)
        stream.write_int(self.ranking)
        stream.write_bool(self.has_submitted)
        stream.write_bool(self.has_completed)
        stream.write_bool(self.has_seen_results)
        stream.write_int(self.start_date)
        stream.write_int(self.end_date)
        stream.write_int(self.event_number)
        stream.write_bool(self.should_show_rank_description)
        stream.write_bool(self.should_show_start_message)
        stream.write_bool(self.submit_error_flag)
        if game_version >= 140500:
            # game seems to do more that just this, may break in the future
            stream.write_string(self.other or "")

    def read_did_win_rewards(self, stream: core.Data):
        self.did_win_rewards = stream.read_bool()

    def write_did_win_rewards(self, stream: core.Data):
        stream.write_bool(self.did_win_rewards)

    def serialize(self) -> dict[str, Any]:
        return {
            "score": self.score,
            "ranking": self.ranking,
            "has_submitted": self.has_submitted,
            "has_completed": self.has_completed,
            "has_seen_results": self.has_seen_results,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "event_number": self.event_number,
            "should_show_rank_description": self.should_show_rank_description,
            "should_show_start_message": self.should_show_start_message,
            "submit_error_flag": self.submit_error_flag,
            "did_win_rewards": self.did_win_rewards,
            "other": self.other,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Ranking:
        ranking = Ranking(
            data.get("score", 0),
            data.get("ranking", 0),
            data.get("has_submitted", False),
            data.get("has_completed", False),
            data.get("has_seen_results", False),
            data.get("start_date", 0),
            data.get("end_date", 0),
            data.get("event_number", 0),
            data.get("should_show_rank_description", False),
            data.get("should_show_start_message", False),
            data.get("submit_error_flag", False),
            data.get("other", None),
        )
        ranking.did_win_rewards = data.get("did_win_rewards", False)
        return ranking

    def __repr__(self) -> str:
        return (
            f"Ranking(score={self.score!r}, ranking={self.ranking!r}, "
            f"has_submitted={self.has_submitted!r}, has_completed={self.has_completed!r}, "
            f"has_seen_results={self.has_seen_results!r}, start_date={self.start_date!r}, "
            f"end_date={self.end_date!r}, event_number={self.event_number!r}, "
            f"should_show_rank_description={self.should_show_rank_description!r}, "
            f"should_show_start_message={self.should_show_start_message!r}, "
            f"submit_error_flag={self.submit_error_flag!r},"
            f"did_win_rewards={self.did_win_rewards!r}),"
            f"other={self.other!r})"
        )

    def __str__(self) -> str:
        return self.__repr__()


class Dojo:
    def __init__(self, chapters: Chapters):
        self.chapters = chapters
        self.item_lock_flags = False
        self.item_locks = [False] * 6
        self.ranking = Ranking.init()

    @staticmethod
    def init() -> Dojo:
        return Dojo(Chapters.init())

    @staticmethod
    def read_chapters(stream: core.Data) -> Dojo:
        chapters = Chapters.read(stream)
        return Dojo(chapters)

    def write_chapters(self, stream: core.Data):
        self.chapters.write(stream)

    def read_item_locks(self, stream: core.Data):
        self.item_lock_flags = stream.read_bool()
        self.item_locks = stream.read_bool_list(6)

    def write_item_locks(self, stream: core.Data):
        stream.write_bool(self.item_lock_flags)
        stream.write_bool_list(self.item_locks, write_length=False, length=6)

    def read_ranking(self, stream: core.Data, game_version: core.GameVersion):
        self.ranking = Ranking.read(stream, game_version)

    def write_ranking(self, stream: core.Data, game_version: core.GameVersion):
        self.ranking.write(stream, game_version)

    def serialize(self) -> dict[str, Any]:
        return {
            "chapters": self.chapters.serialize(),
            "item_locks": self.item_locks,
            "item_lock_flags": self.item_lock_flags,
            "ranking": self.ranking.serialize(),
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Dojo:
        chapters = Chapters.deserialize(data.get("chapters", {}))
        item_locks = data.get("item_locks", [])
        item_lock_flags = data.get("item_lock_flags", False)
        dojo = Dojo(chapters)
        dojo.item_locks = item_locks
        dojo.item_lock_flags = item_lock_flags
        dojo.ranking = Ranking.deserialize(data.get("ranking", {}))
        return dojo

    def __repr__(self) -> str:
        return f"Dojo(chapters={self.chapters!r}, item_locks={self.item_locks!r}, item_lock_flags={self.item_lock_flags!r}, ranking={self.ranking!r})"

    def __str__(self) -> str:
        return self.__repr__()

    def edit_score(self):
        stage = self.chapters.get_stage(0, 0)
        stage.score = dialog_creator.SingleEditor(
            "dojo_score",
            stage.score,
            None,
            localized_item=True,
        ).edit()


def edit_dojo_score(save_file: core.SaveFile):
    save_file.dojo.edit_score()


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/outbreaks.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias
from cli_main import dialog_creator, color  # was: from bcsfe.cli


class Outbreak:
    def __init__(self, cleared: bool):
        self.cleared = cleared

    @staticmethod
    def init() -> Outbreak:
        return Outbreak(False)

    @staticmethod
    def read(stream: core.Data) -> Outbreak:
        cleared = stream.read_bool()
        return Outbreak(cleared)

    def write(self, stream: core.Data):
        stream.write_bool(self.cleared)

    def serialize(self) -> bool:
        return self.cleared

    @staticmethod
    def deserialize(data: bool) -> Outbreak:
        return Outbreak(data)

    def __repr__(self) -> str:
        return f"Outbreak(cleared={self.cleared!r})"

    def __str__(self) -> str:
        return f"Outbreak(cleared={self.cleared!r})"


class Chapter:
    def __init__(self, id: int, outbreaks: dict[int, Outbreak]):
        self.id = id
        self.outbreaks = outbreaks

    def get_true_id(self) -> int:
        if self.id < 3:
            return self.id
        return self.id - 1

    @staticmethod
    def init(id: int) -> Chapter:
        return Chapter(id, {})

    @staticmethod
    def read(stream: core.Data, id: int) -> Chapter:
        total = stream.read_int()
        outbreaks: dict[int, Outbreak] = {}
        for _ in range(total):
            outbreak_id = stream.read_int()
            outbreak = Outbreak.read(stream)
            outbreaks[outbreak_id] = outbreak

        return Chapter(id, outbreaks)

    def write(self, stream: core.Data):
        stream.write_int(len(self.outbreaks))
        for outbreak_id, outbreak in self.outbreaks.items():
            stream.write_int(outbreak_id)
            outbreak.write(stream)

    def serialize(self) -> dict[int, Any]:
        return {
            outbreak_id: outbreak.serialize()
            for outbreak_id, outbreak in self.outbreaks.items()
        }

    @staticmethod
    def deserialize(data: dict[int, Any], id: int) -> Chapter:
        return Chapter(
            id,
            {
                outbreak_id: Outbreak.deserialize(outbreak_data)
                for outbreak_id, outbreak_data in data.items()
            },
        )

    def __repr__(self) -> str:
        return f"Chapter(id={self.id!r}, outbreaks={self.outbreaks!r})"

    def __str__(self) -> str:
        return self.__repr__()


class Outbreaks:
    def __init__(self, chapters: dict[int, Chapter]):
        self.chapters = chapters
        self.zombie_event_remaining_time = 0.0
        self.current_outbreaks: dict[int, Chapter] = {}

    @staticmethod
    def init() -> Outbreaks:
        return Outbreaks({})

    @staticmethod
    def read_chapters(stream: core.Data) -> Outbreaks:
        total = stream.read_int()
        chapters: dict[int, Chapter] = {}
        for _ in range(total):
            chapter_id = stream.read_int()
            chapter = Chapter.read(stream, chapter_id)
            chapters[chapter_id] = chapter

        return Outbreaks(chapters)

    def write_chapters(self, stream: core.Data):
        stream.write_int(len(self.chapters))
        for chapter_id, chapter in self.chapters.items():
            stream.write_int(chapter_id)
            chapter.write(stream)

    def read_2(self, stream: core.Data):
        self.zombie_event_remaining_time = stream.read_double()

    def write_2(self, stream: core.Data):
        stream.write_double(self.zombie_event_remaining_time)

    def read_current_outbreaks(self, stream: core.Data, gv: core.GameVersion):
        if gv <= 43:
            total_chapters = stream.read_int()
            for _ in range(total_chapters):
                stream.read_int()
                total_stage = stream.read_int()
                for _ in range(total_stage):
                    stream.read_int()
                    stream.read_bool()

        total = stream.read_int()
        current_outbreaks: dict[int, Chapter] = {}
        for _ in range(total):
            chapter_id = stream.read_int()
            chapter = Chapter.read(stream, chapter_id)
            current_outbreaks[chapter_id] = chapter

        self.current_outbreaks = current_outbreaks

    def write_current_outbreaks(self, stream: core.Data, gv: core.GameVersion):
        if gv <= 43:
            stream.write_int(0)
        stream.write_int(len(self.current_outbreaks))
        for chapter_id, chapter in self.current_outbreaks.items():
            stream.write_int(chapter_id)
            chapter.write(stream)

    def serialize(self) -> dict[str, Any]:
        return {
            "chapters": {
                chapter_id: chapter.serialize()
                for chapter_id, chapter in self.chapters.items()
            },
            "zombie_event_remaining_time": self.zombie_event_remaining_time,
            "current_outbreaks": {
                chapter_id: chapter.serialize()
                for chapter_id, chapter in self.current_outbreaks.items()
            },
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> Outbreaks:
        outbreaks = Outbreaks(
            {
                chapter_id: Chapter.deserialize(chapter_data, chapter_id)
                for chapter_id, chapter_data in data.get("chapters", {}).items()
            }
        )
        outbreaks.zombie_event_remaining_time = data.get(
            "zombie_event_remaining_time", 0.0
        )
        outbreaks.current_outbreaks = {
            chapter_id: Chapter.deserialize(chapter_data, chapter_id)
            for chapter_id, chapter_data in data.get("current_outbreaks", {}).items()
        }

        return outbreaks

    def __repr__(self) -> str:
        return f"Outbreaks(chapters={self.chapters!r}, zombie_event_remaining_time={self.zombie_event_remaining_time!r}, current_outbreaks={self.current_outbreaks!r})"

    def __str__(self) -> str:
        return self.__repr__()

    def get_chapter_from_true_id(self, true_id: int) -> Chapter | None:
        if true_id < 3:
            return self.chapters.get(true_id)
        return self.chapters.get(true_id + 1)

    def get_current_chapter_from_true_id(self, true_id: int) -> Chapter | None:
        if true_id < 3:
            return self.current_outbreaks.get(true_id)
        return self.current_outbreaks.get(true_id + 1)

    def clear_outbreak(self, chapter_id: int, stage_id: int, clear: bool):
        chapter = self.get_chapter_from_true_id(chapter_id)
        if chapter is not None:
            stage = chapter.outbreaks.get(stage_id)
            if stage is not None:
                stage.cleared = clear
        if clear:
            chapter = self.get_current_chapter_from_true_id(chapter_id)
            if chapter is not None:
                stage = chapter.outbreaks.get(stage_id)
                if stage is not None:
                    stage.cleared = False

    @staticmethod
    def edit_outbreaks(save_file: core.SaveFile):
        outbreaks = save_file.outbreaks
        chapters = outbreaks.chapters
        if not chapters:
            color.ColoredText.localize("no_valid_outbreaks")
            return

        options = ["clear", "unclear"]
        choice = dialog_creator.ChoiceInput.from_reduced(
            options, dialog="clear_unclear_outbreaks", single_choice=True
        ).single_choice()
        if choice is None:
            return
        choice -= 1

        clear = choice == 0

        selected_ids = core.StoryChapters.select_story_chapters(
            save_file, [chapter.get_true_id() for chapter in chapters.values()]
        )
        if not selected_ids:
            return

        choice = core.StoryChapters.get_per_chapter(selected_ids)
        if choice is None:
            return
        if choice == 0:
            for chapter_id in selected_ids:
                stages = core.StoryChapters.select_stages(save_file, chapter_id)
                if not stages:
                    continue
                for stage in stages:
                    outbreaks.clear_outbreak(chapter_id, stage, clear)
        else:
            stages = core.StoryChapters.select_stages(save_file, 0)
            if not stages:
                return
            for stage in stages:
                for chapter_id in selected_ids:
                    outbreaks.clear_outbreak(chapter_id, stage, clear)

        if clear:
            color.ColoredText.localize("clear_outbreaks_success")
        else:
            color.ColoredText.localize("unclear_outbreaks_success")


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/timed_score.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias


class Stage:
    def __init__(self, score: int):
        self.score = score

    @staticmethod
    def init() -> Stage:
        return Stage(0)

    @staticmethod
    def read(stream: core.Data) -> Stage:
        return Stage(stream.read_int())

    def write(self, stream: core.Data):
        stream.write_int(self.score)

    def serialize(self) -> int:
        return self.score

    @staticmethod
    def deserialize(data: int) -> Stage:
        return Stage(data)

    def __repr__(self) -> str:
        return f"Stage(score={self.score})"

    def __str__(self) -> str:
        return self.__repr__()


class SubChapter:
    def __init__(self, stages: list[Stage]):
        self.stages = stages

    @staticmethod
    def init(total_stages: int) -> SubChapter:
        return SubChapter([Stage.init() for _ in range(total_stages)])

    @staticmethod
    def read(stream: core.Data, total_stages: int) -> SubChapter:
        stages: list[Stage] = []
        for _ in range(total_stages):
            stages.append(Stage.read(stream))
        return SubChapter(stages)

    def write(self, stream: core.Data):
        for stage in self.stages:
            stage.write(stream)

    def serialize(self) -> list[int]:
        return [stage.serialize() for stage in self.stages]

    @staticmethod
    def deserialize(data: list[int]) -> SubChapter:
        return SubChapter([Stage.deserialize(stage) for stage in data])

    def __repr__(self) -> str:
        return f"SubChapter(stages={self.stages})"

    def __str__(self) -> str:
        return self.__repr__()


class SubChapterStars:
    def __init__(self, sub_chapters: list[SubChapter]):
        self.sub_chapters = sub_chapters

    @staticmethod
    def init(total_stages: int, total_stars: int) -> SubChapterStars:
        return SubChapterStars(
            [SubChapter.init(total_stages) for _ in range(total_stars)]
        )

    @staticmethod
    def read(
        stream: core.Data,
        total_stages: int,
        total_stars: int,
    ) -> SubChapterStars:
        sub_chapters: list[SubChapter] = []
        for _ in range(total_stars):
            sub_chapters.append(SubChapter.read(stream, total_stages))
        return SubChapterStars(sub_chapters)

    def write(self, stream: core.Data):
        for sub_chapter in self.sub_chapters:
            sub_chapter.write(stream)

    def serialize(self) -> list[list[int]]:
        return [sub_chapter.serialize() for sub_chapter in self.sub_chapters]

    @staticmethod
    def deserialize(data: list[list[int]]) -> SubChapterStars:
        return SubChapterStars(
            [SubChapter.deserialize(sub_chapter) for sub_chapter in data]
        )

    def __repr__(self) -> str:
        return f"SubChapterStars(sub_chapters={self.sub_chapters})"

    def __str__(self) -> str:
        return self.__repr__()


class TimedScoreChapters:
    def __init__(self, sub_chapters: list[SubChapterStars]):
        self.sub_chapters = sub_chapters

    @staticmethod
    def init(gv: core.GameVersion) -> TimedScoreChapters:
        if gv < 20:
            return TimedScoreChapters([])
        if gv <= 33:
            total_subchapters = 50
            total_stages = 12
            total_stars = 3
        elif gv <= 34:
            total_subchapters = 0
            total_stages = 12
            total_stars = 3
        else:
            total_subchapters = 0
            total_stages = 0
            total_stars = 0
        return TimedScoreChapters(
            [
                SubChapterStars.init(total_stages, total_stars)
                for _ in range(total_subchapters)
            ]
        )

    @staticmethod
    def read(stream: core.Data, gv: core.GameVersion) -> TimedScoreChapters:
        if gv < 20:
            return TimedScoreChapters([])
        if gv <= 33:
            total_subchapters = 50
            total_stages = 12
            total_stars = 3
        elif gv <= 34:
            total_subchapters = stream.read_int()
            total_stages = 12
            total_stars = 3
        else:
            total_subchapters = stream.read_int()
            total_stages = stream.read_int()
            total_stars = stream.read_int()
        sub_chapters: list[SubChapterStars] = []
        for _ in range(total_subchapters):
            sub_chapters.append(
                SubChapterStars.read(stream, total_stages, total_stars)
            )
        return TimedScoreChapters(sub_chapters)

    def write(self, stream: core.Data, gv: core.GameVersion):
        if gv < 20:
            return
        if gv <= 33:
            pass
        elif gv <= 34:
            stream.write_int(len(self.sub_chapters))
        else:
            stream.write_int(len(self.sub_chapters))
            try:
                stream.write_int(
                    len(self.sub_chapters[0].sub_chapters[0].stages)
                )
            except IndexError:
                stream.write_int(0)
            try:
                stream.write_int(len(self.sub_chapters[0].sub_chapters))
            except IndexError:
                stream.write_int(0)
        for sub_chapter in self.sub_chapters:
            sub_chapter.write(stream)

    def serialize(self) -> list[list[list[int]]]:
        return [sub_chapter.serialize() for sub_chapter in self.sub_chapters]

    @staticmethod
    def deserialize(data: list[list[list[int]]]) -> TimedScoreChapters:
        return TimedScoreChapters(
            [SubChapterStars.deserialize(sub_chapter) for sub_chapter in data]
        )

    def __repr__(self) -> str:
        return f"Chapters(sub_chapters={self.sub_chapters})"

    def __str__(self) -> str:
        return self.__repr__()


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/tower.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias


class TowerChapters:
    def __init__(self, chapters: core.Chapters):
        self.chapters = chapters
        self.item_obtain_states: list[list[bool]] = []

    @staticmethod
    def init() -> TowerChapters:
        return TowerChapters(core.Chapters.init())

    @staticmethod
    def read(data: core.Data) -> TowerChapters:
        ch = core.Chapters.read(data)
        return TowerChapters(ch)

    def write(self, data: core.Data):
        self.chapters.write(data)

    def read_item_obtain_states(self, data: core.Data):
        total_stars = data.read_int()
        total_stages = data.read_int()
        self.item_obtain_states: list[list[bool]] = []
        for _ in range(total_stars):
            self.item_obtain_states.append(data.read_bool_list(total_stages))

    def write_item_obtain_states(self, data: core.Data):
        data.write_int(len(self.item_obtain_states))
        try:
            data.write_int(len(self.item_obtain_states[0]))
        except IndexError:
            data.write_int(0)
        for item_obtain_state in self.item_obtain_states:
            data.write_bool_list(item_obtain_state, write_length=False)

    def serialize(self) -> dict[str, Any]:
        return {
            "chapters": self.chapters.serialize(),
            "item_obtain_states": self.item_obtain_states,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> TowerChapters:
        tower = TowerChapters(
            core.Chapters.deserialize(data.get("chapters", {})),
        )
        tower.item_obtain_states = data.get("item_obtain_states", [])
        return tower

    def __repr__(self):
        return f"Tower({self.chapters}, {self.item_obtain_states})"

    def __str__(self):
        return self.__repr__()

    def get_total_stars(self, chapter_id: int) -> int:
        return len(self.chapters.chapters[chapter_id].chapters)

    def get_total_stages(self, chapter_id: int, star: int) -> int:
        return len(self.chapters.chapters[chapter_id].chapters[star].stages)

    @staticmethod
    def edit_towers(save_file: core.SaveFile):
        towers = save_file.tower
        towers.chapters.edit_chapters(save_file, "V", 7000)


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/challenge.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias
from cli_main import dialog_creator  # was: from bcsfe.cli


class ChallengeChapters:
    def __init__(self, chapters: core.Chapters):
        self.chapters = chapters
        self.scores: list[int] = []
        self.shown_popup: bool = False

    @staticmethod
    def init() -> ChallengeChapters:
        return ChallengeChapters(core.Chapters.init())

    @staticmethod
    def read(data: core.Data) -> ChallengeChapters:
        ch = core.Chapters.read(data)
        return ChallengeChapters(ch)

    def write(self, data: core.Data):
        self.chapters.write(data)

    def read_scores(self, data: core.Data):
        total_scores = data.read_int()
        self.scores = [data.read_int() for _ in range(total_scores)]

    def write_scores(self, data: core.Data):
        data.write_int(len(self.scores))
        for score in self.scores:
            data.write_int(score)

    def read_popup(self, data: core.Data):
        self.shown_popup = data.read_bool()

    def write_popup(self, data: core.Data):
        data.write_bool(self.shown_popup)

    def serialize(self) -> dict[str, Any]:
        return {
            "chapters": self.chapters.serialize(),
            "scores": self.scores,
            "shown_popup": self.shown_popup,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> ChallengeChapters:
        challenge = ChallengeChapters(
            core.Chapters.deserialize(data.get("chapters", {})),
        )
        challenge.scores = data.get("scores", [])
        challenge.shown_popup = data.get("shown_popup", False)
        return challenge

    def __repr__(self):
        return f"Challenge({self.chapters})"

    def __str__(self):
        return self.__repr__()

    def edit_score(self):
        if not self.scores:
            self.scores = [0]
        self.scores[0] = dialog_creator.SingleEditor(
            "challenge_score", self.scores[0], None, localized_item=True
        ).edit()
        self.shown_popup = True
        self.chapters.clear_stage(0, 0, 0, False)


def edit_challenge_score(save_file: core.SaveFile):
    save_file.challenge.edit_score()


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/uncanny.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias
from cli_main import color, dialog_creator  # was: from bcsfe.cli


class UncannyChapters:
    def __init__(self, chapters: core.Chapters, unknown: list[int]):
        self.chapters = chapters
        self.unknown = unknown

    @staticmethod
    def init() -> UncannyChapters:
        return UncannyChapters(core.Chapters.init(), [])

    @staticmethod
    def read(data: core.Data) -> UncannyChapters:
        ch = core.Chapters.read(data, read_every_time=False)
        unknown = data.read_int_list(length=len(ch.chapters))
        return UncannyChapters(ch, unknown)

    def write(self, data: core.Data):
        self.chapters.write(data, write_every_time=False)
        data.write_int_list(self.unknown, write_length=False)

    def serialize(self) -> dict[str, Any]:
        return {
            "chapters": self.chapters.serialize(),
            "unknown": self.unknown,
        }

    @staticmethod
    def deserialize(data: dict[str, Any]) -> UncannyChapters:
        return UncannyChapters(
            core.Chapters.deserialize(data.get("chapters", {})),
            data.get("unknown", []),
        )

    def __repr__(self):
        return f"Uncanny({self.chapters}, {self.unknown})"

    def __str__(self):
        return self.__repr__()

    @staticmethod
    def edit_uncanny(save_file: core.SaveFile):
        uncanny = save_file.uncanny
        uncanny.chapters.edit_chapters(save_file, "NA", 13000)

    @staticmethod
    def edit_catamin_stages(save_file: core.SaveFile):
        choice = dialog_creator.ChoiceInput.from_reduced(
            ["change_clear_amount_catamin", "clear_unclear_stage_catamin"],
            dialog="catamin_stage_clear_q",
        ).single_choice()
        if choice is None:
            return None

        if choice == 1:
            names = core.MapNames(save_file, "B", base_index=14000)
            map_ids = core.EventChapters.select_map_names(names.map_names)
            if map_ids is None:
                return None
            if len(map_ids) >= 2:
                choice2 = dialog_creator.ChoiceInput.from_reduced(
                    ["individual", "all_at_once"], dialog="catamin_clear_amounts_q"
                ).single_choice()
                if choice2 is None:
                    return None
            else:
                choice2 = 1

            if choice2 == 2:
                clear_amount = dialog_creator.IntInput().get_input(
                    "enter_clear_amount_catamin", {}
                )[0]
                if clear_amount is None:
                    return None
                for map_id in map_ids:
                    save_file.event_stages.chapter_completion_count[14_000 + map_id] = (
                        clear_amount
                    )
            elif choice == 1:
                for map_id in map_ids:
                    name = names.map_names.get(map_id) or core.localize("unknown_map")
                    clear_amount = dialog_creator.IntInput().get_input(
                        "enter_clear_amount_catamin_map", {"name": name, "id": map_id}
                    )[0]
                    if clear_amount is None:
                        return None
                    save_file.event_stages.chapter_completion_count[14_000 + map_id] = (
                        clear_amount
                    )

            color.ColoredText.localize("catamin_stage_success")

        elif choice == 2:
            completed_chapters = save_file.catamin_stages.chapters.edit_chapters(
                save_file, "B", 14000
            )
            if completed_chapters is None:
                return None

            # TODO: maybe in the future ask if the user wants to modify the chapter clear amounts


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/game/map/ex_stage.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias


class Stage:
    def __init__(self, clear_amount: int):
        self.clear_amount = clear_amount

    @staticmethod
    def init() -> Stage:
        return Stage(0)

    @staticmethod
    def read(stream: core.Data) -> Stage:
        clear_amount = stream.read_int()
        return Stage(clear_amount)

    def write(self, stream: core.Data):
        stream.write_int(self.clear_amount)

    def serialize(self) -> int:
        return self.clear_amount

    @staticmethod
    def deserialize(data: int) -> Stage:
        return Stage(data)

    def __repr__(self) -> str:
        return f"Stage(clear_amount={self.clear_amount!r})"

    def __str__(self) -> str:
        return f"Stage(clear_amount={self.clear_amount!r})"


class Chapter:
    def __init__(self, stages: list[Stage]):
        self.stages = stages

    @staticmethod
    def init() -> Chapter:
        return Chapter([Stage.init() for _ in range(12)])

    @staticmethod
    def read(stream: core.Data) -> Chapter:
        total = 12
        stages: list[Stage] = []
        for _ in range(total):
            stages.append(Stage.read(stream))
        return Chapter(stages)

    def write(self, stream: core.Data):
        for stage in self.stages:
            stage.write(stream)

    def serialize(self) -> list[int]:
        return [stage.serialize() for stage in self.stages]

    @staticmethod
    def deserialize(data: list[int]) -> Chapter:
        return Chapter([Stage.deserialize(stage) for stage in data])

    def __repr__(self) -> str:
        return f"Chapter(stages={self.stages!r})"

    def __str__(self) -> str:
        return f"Chapter(stages={self.stages!r})"


class ExChapters:
    def __init__(self, chapters: list[Chapter]):
        self.chapters = chapters

    @staticmethod
    def init() -> ExChapters:
        return ExChapters([])

    @staticmethod
    def read(stream: core.Data) -> ExChapters:
        total = stream.read_int()
        chapters: list[Chapter] = []
        for _ in range(total):
            chapters.append(Chapter.read(stream))

        return ExChapters(chapters)

    def write(self, stream: core.Data):
        stream.write_int(len(self.chapters))
        for chapter in self.chapters:
            chapter.write(stream)

    def serialize(self) -> list[list[int]]:
        return [chapter.serialize() for chapter in self.chapters]

    @staticmethod
    def deserialize(data: list[list[int]]) -> ExChapters:
        return ExChapters([Chapter.deserialize(chapter) for chapter in data])

    def __repr__(self) -> str:
        return f"Chapters(chapters={self.chapters!r})"

    def __str__(self) -> str:
        return f"Chapters(chapters={self.chapters!r})"
