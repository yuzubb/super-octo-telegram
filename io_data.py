# ======================================================================
# io_data.py
# ======================================================================


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/data.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import base64
import enum
from io import BytesIO
import struct
import typing
from typing import Any, Literal
import core_init as core  # core alias
import datetime


class PaddingType(enum.Enum):
    PKCS7 = enum.auto()
    ZERO = enum.auto()
    NONE = enum.auto()


class Data:
    def __init__(
        self, data: bytes | str | None | int | bool | Data | Any = None
    ):
        if isinstance(data, str):
            self.data = data.encode("utf-8")
        elif isinstance(data, bytes):
            self.data = data
        elif isinstance(data, bool):
            value = 1 if data else 0
            self.data = str(value).encode("utf-8")
        elif isinstance(data, int):
            self.data = str(data).encode("utf-8")
        elif isinstance(data, Data):
            self.data = data.data
        elif data is None:
            self.data = b""
        elif hasattr(data, "__bytes__"):
            self.data = bytes(data)
        else:
            raise TypeError(
                f"data must be bytes, str, int, bool, Data, or None, not {type(data)}"
            )
        self.pos = 0
        self.set_little_endiness()
        self.buffer_enabled = False

    def __bytes__(self) -> bytes:
        return self.data

    def __buffer__(self, flags: int, /) -> memoryview:
        return memoryview(self.data)

    @staticmethod
    def from_hex(hex: str) -> Data:
        return Data(bytes.fromhex(hex))

    def enable_buffer(self):
        self.data_buffer: list[bytes] = []
        self.buffer_enabled = True

    def end_buffer(self):
        self.buffer_enabled = False
        self.data = b"".join(self.data_buffer)
        self.data_buffer = []

    def set_endiness(self, endiness: Literal["<", ">"]):
        self.endiness = endiness

    def set_little_endiness(self):
        self.set_endiness("<")

    def set_big_endiness(self):
        self.set_endiness(">")

    def is_empty(self) -> bool:
        return len(self.data) == 0

    def to_file(self, path: core.Path):
        with open(path.path, "wb") as f:
            f.write(self.data)

    def copy(self) -> Data:
        return Data(self.data)

    @staticmethod
    def from_file(path: core.Path) -> Data:
        with open(path.path, "rb") as f:
            return Data(f.read())

    def set_pos(self, pos: int):
        if pos < 0:
            pos = len(self.data) + pos
        self.pos = pos

    def reset_pos(self):
        self.pos = 0

    def clear(self):
        self.data = b""
        self.pos = 0

    def get_pos(self) -> int:
        return self.pos

    def to_hex(self) -> str:
        return self.data.hex()

    def __len__(self) -> int:
        return len(self.data)

    def __add__(self, other: Data) -> Data:
        return Data(self.data + other.data)

    @typing.overload
    def __getitem__(self, key: int) -> int:
        pass

    @typing.overload
    def __getitem__(self, key: slice) -> Data:
        pass

    def __getitem__(self, key: int | slice) -> int | Data:
        if isinstance(key, int):
            return self.data[key]
        elif isinstance(key, slice):  # type: ignore
            return Data(self.data[key])
        else:
            raise TypeError("key must be int or slice")

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Data):
            return self.data == other.data
        else:
            return False

    def get_bytes(self) -> bytes:
        return self.data

    def read_bytes(self, length: int) -> bytes:
        result = self.data[self.pos : self.pos + length]
        self.pos += length
        return result

    def read_to_end(self, remaining_data: int = 0) -> bytes:
        length = len(self.data) - self.pos - remaining_data
        return self.read_bytes(length)

    def read_int(self) -> int:
        result = struct.unpack(f"{self.endiness}i", self.read_bytes(4))[0]
        return result

    def read_variable_length_int(self) -> int:
        i = 0
        for _ in range(4):
            i3 = i << 7
            read = self.read_ubyte()
            i = i3 | (read & 0x7F)
            if read & 0x80 == 0:
                return i
        return i

    def write_variable_length_int(self, value: int):
        value = int(value)
        i2 = 0
        i3 = 0
        while value >= 128:
            i2 |= ((value & 0x7F) | 0x8000) << (i3 * 8)
            i3 += 1
            value >>= 7
        i4 = i2 | (value << (i3 * 8))
        i5 = i3 + 1
        for i6 in range(i5):
            self.write_ubyte((i4 >> (((i5 - i6) - 1) * 8)) & 0xFF)

    def read_int_list(self, length: int | None = None) -> list[int]:
        if length is None:
            length = self.read_int()
        result: list[int] = []
        for _ in range(length):
            result.append(self.read_int())
        return result

    def read_bool_list(self, length: int | None = None) -> list[bool]:
        if length is None:
            length = self.read_int()
        result: list[bool] = []
        for _ in range(length):
            result.append(self.read_bool())
        return result

    def read_string_list(self, length: int | None = None) -> list[str]:
        if length is None:
            length = self.read_int()
        result: list[str] = []
        for _ in range(length):
            result.append(self.read_string())
        return result

    def read_byte_list(self, length: int | None = None) -> list[int]:
        if length is None:
            length = self.read_int()
        result: list[int] = []
        for _ in range(length):
            result.append(self.read_byte())
        return result

    def read_short_list(self, length: int | None = None) -> list[int]:
        if length is None:
            length = self.read_int()
        result: list[int] = []
        for _ in range(length):
            result.append(self.read_short())
        return result

    def read_uint(self) -> int:
        result = struct.unpack(f"{self.endiness}I", self.read_bytes(4))[0]
        return result

    def read_short(self) -> int:
        result = struct.unpack(f"{self.endiness}h", self.read_bytes(2))[0]
        return result

    def read_ushort(self) -> int:
        result = struct.unpack(f"{self.endiness}H", self.read_bytes(2))[0]
        return result

    def read_byte(self) -> int:
        result = struct.unpack(f"{self.endiness}b", self.read_bytes(1))[0]
        return result

    def read_ubyte(self) -> int:
        result = struct.unpack(f"{self.endiness}B", self.read_bytes(1))[0]
        return result

    def read_float(self) -> float:
        result = struct.unpack(f"{self.endiness}f", self.read_bytes(4))[0]
        return result

    def read_double(self) -> float:
        result = struct.unpack(f"{self.endiness}d", self.read_bytes(8))[0]
        return result

    def read_string(self, length: int | None = None) -> str:
        if length is None:
            length = self.read_int()
        result = self.read_bytes(length).decode("utf-8")
        return result

    def read_utf8_string_by_char_length(self, length: int | None = None) -> str:
        if length is None:
            length = self.read_int()
        if length == 0:
            return ""
        result_bytes = b""
        result_str = ""
        while True:
            byte = self.read_bytes(1)[0]
            result_bytes += bytes([byte])
            try:
                result_str = result_bytes.decode("utf-8")
            except UnicodeDecodeError:
                continue
            if len(result_str) == length:
                break
        return result_str

    def read_long(self) -> int:
        result = struct.unpack(f"{self.endiness}q", self.read_bytes(8))[0]
        return result

    def read_ulong(self) -> int:
        result = struct.unpack(f"{self.endiness}Q", self.read_bytes(8))[0]
        return result

    def read_date(self):
        year = self.read_int()
        month = self.read_int()
        day = self.read_int()
        hour = self.read_int()
        minute = self.read_int()
        second = self.read_int()
        return datetime.datetime(year, month, day, hour, minute, second)

    def write_date(self, date: datetime.datetime):
        self.write_int(date.year)
        self.write_int(date.month)
        self.write_int(date.day)
        self.write_int(date.hour)
        self.write_int(date.minute)
        self.write_int(date.second)

    def write_bytes(self, data: bytes):
        if self.buffer_enabled:
            self.data_buffer.append(data)
        else:
            self.data += data
        self.pos += len(data)

    def write_int(self, value: int):
        value = int(value)
        self.write_bytes(struct.pack(f"{self.endiness}i", value))

    def write_uint(self, value: int):
        value = int(value)
        self.write_bytes(struct.pack(f"{self.endiness}I", value))

    def write_short(self, value: int):
        value = int(value)
        self.write_bytes(struct.pack(f"{self.endiness}h", value))

    def write_ushort(self, value: int):
        value = int(value)
        self.write_bytes(struct.pack(f"{self.endiness}H", value))

    def write_byte(self, value: int):
        value = int(value)
        self.write_bytes(struct.pack(f"{self.endiness}b", value))

    def write_ubyte(self, value: int):
        value = int(value)
        self.write_bytes(struct.pack(f"{self.endiness}B", value))

    def write_float(self, value: float):
        self.write_bytes(struct.pack(f"{self.endiness}f", value))

    def write_double(self, value: float):
        self.write_bytes(struct.pack(f"{self.endiness}d", value))

    def write_string(self, value: str, write_length: bool = True):
        if write_length:
            self.write_int(len(value.encode("utf-8")))
        self.write_bytes(value.encode("utf-8"))

    def write_long(self, value: int):
        self.write_bytes(struct.pack(f"{self.endiness}q", value))

    def write_ulong(self, value: int):
        self.write_bytes(struct.pack(f"{self.endiness}Q", value))

    def write_list(
        self,
        value: list[Any],
        data_type: str,
        empty_value: Any = None,
        write_length: bool = True,
        length: int | None = None,
    ):
        if length is None:
            length = len(value)
        if write_length:
            self.write_int(length)
        if length > len(value):
            value += [empty_value] * (length - len(value))
        elif length < len(value):
            value = value[:length]
        for item in value:
            getattr(self, f"write_{data_type}")(item)

    def write_int_list(
        self,
        value: list[int],
        write_length: bool = True,
        length: int | None = None,
    ):
        self.write_list(value, "int", 0, write_length, length)

    def write_bool_list(
        self,
        value: list[bool],
        write_length: bool = True,
        length: int | None = None,
    ):
        self.write_list(value, "bool", False, write_length, length)

    def write_string_list(
        self,
        value: list[str],
        write_length: bool = True,
        length: int | None = None,
    ):
        self.write_list(value, "string", "", write_length, length)

    def write_byte_list(
        self,
        value: list[int],
        write_length: bool = True,
        length: int | None = None,
    ):
        self.write_list(value, "byte", 0, write_length, length)

    def write_short_list(
        self,
        value: list[int],
        write_length: bool = True,
        length: int | None = None,
    ):
        self.write_list(value, "short", 0, write_length, length)

    def read_bool(self) -> bool:
        return self.read_byte() != 0

    def write_bool(self, value: bool):
        self.write_byte(int(value))

    def read_int_tuple(self) -> tuple[int, int]:
        return self.read_int(), self.read_int()

    def read_int_tuple_list(
        self, length: int | None = None
    ) -> list[tuple[int, int]]:
        if length is None:
            length = self.read_int()
        result: list[tuple[int, int]] = []
        for _ in range(length):
            result.append(self.read_int_tuple())
        return result

    def write_int_tuple(self, value: tuple[int, int]):
        self.write_int(value[0])
        self.write_int(value[1])

    def write_int_tuple_list(
        self,
        value: list[tuple[int, int]],
        write_length: bool = True,
        length: int | None = None,
    ):
        self.write_list(value, "int_tuple", (0, 0), write_length, length)

    def read_int_bool_dict(self, length: int | None = None) -> dict[int, bool]:
        if length is None:
            length = self.read_int()
        result: dict[int, bool] = {}
        for _ in range(length):
            key = self.read_int()
            value = self.read_bool()
            result[key] = value
        return result

    def write_int_bool_dict(
        self, value: dict[int, bool], write_length: bool = True
    ):
        if write_length:
            self.write_int(len(value))
        for key, item in value.items():
            self.write_int(key)
            self.write_bool(item)

    def read_int_int_dict(self, length: int | None = None) -> dict[int, int]:
        if length is None:
            length = self.read_int()
        result: dict[int, int] = {}
        for _ in range(length):
            key = self.read_int()
            value = self.read_int()
            result[key] = value
        return result

    def write_int_int_dict(
        self, value: dict[int, int], write_length: bool = True
    ):
        if write_length:
            self.write_int(len(value))
        for key, item in value.items():
            self.write_int(key)
            self.write_int(item)

    def read_int_double_dict(
        self, length: int | None = None
    ) -> dict[int, float]:
        if length is None:
            length = self.read_int()
        result: dict[int, float] = {}
        for _ in range(length):
            key = self.read_int()
            value = self.read_double()
            result[key] = value
        return result

    def write_int_double_dict(
        self, value: dict[int, float], write_length: bool = True
    ):
        if write_length:
            self.write_int(len(value))
        for key, item in value.items():
            self.write_int(key)
            self.write_double(item)

    def read_short_bool_dict(
        self, length: int | None = None
    ) -> dict[int, bool]:
        if length is None:
            length = self.read_int()
        result: dict[int, bool] = {}
        for _ in range(length):
            key = self.read_short()
            value = self.read_bool()
            result[key] = value
        return result

    def write_short_bool_dict(
        self, value: dict[int, bool], write_length: bool = True
    ):
        if write_length:
            self.write_int(len(value))
        for key, item in value.items():
            self.write_short(key)
            self.write_bool(item)

    def unpad_pkcs7(self) -> Data | None:
        try:
            pad = self.data[-1]
        except IndexError:
            return None
        if pad > len(self.data):
            return None
        if self.data[-pad:] != bytes([pad] * pad):
            return None
        return Data(self.data[:-pad])

    def split(self, separator: bytes, maxsplit: int = -1) -> list[Data]:
        data_list: list[Data] = []
        for line in self.data.split(separator, maxsplit):
            data_list.append(Data(line))
        return data_list

    def to_int(self) -> int:
        try:
            return int(self.data.decode())
        except ValueError:
            return 0

    def to_int_little(self) -> int:
        return int.from_bytes(self.data, "little")

    def to_str(self) -> str:
        try:
            return self.data.decode(encoding="utf-8")
        except UnicodeDecodeError:
            return ""

    def to_bool(self) -> bool:
        return bool(self.to_int())

    @staticmethod
    def int_list_data_list(int_list: list[int]) -> list[Data]:
        data_list: list[Data] = []
        for integer in int_list:
            data_list.append(Data(str(integer)))
        return data_list

    @staticmethod
    def string_list_data_list(string_list: list[Any]) -> list[Data]:
        data_list: list[Data] = []
        for string in string_list:
            data_list.append(Data(str(string)))
        return data_list

    @staticmethod
    def data_list_int_list(data_list: list[Data]) -> list[int]:
        int_list: list[int] = []
        for data in data_list:
            int_list.append(data.to_int())
        return int_list

    @staticmethod
    def data_list_string_list(data_list: list[Data]) -> list[str]:
        string_list: list[str] = []
        for data in data_list:
            string_list.append(data.to_str())
        return string_list

    def to_bytes(self) -> bytes:
        return self.data

    @staticmethod
    def from_many(others: list[Data], joiner: Data | None = None) -> Data:
        data_lst: list[bytes] = []
        for other in others:
            data_lst.append(other.data)
        if joiner is None:
            return Data(b"".join(data_lst))
        else:
            return Data(joiner.data.join(data_lst))

    @staticmethod
    def from_int_list(
        int_list: list[int], endianess: Literal["little", "big"]
    ) -> Data:
        bytes_data = b""
        for integer in int_list:
            bytes_data += integer.to_bytes(4, endianess)
        return Data(bytes_data)

    def strip(self) -> Data:
        return Data(self.data.strip())

    def replace(self, old_data: Data, new_data: Data) -> Data:
        return Data(self.data.replace(old_data.data, new_data.data))

    def set(self, value: bytes | str | None | int | bool) -> None:
        self.data = Data(value).data

    def to_bytes_io(self) -> BytesIO:
        return BytesIO(self.data)

    def __repr__(self) -> str:
        return f"Data({self.data!r})"

    def __str__(self) -> str:
        return self.to_str()

    def to_base_64(self) -> str:
        return base64.b64encode(self.data).decode()

    @staticmethod
    def from_base_64(string: str) -> Data:
        return Data(base64.b64decode(string))

    def to_csv(self, *args: Any, **kwargs: Any) -> core.CSV:
        return core.CSV(self, *args, **kwargs)

    def search(self, search_data: Data, start: int = 0) -> int:
        return self.data.find(search_data.data, start)

    def add_line(
        self, line: Data | str | None | bytes | int | bool = None
    ) -> Data:
        line = Data(line)
        self.data += line.data + b"\r\n"
        return self


class PaddedInt:
    def __init__(self, value: int, size: int):
        self.value = value
        self.size = size

    def __int__(self):
        return self.value

    def __str__(self):
        return str(self.value).zfill(self.size)

    def __repr__(self):
        return f"PaddedInt({self.value}, {self.size})"

    def to_str(self):
        return str(self)


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/bc_csv.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import csv as csv_module
import enum
from typing import Any
import typing
import core_init as core  # core alias


class DelimeterType(enum.Enum):
    COMMA = ","
    TAB = "\t"
    PIPE = "|"


class Delimeter:
    def __init__(self, de: DelimeterType | str):
        if isinstance(de, str):
            self.delimiter = DelimeterType(de)
        else:
            self.delimiter = de

    @staticmethod
    def from_country_code_res(cc: core.CountryCode) -> Delimeter:
        if cc.get_cc_lang() == core.CountryCodeType.JP:
            return Delimeter(DelimeterType.COMMA)
        return Delimeter(DelimeterType.PIPE)

    def __str__(self) -> str:
        return self.delimiter.value


class Cell:
    def __init__(self, dt: core.Data):
        self.data = dt

    def to_str(self) -> str:
        return self.data.to_str()

    def to_int(self) -> int:
        return self.data.to_int()

    def to_bool(self) -> bool:
        return self.data.to_bool()

    def __repr__(self) -> str:
        return f"Cell({self.data})"

    def __str__(self) -> str:
        return self.data.to_str()


class Row:
    def __init__(self, cells: list[Cell]):
        self.cells = cells
        self.index = 0

    @typing.overload
    def __getitem__(self, index: int) -> Cell: ...

    @typing.overload
    def __getitem__(self, index: slice) -> Row: ...

    def __getitem__(self, index: int | slice) -> Cell | Row:
        if isinstance(index, int):
            try:
                return self.cells[index]
            except IndexError:
                return Cell(core.Data(""))
        try:
            return Row(self.cells[index])
        except IndexError:
            return Row([])

    def __len__(self) -> int:
        return len(self.cells)

    @staticmethod
    def from_list(dt: list[core.Data]) -> Row:
        cells: list[Cell] = []
        for item in dt:
            cells.append(Cell(item))
        return Row(cells)

    def __repr__(self) -> str:
        return f"Row({self.cells})"

    def __str__(self) -> str:
        return self.__repr__()

    def __iter__(self):
        self.index = 0
        return iter(self.cells)

    def __next__(self):
        if self.index >= len(self.cells):
            raise StopIteration
        else:
            self.index += 1
            return self.cells[self.index - 1]

    def next(self):
        return next(self)

    def next_opt(self) -> Cell | None:
        if self.done():
            return None
        return self.next()

    def done(self):
        return self.index >= len(self.cells)

    def next_int(self) -> int:
        return self.next().to_int()

    def next_str(self) -> str:
        return self.next().to_str()

    def next_bool(self) -> bool:
        return self.next().to_bool()

    def next_int_opt(self) -> int | None:
        val = self.next_opt()
        if val is None:
            return None
        return val.to_int()

    def next_str_opt(self) -> str | None:
        val = self.next_opt()
        if val is None:
            return None
        return val.to_str()

    def next_bool_opt(self) -> bool | None:
        val = self.next_opt()
        if val is None:
            return None
        return val.to_bool()

    def to_str_list(self) -> list[str]:
        return [cell.to_str() for cell in self.cells]

    def to_int_list(self) -> list[int]:
        return [cell.to_int() for cell in self.cells]


class CSV:
    def __init__(
        self,
        file_data: core.Data,
        delimiter: Delimeter | str = Delimeter(DelimeterType.COMMA),
        remove_padding: bool = False,
        remove_comments: bool = True,
        remove_empty: bool = True,
    ):
        self.file_data = file_data
        if remove_padding:
            data = self.file_data.unpad_pkcs7()
            if data is None:
                self.file_data = self.file_data
            else:
                self.file_data = data

        self.delimiter = delimiter
        self.remove_comments = remove_comments
        self.remove_empty = remove_empty
        self.index = 0
        self.parse()

    def parse(self):
        reader = csv_module.reader(
            self.file_data.data.decode("utf-8").splitlines(),
            delimiter=str(self.delimiter),
        )
        self.lines: list[Row] = []
        for row in reader:
            new_row: list[core.Data] = []
            full_row = f"{str(self.delimiter)}".join(row)
            if self.remove_comments:
                full_row = full_row.split("//")[0]
            row = full_row.split(str(self.delimiter))
            if row or not self.remove_empty:
                for item in row:
                    item = item.strip()
                    if item or not self.remove_empty:
                        new_row.append(core.Data(item))
                if new_row or not self.remove_empty:
                    self.lines.append(Row.from_list(new_row))

    def get_row(self, index: int) -> Row:
        try:
            return self.lines[index]
        except IndexError:
            return Row([])

    def __getitem__(self, index: int) -> Row:
        return self.get_row(index)

    def __len__(self) -> int:
        return len(self.lines)

    @staticmethod
    def from_file(
        pt: core.Path, delimiter: Delimeter = Delimeter(DelimeterType.COMMA)
    ) -> CSV:
        return CSV(pt.read(), delimiter)

    def add_line(self, line: list[Any] | Any):
        if not isinstance(line, list):
            line = [line]
        new_line: list[core.Data] = []
        for item in line:
            new_line.append(core.Data(str(item)))
        self.lines.append(Row.from_list(new_line))

    def set_line(self, index: int, line: list[Any]):
        new_line: list[core.Data] = []
        for item in line:
            new_line.append(core.Data(item))
        try:
            self.lines[index] = Row.from_list(new_line)
        except IndexError:
            self.lines.append(Row.from_list(new_line))

    def to_data(self) -> core.Data:
        csv: list[str] = []
        for line in self.lines:
            for i, item in enumerate(line):
                csv.append(str(item))
                if i != len(line) - 1:
                    csv.append(str(self.delimiter))
            csv.append("\r\n")
        return core.Data("".join(csv))

    def read_line(self) -> Row | None:
        try:
            line = self.lines[self.index]
        except IndexError:
            return None

        self.index += 1
        return line

    def reset_index(self):
        self.index = 0

    def has_line(self) -> bool:
        return self.index < len(self.lines)

    def __iter__(self):
        return self

    def __next__(self) -> Row:
        line = self.read_line()
        if line is None:
            raise StopIteration
        return line

    def extend(self, length: int, sub_length: int = 0):
        for _ in range(length):
            if sub_length == 0:
                self.lines.append(Row.from_list([]))
            else:
                self.lines.append(Row.from_list([core.Data("")] * sub_length))


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/json_file.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
import json
from typing import Any
import core_init as core  # core alias


class JsonFile:
    def __init__(self, data: core.Data):
        self.json = json.loads(data.data)

    @staticmethod
    def from_path(path: core.Path) -> JsonFile:
        return JsonFile(path.read())

    @staticmethod
    def from_object(js: Any) -> JsonFile:
        return JsonFile(core.Data(json.dumps(js)))

    @staticmethod
    def from_data(data: core.Data) -> JsonFile:
        return JsonFile(data)

    def to_data(self, indent: int | None = 4) -> core.Data:
        return core.Data(json.dumps(self.json, indent=indent))

    def to_file(self, path: core.Path) -> None:
        path.write(self.to_data())

    def to_object(self) -> Any:
        return self.json

    def get(self, key: str) -> Any:
        return self.json[key]

    def set(self, key: str, value: Any) -> None:
        self.json[key] = value

    def __str__(self) -> str:
        return str(self.json)

    def __getitem__(self, key: str) -> Any:
        return self.json[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.json[key] = value


# ────────────────────────────────────────────────────────────
# SOURCE: src/bcsfe/core/io/yaml.py
# ────────────────────────────────────────────────────────────

from __future__ import annotations
from typing import Any
import core_init as core  # core alias
from cli_main import cli  # was: from bcsfe
import yaml


class YamlFile:
    def __init__(self, path: core.Path, print_err: bool = True):
        self.path = path
        self.yaml: dict[str, Any] = {}
        if self.path.exists():
            self.data = path.read()
            try:
                yml = yaml.safe_load(self.data.data)
                if not isinstance(yml, dict):
                    self.yaml = {}
                    self.save(print_err)
                else:
                    self.yaml = yml
            except yaml.YAMLError:
                self.yaml = {}
                self.save(print_err)
        else:
            self.yaml = {}
            self.save(print_err)

    def save(self, print_err: bool = True) -> None:
        self.path.parent().generate_dirs()

        try:
            with open(self.path.path, "w", encoding="utf-8") as f:
                yaml.dump(self.yaml, f)
        except FileNotFoundError:
            if print_err:
                cli.color.ColoredText.localize("yaml_create_error", path=self.path.path)

    def __getitem__(self, key: str) -> Any:
        return self.yaml[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self.yaml[key] = value

    def __delitem__(self, key: str) -> None:
        del self.yaml[key]

    def __contains__(self, key: str) -> bool:
        return key in self.yaml

    def __iter__(self):
        return iter(self.yaml)

    def __len__(self) -> int:
        return len(self.yaml)

    def __repr__(self) -> str:
        return self.yaml.__repr__()

    def __str__(self) -> str:
        return self.yaml.__str__()

    def get(self, key: str) -> Any:
        return self.yaml.get(key)

    def remove(self) -> None:
        self.path.remove()
        self.yaml = {}
