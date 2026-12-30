import logging

from ctdclient.model.psa import SeasavePsa

logger = logging.getLogger(__name__)


class MetadataHeader:
    """
    Collects all methods for filling the custom metadata header.
    """

    @staticmethod
    def build_metadata_header(
        psa: SeasavePsa,
        entries: list[tuple[str, str]],
        autostart: bool = False,
    ) -> str:
        """
        Writes the metadata header lines to the psa.

        Parameters
        ----------
        psa: SeasavePsa
            The config file to edit
        entries: list[tuple[str, str]]
            The header names and values, in order
        autostart: bool :
            Whether to start seasave automatically

        """
        lines = [f"{name} = {value}" for name, value in entries]
        psa.set_metadata_header(lines, autostart)
        header = "\n".join(lines)
        logger.debug("Wrote hex metadata header:\n%s", header)
        return header

    @staticmethod
    def build_file_name(
        dship_values: dict[str, str],
        cast_number: int,
        platform: str,
    ) -> str:
        """
        Assemble new file name.

        Parameters
        ----------
        dship_values: dict
            DSHIP responses
        cast_number: int
            The CTD cast number
        platform: str
            The CTD platform type

        Returns
        -------
        The new file name.
        """
        cruise = dship_values.get("Cruise", "")
        if isinstance(cruise, str):
            cruise = cruise.replace("/", "_")
        station = dship_values["Station"]
        return f"{cruise}_{station}_{platform}_{cast_number:04d}.hex"
