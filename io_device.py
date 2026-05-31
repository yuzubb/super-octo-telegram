# ======================================================================
# io_device.py
# ======================================================================


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/adb_handler.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias
import io_data as io  # io alias
from cli_main import dialog_creator, color  # was: from bcsfe.cli


class DeviceIDNotSet(Exception):
    pass


class AdbNotInstalled(Exception):
    def __init__(self, result: core.CommandResult):
        self.result = result


class AdbHandler(io.root_handler.RootHandler):
    def __init__(self, root: bool = True):
        self.root_avail = root
        adb_path = core.Path(core.core_data.config.get_str(core.ConfigKey.ADB_PATH))
        self.check_adb_installed(adb_path)
        self.adb_path = adb_path
        self.start_server()
        self.device_id = None
        self.package_name = None
        self.root_result = None

    @staticmethod
    def display_no_adb_error(e: AdbNotInstalled):
        color.ColoredText.localize(
            "adb_not_installed",
            path=core.core_data.config.get_str(core.ConfigKey.ADB_PATH),
            error=e,
        )

    def check_adb_installed(self, path: core.Path):
        result = path.run("version")
        if not result.success:
            raise AdbNotInstalled(result)

    def adb_root_success(self) -> bool:
        if self.root_result is None:
            return False
        result = self.root_result.result.strip()
        return (
            result != "adbd cannot run as root in production builds"
            and result != "not available in Waydroid"
        )

    def start_server(self) -> core.CommandResult:
        return self.adb_path.run("start-server")

    def kill_server(self) -> core.CommandResult:
        return self.adb_path.run("kill-server")

    def root(self) -> core.CommandResult:
        return self.adb_path.run(f"-s {self.get_device()} root")

    def get_connected_devices(self) -> list[str]:
        devices = self.adb_path.run("devices").result.split("\n")
        devices = [device.split("\t")[0] for device in devices[1:-2]]
        return devices

    def set_device(self, device_id: str):
        self.device_id = device_id
        if self.root_avail:
            self.root_result = self.root()

    def get_device(self) -> str:
        if self.device_id is None:
            raise DeviceIDNotSet("Device ID is not set")
        return self.device_id

    def get_device_name(self) -> str:
        return self.run_shell("getprop ro.product.model").result.strip()

    def run_shell(self, command: str) -> core.CommandResult:
        return self.adb_path.run(f'-s {self.get_device()} shell "{command}"')

    def run_root_shell(self, command: str) -> core.CommandResult:
        return self.run_shell(f"su -c '{command}'")

    def adb_pull_file(
        self, device_path: core.Path, local_path: core.Path
    ) -> core.CommandResult:
        return self.adb_path.run(
            f'-s {self.get_device()} pull "{device_path.to_str_forwards()}" "{local_path}"',
        )

    def pull_file(
        self, device_path: core.Path, local_path: core.Path
    ) -> core.CommandResult:
        if not self.adb_root_success():
            result = self.run_root_shell(
                f"cp {device_path.to_str_forwards()} /sdcard/{device_path.basename()} && chmod o+rw /sdcard/{device_path.basename()}"
            )
            if result.exit_code != 0:
                return result
            device_path = core.Path("/sdcard/").add(device_path.basename())

        result = self.adb_pull_file(device_path, local_path)

        if not result.success:
            return result
        if not self.adb_root_success():
            result2 = self.run_shell(f"rm /sdcard/{device_path.basename()}")
            if result2.exit_code != 0:
                return result2
        return result

    def adb_push_file(
        self, local_path: core.Path, device_path: core.Path
    ) -> core.CommandResult:
        return self.adb_path.run(
            f'-s {self.get_device()} push "{local_path}" "{device_path.to_str_forwards()}"'
        )

    def push_file(
        self, local_path: core.Path, device_path: core.Path
    ) -> core.CommandResult:
        orignal_device_path = device_path.copy_object()
        if not self.adb_root_success():
            device_path = core.Path("/sdcard/").add(device_path.basename())

        result = self.adb_push_file(local_path, device_path)
        if not result.success:
            return result
        if not self.adb_root_success():
            result2 = self.run_root_shell(
                f"cp '/sdcard/{device_path.basename()}' '{orignal_device_path.to_str_forwards()}' && chmod o+rw '{orignal_device_path.to_str_forwards()}'"
            )
            result3 = self.run_shell(f"rm '/sdcard/{device_path.basename()}'")
            if result2.exit_code != 0:
                return result2
            if result3.exit_code != 0:
                return result3

        return result

    def stat_file(self, device_path: core.Path) -> core.CommandResult:
        return self.run_shell(f"stat {device_path.to_str_forwards()}")

    def does_file_exist(self, device_path: core.Path) -> bool:
        return self.stat_file(device_path).success

    def get_battlecats_packages(self) -> list[str]:
        cmd = "find /data/data/ -name SAVE_DATA -mindepth 3 -maxdepth 3"
        result = self.run_root_shell(cmd)
        if not result.success:
            return []
        packages: list[str] = []
        for package in result.result.split("\n"):
            parts = package.split("/")
            if len(parts) < 4:
                continue
            packages.append(package.split("/")[3])
        return packages

    def save_battlecats_save(self, local_path: core.Path) -> core.CommandResult:
        result = self.pull_file(self.get_battlecats_save_path(), local_path)
        return result

    def load_battlecats_save(self, local_path: core.Path) -> core.CommandResult:
        return self.push_file(local_path, self.get_battlecats_save_path())

    def close_game(self) -> core.CommandResult:
        return self.run_shell(f"am force-stop {self.get_package_name()}")

    def run_game(self) -> core.CommandResult:
        return self.run_shell(f"monkey --pct-syskeys 0 -p {self.get_package_name()} 1")

    def select_device(self) -> bool:
        devices = self.get_connected_devices()
        device = dialog_creator.ChoiceInput.from_reduced(
            devices, dialog="select_device", single_choice=True
        ).single_choice()
        if not device:
            color.ColoredText.localize("no_device_error")
            return False

        self.set_device(devices[device - 1])
        return True


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/root_handler.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias
import tempfile


class PackageNameNotSet(Exception):
    pass


class RootHandler:
    def __init__(self):
        self.package_name = None

    def is_android(self) -> bool:
        return core.Path.get_root().add("system").exists()

    def set_package_name(self, package_name: str):
        self.package_name = package_name

    def is_rooted(self) -> bool:
        try:
            core.Path.get_root().add("data").add("data").get_dirs()
        except PermissionError:
            return False
        return True

    def get_battlecats_packages(self) -> list[str]:
        packages = core.Path.get_root().add("data").add("data").get_dirs()
        packages = [
            package.basename()
            for package in packages
            if package.add("files").add("SAVE_DATA").exists()
        ]
        return packages

    def get_package_name(self) -> str:
        if self.package_name is None:
            raise PackageNameNotSet("Package name is not set")
        return self.package_name

    def get_battlecats_path(self) -> core.Path:
        return core.Path.get_root().add("data").add("data").add(self.get_package_name())

    def get_battlecats_save_path(self) -> core.Path:
        return self.get_battlecats_path().add("files").add("SAVE_DATA")

    def save_battlecats_save(self, local_path: core.Path) -> core.CommandResult:
        self.get_battlecats_save_path().copy(local_path)
        return core.CommandResult.create_success()

    def load_battlecats_save(self, local_path: core.Path) -> core.CommandResult:
        local_path.copy(self.get_battlecats_save_path())
        return core.CommandResult.create_success()

    def close_game(self) -> core.CommandResult:
        cmd = core.Command(
            f"sudo pkill -f {self.get_package_name()}",
        )
        return cmd.run()

    def run_game(self) -> core.CommandResult:
        cmd = core.Command(
            f"sudo monkey -p {self.get_package_name()} -c android.intent.category.LAUNCHER 1",
        )
        return cmd.run()

    def rerun_game(self) -> core.CommandResult:
        result = self.close_game()
        if not result.success:
            return result
        result = self.run_game()
        if not result.success:
            return result

        return core.CommandResult.create_success()

    def save_locally(
        self, local_path: core.Path | None = None
    ) -> tuple[core.Path | None, core.CommandResult]:
        if local_path is None:
            local_path = core.Path.get_documents_folder().add("saves").add("SAVE_DATA")
        local_path.parent().generate_dirs()
        result = self.save_battlecats_save(local_path)
        if not result.success:
            return None, result

        return local_path, result

    def load_locally(self, local_path: core.Path) -> core.CommandResult:
        success = self.load_battlecats_save(local_path)
        if not success:
            return core.CommandResult.create_failure()

        success = self.rerun_game()
        if not success:
            return core.CommandResult.create_failure()

        return core.CommandResult.create_success()

    def load_save(
        self, save: core.SaveFile, rerun_game: bool = True
    ) -> core.CommandResult:
        with tempfile.TemporaryDirectory() as temp_dir:
            local_path = core.Path(temp_dir).add("SAVE_DATA")
            save.to_data().to_file(local_path)
            result = self.load_battlecats_save(local_path)
            if not result.success:
                return result
        if rerun_game:
            result = self.rerun_game()

        return result


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/waydroid.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations

import core_init as core  # core alias
from cli_main import color  # was: from bcsfe.cli
import io_data as io  # io alias
from io_path_config import CommandResult  # was: from bcsfe.core.io.command


class WayDroidNotInstalledError(Exception):
    def __init__(self, result: CommandResult):
        self.result = result


class WayDroidHandler(io.root_handler.RootHandler):
    def __init__(self):
        self.check_waydroid_installed()

        self.adb_handler = io.adb_handler.AdbHandler(root=False)

        self.package_name = None

    def set_package_name(self, package_name: str):
        self.package_name = package_name
        self.adb_handler.set_package_name(self.package_name)

    @staticmethod
    def display_waydroid_not_installed(e: WayDroidNotInstalledError):
        color.ColoredText.localize("waydroid_not_installed", error=e)
        return

    @staticmethod
    def check_waydroid_installed():
        result = io.command.Command("waydroid -V").run()
        if not result.success:
            raise WayDroidNotInstalledError(result)

    def run_shell_cmd(self, command: str) -> core.CommandResult:
        cmd = "waydroid shell"
        use_pkexec = core.core_data.config.get_bool(core.ConfigKey.USE_PKEXEC_WAYDROID)
        if use_pkexec:
            cmd = "pkexec " + cmd
        return io.command.Command(cmd).run(f"{command}")

    def pull_file(
        self, device_path: core.Path, local_path: core.Path
    ) -> core.CommandResult:
        # copy file to sdcard

        result = self.run_shell_cmd(
            f"cp {device_path.to_str_forwards()} /sdcard/{device_path.basename()} && chmod o+rw /sdcard/{device_path.basename()}"
        )

        if not result.success:
            return result

        device_path = core.Path("/sdcard/").add(device_path.basename())

        # adb pull

        result = self.adb_handler.adb_pull_file(device_path, local_path)
        if not result.success:
            return result

        # delete /sdcard file again
        #
        return self.adb_handler.run_shell(f"rm /sdcard/{device_path.basename()}")

    def push_file(
        self, local_path: core.Path, device_path: core.Path
    ) -> core.CommandResult:
        original_device_path = device_path.copy_object()

        device_path = core.Path("/sdcard/").add(device_path.basename())

        # push to /sdcard with adb

        import time

        time.sleep(0.25)
        result = self.adb_handler.adb_push_file(local_path, device_path)

        if not result.success:
            return result

        result = self.run_shell_cmd(
            f"cp '/sdcard/{device_path.basename()}' '{original_device_path.to_str_forwards()}' && chmod o+rw '{original_device_path.to_str_forwards()}'"
        )

        if not result.success:
            return result

        # remove temp file
        #
        return self.adb_handler.run_shell(f"rm '/sdcard/{device_path.basename()}'")

    def get_battlecats_packages(self) -> list[str]:
        cmd = "find /data/data/ -name SAVE_DATA -mindepth 3 -maxdepth 3"
        result = self.run_shell_cmd(cmd)

        if not result.success:
            return []

        packages: list[str] = []

        for package in result.result.split("\n"):
            parts = package.split("/")
            if len(parts) < 4:
                continue

            packages.append(package.split("/")[3])

        return packages

    def save_battlecats_save(self, local_path: core.Path) -> core.CommandResult:
        return self.pull_file(self.get_battlecats_save_path(), local_path)

    def load_battlecats_save(self, local_path: core.Path) -> core.CommandResult:
        return self.push_file(local_path, self.get_battlecats_save_path())

    def run_game(self) -> core.CommandResult:
        return self.adb_handler.run_game()

    def close_game(self) -> core.CommandResult:
        return self.adb_handler.close_game()


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/git_handler.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import core_init as core  # core alias
from cli_main import color  # was: from bcsfe.cli


class Repo:
    def __init__(self, url: str, output_error: bool = True):
        self.url = url
        self.output_error = output_error
        self.success = self.clone()

    def get_repo_name(self) -> str:
        return self.url.split("/")[-1]

    def get_path(self) -> core.Path:
        path = GitHandler.get_repo_folder().add(self.get_repo_name())
        path.generate_dirs()
        return path

    def run_cmd(self, cmd: str) -> bool:
        result = core.Command(cmd).run()
        success = result.exit_code == 0
        if not success and self.output_error:
            color.ColoredText.localize("failed_to_run_git_cmd", cmd=cmd)
        return success

    def clone_to_temp(self, path: core.Path) -> bool:
        cmd = f"git clone {self.url} {path}"
        return self.run_cmd(cmd)

    def clone(self) -> bool:
        if self.is_cloned():
            return True
        cmd = f"git clone {self.url} {self.get_path()}"
        success = self.run_cmd(cmd)
        if not success:
            self.get_path().remove()
        return success

    def pull(self) -> bool:
        cmd = f"git -C {self.get_path()} pull"
        return self.run_cmd(cmd)

    def fetch(self) -> bool:
        cmd = f"git -C {self.get_path()} fetch"
        return self.run_cmd(cmd)

    def get_file(self, file_path: core.Path) -> core.Data | None:
        path = self.get_path().add(file_path)
        try:
            return path.read()
        except FileNotFoundError:
            return None

    def get_temp_file(
        self, temp_folder: core.Path, file_path: core.Path
    ) -> core.Data:
        path = temp_folder.add(file_path)
        return path.read()

    def get_folder(self, folder_path: core.Path) -> core.Path | None:
        path = self.get_path().add(folder_path)
        if path.exists():
            return path
        return None

    def is_cloned(self) -> bool:
        return (
            len(self.get_path().get_dirs()) > 0
            or len(self.get_path().get_paths_dir()) > 0
        )


class GitHandler:
    @staticmethod
    def get_repo_folder() -> core.Path:
        repo_folder = core.Path.get_documents_folder().add("repos")
        repo_folder.generate_dirs()
        return repo_folder

    def get_repo(self, repo_url: str, output_error: bool = True) -> Repo | None:
        repo = Repo(repo_url)
        if repo.success:
            return repo
        if output_error:
            color.ColoredText.localize("failed_to_get_repo", url=repo_url)
        return None

    @staticmethod
    def is_git_installed() -> bool:
        cmd = "git --version"
        return core.Command(cmd).run().exit_code == 0
