from pathlib import Path

from tomlkit.toml_file import TOMLFile


class ConfigurationFile:
    """Read, edit, and save one TOML configuration file."""

    def __init__(self, path_to_config: Path | str):
        self.path_to_config = Path(path_to_config)
        self.read_config()

    def __str__(self):
        return str(self.path_to_config)

    def __getitem__(self, key):
        return self.data[key]

    def __setitem__(self, key, value):
        self.data[key] = value

    def read_config(self) -> None:
        self.data = TOMLFile(self.path_to_config).read()

    def write(self) -> None:
        TOMLFile(self.path_to_config).write(self.data)

    def get_section(self, section: str):
        table = self.data
        for name in section.split("."):
            table = table[name]
        return table

    def get_setting(self, section: str, key: str):
        return self.get_section(section)[key]

    def save_setting(self, section: str, key: str, value) -> None:
        table = self.get_section(section)
        table[key] = value
        self.write()

    def reload(self) -> None:
        self.read_config()


class InvalidConfigFile(Exception):
    """Raise when config is missing a critical value."""
