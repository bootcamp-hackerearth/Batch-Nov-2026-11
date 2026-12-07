"""Guided OOP lab: Employee inheritance, super(), polymorphism, and __str__/__repr__ (S1-T29)."""


class Employee:
    """Base employee class with salary and default bonus calculation."""

    def __init__(self, name: str, base_salary: float) -> None:
        self.name = name.strip()
        self.base_salary = float(base_salary)

    def calculate_bonus(self) -> float:
        """Return default 10% annual bonus."""
        return round(self.base_salary * 0.10, 2)

    def __str__(self) -> str:
        return f"{self.name} (${self.base_salary:,.2f})"

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r}, base_salary={self.base_salary})"


class Developer(Employee):
    """Developer subclass with primary language and 15% bonus."""

    def __init__(self, name: str, base_salary: float, language: str) -> None:
        super().__init__(name=name, base_salary=base_salary)
        self.language = language.strip()

    def calculate_bonus(self) -> float:
        """Return 15% annual bonus for developers."""
        return round(self.base_salary * 0.15, 2)

    def __str__(self) -> str:
        return f"Developer {self.name} [{self.language}] (${self.base_salary:,.2f})"


class Manager(Employee):
    """Manager subclass with team size and 20% bonus plus team allowance."""

    def __init__(self, name: str, base_salary: float, team_size: int) -> None:
        super().__init__(name=name, base_salary=base_salary)
        self.team_size = team_size

    def calculate_bonus(self) -> float:
        """Return 20% annual bonus plus $500 per direct report."""
        return round(self.base_salary * 0.20 + self.team_size * 500.0, 2)

    def __str__(self) -> str:
        return f"Manager {self.name} [team={self.team_size}] (${self.base_salary:,.2f})"


if __name__ == "__main__":
    staff: list[Employee] = [
        Employee("Alex", 60000),
        Developer("Edwin", 80000, "Python"),
        Manager("Kavinaya", 100000, 6),
    ]

    bonuses = [emp.calculate_bonus() for emp in staff]
    assert bonuses == [6000.0, 12000.0, 23000.0]
    assert isinstance(staff[1], Employee)
    assert isinstance(staff[2], Employee)
    assert "Python" in str(staff[1])
    assert "Manager(name='Kavinaya'" in repr(staff[2])

    for emp in staff:
        print(f"{emp} -> bonus=${emp.calculate_bonus():,.2f}")
