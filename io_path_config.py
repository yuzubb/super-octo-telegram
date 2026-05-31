# ======================================================================
# io_path_config.py
# ======================================================================


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/path.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import glob
import os
import shutil

import core_init as core  # core alias
import re


class Path:
    def __init__(self, path: str = "", is_relative: bool = False):
        if isinstance(path, Path):
            path = path.path
        if is_relative:
            self.path = self.get_relative_path(path)
        else:
            self.path = path

    def is_relative(self) -> bool:
        return not os.path.isabs(self.path)

    @staticmethod
    def get_root() -> Path:
        return Path(os.sep)

    def get_relative_path(self, path: str) -> str:
        return os.path.join(self.get_files_folder().path, path)

    @staticmethod
    def get_files_folder() -> Path:
        file = Path(os.path.realpath(__file__))
        if file.get_extension() == "pyc":
            path = file.parent().parent().parent().parent().add("files")
        else:
            path = file.parent().parent().parent().add("files")
        return path

    def strip_trailing_slash(self) -> Path:
        return Path(self.path.rstrip("/"))

    def open(self):
        self.generate_dirs()
        if os.name == "nt":
            os.startfile(self.path)  # type: ignore
        elif os.name == "posix":
            cmd = f"dbus-send --session --dest=org.freedesktop.FileManager1 --type=method_call --print-reply /org/freedesktop/FileManager1 org.freedesktop.FileManager1.ShowItems array:string:'file://{self.path}' string:''"
            core.Command(cmd, display_output=False).run_in_thread()
        elif os.name == "mac":
            core.Command(f"open {self.path}", display_output=False).run()
        else:
            raise OSError("Unknown OS")

    def open_file(self):
        os_name = os.name
        if os_name == "nt":
            os.startfile(self.path)  # type: ignore
        elif os_name == "posix":
            cmd = f"xdg-open {self.path}"
            core.Command(cmd, display_output=False).run_in_thread()
        elif os_name == "mac":
            core.Command(f"open {self.path}", display_output=False).run()
        else:
            raise OSError("Unknown OS")

    def run(self, arg: str = "", display_output: bool = False) -> core.CommandResult:
        cmd_text = self.path + " " + arg
        cmd = core.Command(cmd_text, display_output=display_output)
        return cmd.run()

    def to_str(self) -> str:
        return self.path

    def to_str_forwards(self) -> str:
        return self.path.replace("\\", "/")

    @staticmethod
    def get_documents_folder(app_name: str = "bcsfe") -> Path:
        os_name = os.name
        if os_name == "nt":
            path = Path.join(os.environ["USERPROFILE"], "Documents", app_name)
        elif os_name == "posix":
            path = Path.join(os.environ["HOME"], "Documents", app_name)
        elif os_name == "mac":
            path = Path.join(os.environ["HOME"], "Documents", app_name)
        else:
            raise OSError("Unknown OS")
        path.generate_dirs()
        return path

    def is_empty(self) -> bool:
        return self.path == ""

    def generate_dirs(self: Path) -> Path:
        if self.is_empty():
            return self
        if not self.exists():
            try:
                self.__make_dirs()
            except OSError as e:
                print(e, self)
        return self

    def create(self) -> Path:
        if not self.exists():
            self.write(core.Data("test"))
        return self

    def exists(self) -> bool:
        return os.path.exists(self.path)

    def __make_dirs(self) -> Path:
        os.makedirs(self.path)
        return self

    def basename(self) -> str:
        return os.path.basename(self.path)

    @staticmethod
    def join(*paths: str | Path) -> Path:
        _paths: list[str] = [str(path) for path in paths]
        return Path(os.path.join(*_paths))

    def add(self, *paths: str | Path) -> Path:
        _paths: list[str] = [str(path) for path in paths]
        return Path(os.path.join(self.path, *_paths))

    def strip_leading_slash(self) -> Path:
        return Path(self.path.lstrip("/").lstrip("\\"))

    def __str__(self) -> str:
        return self.path

    def __repr__(self) -> str:
        return self.path

    def remove_tree(self, ignoreErrors: bool = False) -> Path:
        if self.exists():
            shutil.rmtree(self.path, ignore_errors=ignoreErrors)
        return self

    def remove(self):
        if self.exists():
            if self.is_directory():
                self.remove_tree()
            else:
                os.remove(self.path)

    def has_files(self) -> bool:
        return len(os.listdir(self.path)) > 0

    def copy(self, target: Path):
        if self.exists():
            if self.is_directory():
                self.copy_tree(target)
            else:
                try:
                    target.parent().generate_dirs()
                    shutil.copy(self.path, target.path)
                except shutil.SameFileError:
                    pass
        else:
            raise FileNotFoundError(f"File not found: {self.path}")

    def copy_thread(self, target: Path):
        core.Thread("copy", self.copy, (target,)).start()

    def copy_tree(self, target: Path):
        if target.exists():
            target.remove_tree()
        if self.exists():
            target.parent().generate_dirs()
            shutil.copytree(self.path, target.path)

    def read(self, create: bool = False) -> core.Data:
        if self.exists():
            return core.Data.from_file(self)
        elif create:
            self.write(core.Data())
            return self.read()
        else:
            raise FileNotFoundError(f"File not found: {self.path}")

    def write(self, data: core.Data):
        data.to_file(self)

    def get_paths_dir(self, regex: str | None = None) -> list[Path]:
        if self.exists():
            if regex is None:
                return [self.add(file) for file in os.listdir(self.path)]
            else:
                files: list[Path] = []
                for file in os.listdir(self.path):
                    if re.search(regex, file):
                        files.append(self.add(file))
                return files
        return []

    def get_files(self, regex: str | None = None) -> list[Path]:
        return [file for file in self.get_paths_dir(regex) if file.is_file()]

    def is_file(self) -> bool:
        return os.path.isfile(self.path)

    def get_dirs(self) -> list["Path"]:
        return [file for file in self.get_paths_dir() if file.is_directory()]

    def glob(self, pattern: str, recursive: bool = False) -> list[Path]:
        return [
            Path(path)
            for path in glob.glob(self.add(pattern).path, recursive=recursive)
        ]

    def strip_path_from(self, path: Path) -> Path:
        return Path(self.path.replace(path.path, "")).strip_leading_slash()

    def is_directory(self) -> bool:
        return os.path.isdir(self.path)

    def change_name(self, name: str) -> Path:
        return self.parent().add(name)

    def rename(self, name: str, overwrite: bool = False):
        if not self.exists():
            raise FileNotFoundError(f"File not found: {self.path}")
        new_path = self.change_name(name)
        if new_path.path == self.path:
            return
        if new_path.exists():
            if overwrite:
                new_path.remove()
            else:
                raise FileExistsError(f"File already exists: {new_path}")
        os.rename(self.path, new_path.path)
        self.path = new_path.path

    def parent(self) -> Path:
        return Path(os.path.dirname(self.path))

    def change_extension(self, extension: str) -> Path:
        if extension.startswith("."):
            extension = extension[1:]
        return Path(self.path.rsplit(".", 1)[0] + "." + extension)

    def remove_extension(self) -> Path:
        return Path(self.path.rsplit(".", 1)[0])

    def get_extension(self) -> str:
        try:
            return self.path.rsplit(".", 1)[1]
        except IndexError:
            return ""

    def get_file_name(self) -> str:
        return os.path.basename(self.path)

    def get_file_name_path(self) -> Path:
        return Path(self.get_file_name())

    def get_file_name_without_extension(self) -> str:
        return self.get_file_name().rsplit(".", 1)[0]

    def get_file_size(self) -> int:
        return os.path.getsize(self.path)

    def get_absolute_path(self) -> Path:
        return Path(os.path.abspath(self.path))

    def copy_object(self) -> Path:
        return Path(self.path)


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/config.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import enum
from typing import Any
import core_init as core  # core alias
from cli_main import color, dialog_creator  # was: from bcsfe.cli
import requests


class ConfigKey(enum.Enum):
    UPDATE_TO_BETA = "update_to_beta"
    SHOW_UPDATE_MESSAGE = "show_update_message"
    LOCALE = "locale"
    SHOW_MISSING_LOCALE_KEYS = "show_missing_locale_keys"
    DISABLE_MAXES = "disable_maxes"
    MAX_BACKUPS = "max_backups"
    THEME = "theme"
    RESET_CAT_DATA = "reset_cat_data"
    SET_CAT_CURRENT_FORMS = "set_cat_current_forms"
    STRICT_UPGRADE = "strict_upgrade"
    SEPARATE_CAT_EDIT_OPTIONS = "separate_cat_edit_options"
    STRICT_BAN_PREVENTION = "strict_ban_prevention"
    MAX_REQUEST_TIMEOUT = "max_request_timeout"
    GAME_DATA_REPO = "game_data_repo"
    FORCE_LANG_GAME_DATA = "force_lang_game_data"
    CLEAR_TUTORIAL_ON_LOAD = "clear_tutorial_on_load"
    REMOVE_BAN_MESSAGE_ON_LOAD = "remove_ban_message_on_load"
    UNLOCK_CAT_ON_EDIT = "unlock_cat_on_edit"
    USE_FILE_DIALOG = "use_file_dialog"
    ADB_PATH = "adb_path"
    IGNORE_PARSE_ERROR = "ignore_parse_error"
    USE_WAYDROID = "use_waydroid"
    USE_PKEXEC_WAYDROID = "use_pkexec_waydroid"


class Config:
    def __init__(self, path: core.Path | None, print_yaml_err: bool = True):
        if path is None:
            path = Config.get_config_path()
        config = core.YamlFile(path, print_yaml_err)
        self.config: dict[ConfigKey, Any] = {}
        for key, value in config.yaml.items():
            try:
                self.config[ConfigKey(key)] = value
            except ValueError:
                pass
        self.config_object = config
        self.initialize_config()

    @staticmethod
    def get_config_path() -> core.Path:
        return core.Path.get_documents_folder().add("config.yaml")

    def __getitem__(self, key: ConfigKey) -> Any:
        return self.config[key]

    def __setitem__(self, key: ConfigKey, value: Any) -> None:
        self.config[key] = value

    def __contains__(self, key: ConfigKey) -> bool:
        return key in self.config

    @staticmethod
    def get_defaults() -> dict[ConfigKey, Any]:
        initial_values = {
            ConfigKey.UPDATE_TO_BETA: False,
            ConfigKey.SHOW_UPDATE_MESSAGE: True,
            ConfigKey.LOCALE: "en",
            ConfigKey.SHOW_MISSING_LOCALE_KEYS: False,
            ConfigKey.DISABLE_MAXES: False,
            ConfigKey.MAX_BACKUPS: 50,
            ConfigKey.THEME: "default",
            ConfigKey.RESET_CAT_DATA: True,
            ConfigKey.SET_CAT_CURRENT_FORMS: True,
            ConfigKey.STRICT_UPGRADE: False,
            ConfigKey.SEPARATE_CAT_EDIT_OPTIONS: True,
            ConfigKey.STRICT_BAN_PREVENTION: False,
            ConfigKey.MAX_REQUEST_TIMEOUT: 30,
            ConfigKey.GAME_DATA_REPO: "https://git.battlecatsmodding.org/fieryhenry/BCData/raw/branch/main/metadata.json",
            ConfigKey.FORCE_LANG_GAME_DATA: False,
            ConfigKey.CLEAR_TUTORIAL_ON_LOAD: True,
            ConfigKey.REMOVE_BAN_MESSAGE_ON_LOAD: True,
            ConfigKey.UNLOCK_CAT_ON_EDIT: True,
            ConfigKey.USE_FILE_DIALOG: True,
            ConfigKey.ADB_PATH: "adb",
            ConfigKey.IGNORE_PARSE_ERROR: False,
            ConfigKey.USE_WAYDROID: False,
            ConfigKey.USE_PKEXEC_WAYDROID: True,
        }
        return initial_values

    def get_default(self, key: ConfigKey) -> Any:
        value = Config.get_defaults()[key]
        return value

    def set_default(self, key: ConfigKey):
        value = self.get_default(key)
        self.config[key] = value
        self.save()
        return value

    def initialize_config(self):
        initial_values = Config.get_defaults()

        for key, value in initial_values.items():
            if key not in self.config:
                self.config[key] = value
        self.save()

    def save(self):
        for key, value in self.config.items():
            self.config_object.yaml[key.value] = value
        self.config_object.save()

    def get(self, key: ConfigKey) -> Any:
        value = self.config[key]
        if value is None:
            return self.set_default(key)
        return value

    def get_game_data_repo(self, fix_old_repo: bool = True) -> str:
        if fix_old_repo and self.get_str(ConfigKey.GAME_DATA_REPO) in [
            "https://raw.githubusercontent.com/fieryhenry/BCData/master/",
            "https://git.fyhenry.uk/henry/BCData/raw/branch/main/info.json",
        ]:
            self.set(
                ConfigKey.GAME_DATA_REPO, self.get_default(ConfigKey.GAME_DATA_REPO)
            )
        return self.get_str(ConfigKey.GAME_DATA_REPO)

    def get_str(self, key: ConfigKey) -> str:
        value = self.get(key)
        if not isinstance(value, str):
            return self.set_default(key)
        return value

    def get_bool(self, key: ConfigKey) -> bool:
        value = self.get(key)
        if not isinstance(value, bool):
            return self.set_default(key)
        return value

    def get_int(self, key: ConfigKey) -> int:
        value = self.get(key)
        if not isinstance(value, int):
            return self.set_default(key)
        return value

    def reset(self):
        self.config.clear()
        self.config_object.remove()
        self.initialize_config()

    def set(self, key: ConfigKey, value: Any):
        self.config[key] = value
        self.save()

    def get_bool_text(self, value: bool) -> str:
        if value:
            return core.core_data.local_manager.get_key("enabled")
        return core.core_data.local_manager.get_key("disabled")

    def get_full_input_localized(
        self, key: ConfigKey, current_value: str, default_value: str
    ) -> str:
        return core.core_data.local_manager.get_key(
            "config_full",
            key_desc=core.core_data.local_manager.get_key(
                Config.get_desc_key(key),
                current_value=current_value,
                default_value=default_value,
                escape=False,
            ),
            escape=False,
        )

    def edit_bool(self, key: ConfigKey):
        value = self.get_bool(key)
        color.ColoredText(
            self.get_full_input_localized(
                key,
                self.get_bool_text(value),
                self.get_bool_text(self.get_default(key)),
            ),
        )
        choice = dialog_creator.ChoiceInput(
            ["enable", "disable"],
            ["enable", "disable"],
            [],
            {},
            "enable_disable_dialog",
            True,
        ).single_choice()
        if choice is None:
            return
        choice -= 1
        if choice == 0:
            value = True
        elif choice == 1:
            value = False
        self.set(key, value)
        print()
        color.ColoredText.localize(
            "config_success",
        )

    @staticmethod
    def get_desc_key(key: ConfigKey) -> str:
        return key.value + "_desc"

    def edit_int(self, key: ConfigKey):
        text = self.get_full_input_localized(
            key, str(self.get_int(key)), str(self.get_default(key))
        )
        color.ColoredText.localize(text)
        value = dialog_creator.SingleEditor(
            key.value, self.get_int(key), signed=False, localized_item=True
        ).edit()
        self.set(key, value)

        color.ColoredText.localize(
            "config_success",
        )

    def edit_game_data_repo(self):
        text = self.get_full_input_localized(
            ConfigKey.GAME_DATA_REPO,
            self.get_str(ConfigKey.GAME_DATA_REPO),
            self.get_default(ConfigKey.GAME_DATA_REPO),
        )
        color.ColoredText.localize(text)
        value = dialog_creator.StringInput().get_input_locale(
            "game_data_repo_dialog", {}
        )
        if value is None:
            value = self.get_default(ConfigKey.GAME_DATA_REPO)
        color.ColoredText.localize("validating_game_repo")
        try:
            resp = core.RequestHandler(value).get()
        except (requests.exceptions.MissingSchema, requests.exceptions.InvalidSchema):
            color.ColoredText.localize("invalid_url")
            return
        if resp is None:
            color.ColoredText.localize("no_internet_or_connection_error")
            return
        if resp.status_code != 200:
            color.ColoredText.localize(
                "invalid_response", response_code=resp.status_code
            )
            return
        self.set(ConfigKey.GAME_DATA_REPO, value)
        color.ColoredText.localize(
            "config_success",
        )

    def edit_str(self, key: ConfigKey):
        text = self.get_full_input_localized(
            key,
            self.get_str(key),
            self.get_default(key),
        )

        color.ColoredText.localize(text)

        str_val = core.core_data.local_manager.get_key(key.value)

        value = dialog_creator.StringInput().get_input_locale(
            "string_config_dialog", {"val": str_val}
        )
        if value is None:
            return

        self.set(key, value)
        color.ColoredText.localize("config_success")

    def edit_locale(self):
        text = self.get_full_input_localized(
            ConfigKey.LOCALE,
            self.get_str(ConfigKey.LOCALE),
            self.get_default(ConfigKey.LOCALE),
        )
        color.ColoredText.localize(text)
        all_locales = core.LocalManager.get_all_locales()
        options = all_locales.copy() + ["add_locale", "remove_locale"]
        value = dialog_creator.ChoiceInput.from_reduced(
            options,
            dialog="locale_dialog",
            single_choice=True,
        ).single_choice()
        if value is None:
            return
        value -= 1
        if value == len(all_locales) + 1:  # remove_locale
            options: list[str] = []
            for locale in all_locales:
                if locale.startswith("ext-"):
                    options.append(locale)

            if not options:
                color.ColoredText.localize(
                    "no_external_locales",
                )
                return

            options.append("cancel")

            choices, _ = dialog_creator.ChoiceInput.from_reduced(
                options, dialog="locale_remove_dialog"
            ).multiple_choice()
            if choices is None:
                return
            for choice in choices:
                if choice == len(options) - 1:
                    return
                core.LocalManager.remove_locale(options[choice])
                color.ColoredText.localize(
                    "locale_removed",
                    locale_name=options[choice],
                )
            return
        elif value == len(all_locales):  # add_locale
            if not core.GitHandler.is_git_installed():
                color.ColoredText.localize(
                    "git_not_installed",
                )
                return
            git_repo = color.ColoredInput().localize("enter_locale_git_repo").strip()
            external_locale = core.ExternalLocale.from_git_repo(git_repo)
            if external_locale is None:
                color.ColoredText.localize(
                    "invalid_git_repo",
                )
                return
            locale_name = external_locale.get_full_name()
            if locale_name in all_locales:
                if not dialog_creator.YesNoInput().get_input_once(
                    "locale_already_exists",
                    {"locale_name": locale_name},
                ):
                    color.ColoredText.localize(
                        "locale_cancelled",
                    )
                    return

            external_locale.save()

            value = locale_name
            color.ColoredText.localize(
                "locale_added",
            )
        else:
            value = all_locales[value]
        self.set(ConfigKey.LOCALE, value)
        color.ColoredText.localize(
            "locale_changed",
            locale_name=value,
        )
        color.ColoredText.localize(
            "config_success",
        )

    def edit_theme(self):
        themes = core.ThemeHandler.get_all_themes()
        current_theme = self.get_str(ConfigKey.THEME)
        if current_theme not in themes:
            current_theme = "default"
        text = self.get_full_input_localized(
            ConfigKey.THEME,
            current_theme,
            self.get_default(ConfigKey.THEME),
        )
        color.ColoredText.localize(text)
        options = themes.copy() + ["add_theme", "remove_theme"]
        value = dialog_creator.ChoiceInput.from_reduced(
            options,
            dialog="theme_dialog",
            single_choice=True,
        ).single_choice()
        if value is None:
            return
        value -= 1
        if value == len(themes) + 1:  # remove_theme
            options: list[str] = []
            for theme in themes:
                if theme.startswith("ext-"):
                    options.append(theme)

            if not options:
                color.ColoredText.localize(
                    "no_external_themes",
                )
                return

            options.append("cancel")

            choices, _ = dialog_creator.ChoiceInput.from_reduced(
                options, dialog="theme_remove_dialog"
            ).multiple_choice()
            if choices is None:
                return
            for choice in choices:
                if choice == len(options) - 1:
                    return
                core.ThemeHandler.remove_theme(options[choice])
                color.ColoredText.localize(
                    "theme_removed",
                    theme_name=options[choice],
                )
            return
        elif value == len(themes):  # add_theme
            if not core.GitHandler.is_git_installed():
                color.ColoredText.localize(
                    "git_not_installed",
                )
                return
            git_repo = color.ColoredInput().localize("enter_theme_git_repo").strip()
            external_theme = core.ExternalTheme.from_git_repo(git_repo)
            if external_theme is None:
                color.ColoredText.localize(
                    "invalid_git_repo",
                )
                return
            theme_name = external_theme.get_full_name()
            if theme_name in themes:
                if not dialog_creator.YesNoInput().get_input_once(
                    "theme_already_exists",
                    {"theme_name": theme_name},
                ):
                    color.ColoredText.localize(
                        "theme_cancelled",
                    )
                    return

            external_theme.save()

            value = theme_name
            color.ColoredText.localize(
                "theme_added",
            )
        else:
            value = themes[value]
        self.set(ConfigKey.THEME, value)
        color.ColoredText.localize(
            "theme_changed",
            theme_name=value,
        )

    @staticmethod
    def edit_config(_: Any = None):
        config = core.core_data.config
        features = list(ConfigKey)

        choice = dialog_creator.ChoiceInput.from_reduced(
            [key.value for key in features],
            dialog="config_dialog",
            single_choice=True,
        ).single_choice()
        if choice is None:
            return
        choice -= 1
        feature = features[choice]
        print()
        if isinstance(config.get(feature), bool):
            core.core_data.config.edit_bool(feature)
        elif isinstance(config.get(feature), int):
            core.core_data.config.edit_int(feature)
        elif feature == ConfigKey.LOCALE:
            core.core_data.config.edit_locale()
        elif feature == ConfigKey.THEME:
            core.core_data.config.edit_theme()
        elif feature == ConfigKey.GAME_DATA_REPO:
            core.core_data.config.edit_game_data_repo()
        elif isinstance(config.get(feature), str):
            core.core_data.config.edit_str(feature)
        print()


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/command.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import subprocess
import threading


class CommandResult:
    def __init__(self, result: str, exit_code: int):
        self.result = result
        self.exit_code = exit_code

    def __str__(self) -> str:
        return self.result

    def __repr__(self) -> str:
        return f"Result({self.result!r}, {self.exit_code!r})"

    @property
    def success(self) -> bool:
        return self.exit_code == 0

    @staticmethod
    def create_success(result: str = "") -> CommandResult:
        return CommandResult(result, 0)

    @staticmethod
    def create_failure(result: str = "") -> CommandResult:
        return CommandResult(result, 1)


class Command:
    def __init__(self, command: str, display_output: bool = True):
        self.command = command
        self.display_output = display_output

    def run(self, inputData: str = "\n") -> CommandResult:
        self.process = subprocess.Popen(
            self.command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.PIPE,
            shell=True,
            universal_newlines=True,
        )
        output, _ = self.process.communicate(inputData)
        return_code = self.process.wait()
        return CommandResult(output, return_code)

    def run_in_thread(self, inputData: str = "\n") -> None:
        self.thread = threading.Thread(target=self.run, args=(inputData,))
        self.thread.start()


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/thread_helper.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Callable, Any, Iterable
import threading


class Thread:
    def __init__(
        self,
        name: str,
        target: Callable[..., Any],
        args: Iterable[Any] | None = None,
    ):
        self.name = name
        self.target = target
        self.args: Iterable[Any] = args if args is not None else []
        self._thread: threading.Thread | None = None

    def start(self):
        self._thread = threading.Thread(
            target=self.target, args=self.args, name=self.name
        )
        self._thread.start()

    def join(self):
        if self._thread is not None:
            self._thread.join()

    def is_alive(self) -> bool:
        if self._thread is not None:
            return self._thread.is_alive()
        return False

    @staticmethod
    def run(name: str, target: Callable[..., None], args: Any):
        thread = Thread(name, target, args)
        thread.start()
        return thread


def thread_run_many_helper(funcs: list[Callable[..., Any]], *args: list[Any]):
    for i in range(len(funcs)):
        args_ = args[i]
        funcs[i](*args_)
    return


def thread_run_many(
    funcs: list[Callable[..., Any]], args: Any = None, max_threads: int = 16
) -> list[Thread]:
    chunk_size = len(funcs) // max_threads
    if chunk_size == 0:
        chunk_size = 1
    callable_chunks: list[list[Callable[..., Any]]] = []
    args_chunks: list[list[Any]] = []
    for i in range(0, len(funcs), chunk_size):
        callable_chunks.append(funcs[i : i + chunk_size])
        args_chunks.append(args[i : i + chunk_size])

    threads: list[Thread] = []
    for i in range(len(callable_chunks)):
        args_ = args_chunks[i]
        if args is None:
            args_ = []

        threads.append(
            Thread.run(
                "run_many_helper",
                thread_run_many_helper,
                (callable_chunks[i], *args_),
            )
        )

    for thread in threads:
        thread.join()

    return threads
