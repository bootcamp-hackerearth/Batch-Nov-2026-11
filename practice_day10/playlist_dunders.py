"""Guided OOP lab: Playlist collection implementing Python dunder methods (S1-T29)."""

from typing import Iterator


class Playlist:
    """Custom iterable song collection supporting len, indexing, slicing, in, and str."""

    def __init__(self, name: str, songs: list[str] | None = None) -> None:
        self.name = name.strip()
        self._songs: list[str] = [s.strip() for s in (songs or []) if s.strip()]

    def __len__(self) -> int:
        return len(self._songs)

    def __getitem__(self, index: int | slice) -> str | list[str]:
        return self._songs[index]

    def __iter__(self) -> Iterator[str]:
        return iter(self._songs)

    def __contains__(self, song: object) -> bool:
        return song in self._songs

    def __str__(self) -> str:
        return f"Playlist '{self.name}' ({len(self)} songs)"


if __name__ == "__main__":
    pl = Playlist("Focus Mix", ["Time", "Cornfield Chase", "Experience"])

    assert len(pl) == 3
    assert pl[0] == "Time"
    assert pl[1:] == ["Cornfield Chase", "Experience"]
    assert "Experience" in pl
    assert "Unknown" not in pl
    assert list(pl) == ["Time", "Cornfield Chase", "Experience"]
    assert str(pl) == "Playlist 'Focus Mix' (3 songs)"

    print(pl)
    for idx, track in enumerate(pl, start=1):
        print(f"  {idx}. {track}")
