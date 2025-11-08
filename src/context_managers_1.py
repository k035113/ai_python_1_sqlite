
import os
import sys
import shutil
from sqlalchemy import create_engine, inspect, MetaData, select, Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.orm import declarative_base, Mapped, mapped_column, Session, sessionmaker
from datetime import datetime, timedelta
from random import uniform


# 1. Usunięcie pliku z bazą danych SQLite, jeśli taki istnieje w katalogu roboczym.
print(f"Przygotowanie katalogu do zapisania bazy danych SQLite")
# Sprawdzenie katalogu roboczego
katalog = os.getcwd()
print("Katalog roboczy:", katalog)

# Wyświetlenie zawartości katalogu roboczego
pliki = os.listdir()
print("Zawartość katalogu roboczego:", pliki)

# Utworzenie katalogu do przechorowywania bazy danych SQLite
# Jeśli już taki katalog istnieje, to zostanie usunięty,
# a w jego miejsce utworzony nowy.

def katalog_baza_sqlite():
    """
    Tworzy katalog 'baza_sqlite' w bieżącym katalogu roboczym.
    Jeśli katalog już istnieje, usuwa go wraz z całą zawartością i tworzy od nowa.
    """
    try:
        katalog_baza_sqlite = os.getcwd()
        sciezka_bazy = os.path.join(katalog_baza_sqlite, "baza_sqlite")

        # Usuń katalog, jeśli istnieje
        if os.path.exists(sciezka_bazy):
            shutil.rmtree(sciezka_bazy)
            print(f"Istniejący katalog '{sciezka_bazy}' został usunięty.")

        # Utwórz katalog od nowa
        os.makedirs(sciezka_bazy)
        print(f"Utworzono katalog: {sciezka_bazy}")
        print("Zawartość katalogu roboczego:", pliki)

    except Exception as e:
        print(f"Błąd podczas tworzenia katalogu 'baza': {e}")

katalog_baza_sqlite()


# Utworzenie bazy danych SQLite z dwoma tabelami
print(f"Zadanie: Utworzenie bazy danych SQLite z dwoma tabelami zawierającymi z definiowanie kolumny")
print(f"\n Baza danych SQLite 'baza_sqlite_1.db' zostanie utworzona w katalogu 'baza_sqlite'")


# Utworzenie klasy bazowej dla ORM
Base = declarative_base()

# Utworzenie połączenia z bazą danych SQLite
engine = create_engine("sqlite:///baza_sqlite/baza_sqlite_1.db", echo=True)

# Zdefiniowanie tabeli Experiment
class Experiment(Base):
    __tablename__ = "Experiment"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    type: Mapped[int] = mapped_column(Integer)
    finished: Mapped[bool] = mapped_column(Boolean, default=False)

# Zdefiniowanie tabeli DataPoint
class DataPoint(Base):
    __tablename__ = "DataPoint"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    real_value: Mapped[float] = mapped_column(Float)
    target_value: Mapped[float] = mapped_column(Float)

# Utworzenie tabel w bazie danych
Base.metadata.create_all(engine)

print("Baza danych 'baza_sqlite_1.db' z dwoma tabelami w katalogu baza_sqlite została utworzona.")



# Sprawdzenie zawartości utworzonej bazy dany SQLite

def pokaz_strukture_bazy(sciezka_bazy: str):
    """
    Funkcja wyświetla strukturę tabel w podanej bazie danych SQLite.
    
    Parametry:
        sciezka_bazy (str): Ścieżka do pliku bazy danych SQLite, np. 'baza_sqlite_1.db'
    """
    try:
        engine = create_engine("sqlite:///baza_sqlite/baza_sqlite_1.db")
        inspector = inspect(engine)

        print("\n Struktura tabel w bazie danych")

        for table_name in inspector.get_table_names():
            print(f"Tabela: {table_name}")
            
            # Struktura tabeli
            columns = inspector.get_columns(table_name)
            print("Struktura kolumn:")
            for col in columns:
                print(f"  {col['name']} ({col['type']})")
            
    except Exception as e:
        print(f"Błąd podczas odczytu struktury bazy: {e}")

pokaz_strukture_bazy("baza_sqlite_1.db")



# Wypisanie zawartości tabel

def pokaz_zawartosc_bazy(sciezka_bazy: str):
    """
    Funkcja wypisuje zawartość wszystkich tabel w podanej bazie danych SQLite.
    """
    try:
        engine = create_engine("sqlite:///baza_sqlite/baza_sqlite_1.db")
        metadata = MetaData()
        metadata.reflect(bind=engine)  # wczytanie wszystkich tabel

        print("\n Zawartość tabel w bazie danych")

        with engine.connect() as conn:
            for table_name, table in metadata.tables.items():
                print(f"\n Tabela: {table_name} zawiera")
                
                # Wypisanie nagłówków kolumn
                naglowki = table.columns.keys()
                print(" | ".join(naglowki))
                
                # Pobranie wszystkich wierszy
                stmt = select(table)
                result = conn.execute(stmt)
                
                # Wypisanie wszystkich wierszy
                rows = result.fetchall()
                if rows:
                    for row in rows:
                        print(" | ".join(str(value) for value in row))
                else:
                    print("(tabela jest pusta)")

        print("\n Koniec wyświetlania zawartości bazy.\n")

    except Exception as e:
        print(f"Błąd podczas wyświetlania zawartości bazy: {e}")

pokaz_zawartosc_bazy("baza_sqlite_1.db")



# Dodanie wierszy do kolumn
# Utworzenie sesji
with Session(engine) as session:
    print("\n Zadanie: Dodanie 2 losowych wierszy do tabeli Experiment i 5 losowych wierszy do tabeli DataPointów.")
    # Tworzenie wierszy z losowymi wartościami dla tabeli Esperiment
    experiments = []
    for _ in range(2):  # 2 wiersze z losowymi wartościami
        expe = Experiment(
            title=round(uniform(0, 100), 2),
            created_at=datetime.now() + timedelta(days=round(uniform(0, 10))),
            type=round(uniform(0, 100), 2),
            finished=uniform(0, 1) > 0.5
        )
        experiments.append(expe)

    # Dodanie wierszy do kolumny Experiment i zapisanie sesji 
    session.add_all(experiments)
    session.commit()

    # Tworzenie wierszy z losowymi wartościami dla tabeli DataPoint
    data_points = []
    for _ in range(5):  # 5 wierszy z losowymi wartościami
        dp = DataPoint(
            real_value=round(uniform(0, 100), 2),
            target_value=round(uniform(0, 100), 2)
        )
        data_points.append(dp)

    #  Dodanie wierszy do kolumny DataPoint i zapisanie sesji 
    session.add_all(data_points)
    session.commit()

    print("\n Dodano 2 losowe wiersze do tabeli Experiment i 5 losowych wierszy do tabeli DataPointów.")


pokaz_zawartosc_bazy("baza_sqlite_1.db")


# Usunięcie wszystkich wierszy z tabel w bazie

print(f"Zadanie: Usunięcie wszystkich wierszy z tabel w bazie")

# Połączenie z bazą
engine = create_engine("sqlite:///baza_sqlite/baza_sqlite_1.db")
Session = sessionmaker(bind=engine)
session = Session()

# Usunięcie wszystkich wierszy z tabel
session.query(Experiment).delete()
session.query(DataPoint).delete()

# Zatwierdzenie zmian
session.commit()

print("Wszystkie wiersze z tabel Experiment i DataPoint zostały usunięte.")

pokaz_zawartosc_bazy("baza_sqlite_1.db")



#Usuniecie całej bazy danych

print(f"Usunięcie całej bazy danych z katalogu 'baza_slite'")


def pokaz_zawartosc_katalogu(katalog_path: str):
    """
    Wyświetla zawartość podanego katalogu, rozdzielając pliki i podkatalogi.

    Parametry:
        katalog_path (str): Ścieżka do katalogu, którego zawartość chcemy wyświetlić.
    """
    if not os.path.exists(katalog_path):
        print(f" Katalog '{katalog_path}' nie istnieje.")
        return

    pliki = [f for f in os.listdir(katalog_path) if os.path.isfile(os.path.join(katalog_path, f))]
    podkatalogi = [d for d in os.listdir(katalog_path) if os.path.isdir(os.path.join(katalog_path, d))]

    print(f" Zawartość katalogu '{katalog_path}':\n")

    print(" Podkatalogi:")
    if podkatalogi:
        for d in podkatalogi:
            print(f"  - {d}")
    else:
        print("  (brak podkatalogów)")

    print("\n Pliki:")
    if pliki:
        for f in pliki:
            print(f"  - {f}")
    else:
        print("  (brak plików)")

pokaz_zawartosc_katalogu('baza_sqlite')


katalog_baza_sqlite()

# Sprawdzenie dla pewności zawartości katalogu 'baza_sqlite' po usunięciu jego zawartości

print(f"Zawartości katalogu 'baza_sqlite' po wykonaniu osunięcia zawartości")

pokaz_zawartosc_katalogu('baza_sqlite')


# Utworzenie bazy danych SQLite z relacją jeden-do-wielu między Experiment a DataPoin
from sqlalchemy import create_engine, Integer, String, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, Mapped, mapped_column, relationship
from datetime import datetime
import os

print("Zadanie: Utworzenie bazy danych SQLite z relacją jeden-do-wielu między Experiment a DataPoint")
print("\nBaza danych SQLite 'baza_sqlite_1.db' zostanie utworzona w katalogu 'baza_sqlite'")


# Utworzenie klasy bazowej dla ORM
Base = declarative_base()

# Zdefiniowanie tabeli Experiment
class Experiment(Base):
    __tablename__ = "Experiment"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    type: Mapped[int] = mapped_column(Integer)
    finished: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relacja jeden-do-wielu: jeden eksperyment ma wiele punktów danych
    data_points = relationship("DataPoint", back_populates="experiment", cascade="all, delete-orphan")


# Zdefiniowanie tabeli DataPoint
class DataPoint(Base):
    __tablename__ = "DataPoint"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    real_value: Mapped[float] = mapped_column(Float)
    target_value: Mapped[float] = mapped_column(Float)
    experiment_id: Mapped[int] = mapped_column(Integer, ForeignKey("Experiment.id"))

    # Relacja zwrotna: każdy punkt danych należy do jednego eksperymentu
    experiment = relationship("Experiment", back_populates="data_points")


# Utworzenie tabel w bazie danych
engine = create_engine("sqlite:///baza_sqlite/baza_sqlite_1.db", echo=True)
Base.metadata.create_all(engine)

print("Baza danych 'baza_sqlite_1.db' z relacją jeden-do-wielu została utworzona.")

pokaz_strukture_bazy("baza_sqlite_1.db")


# Sprawdzenie relacji w bazie danych

print(f"\n Sprawdznie relacji w bazie danych")

from sqlalchemy import inspect, create_engine, MetaData, Table

# Połączenie z bazą
engine = create_engine("sqlite:///baza_sqlite/baza_sqlite_1.db")

# Pobranie metadanych
metadata = MetaData()
metadata.reflect(bind=engine)

# Iteracja po wszystkich tabelach
for table_name, table in metadata.tables.items():
    print(f"\nTabela: {table_name}")
    for column in table.columns:
        if column.foreign_keys:
            for fk in column.foreign_keys:
                print(f"  Kolumna '{column.name}' jest kluczem obcym do '{fk.column.table.name}.{fk.column.name}'")
        else:
            print(f"  Kolumna '{column.name}' - brak relacji")


print("\n KONIEC")

# Koniec ...

























