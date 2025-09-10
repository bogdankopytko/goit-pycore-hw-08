import pickle
import os
from collections import UserDict
from datetime import datetime, timedelta


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must be 10 digits.")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value):
        try:
            datetime.strptime(value, "%d.%m.%Y")
            super().__init__(value)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        self.phones = [p for p in self.phones if p.value != phone]

    def edit_phone(self, old_phone, new_phone):
        for p in self.phones:
            if p.value == old_phone:
                p.value = Phone(new_phone).value
                return
        raise ValueError("Phone number not found.")

    def add_birthday(self, birthday_str):
        self.birthday = Birthday(birthday_str)

    def __str__(self):
        phones_str = '; '.join(p.value for p in self.phones)
        birthday_str = str(self.birthday) if self.birthday else "Not set"
        return f"Name: {self.name.value}, Phones: {phones_str}, Birthday: {birthday_str}"


class AddressBook(UserDict):
    def __init__(self):
        super().__init__()

    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]
        else:
            raise KeyError(f"Contact {name} not found.")

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        upcoming_birthdays = []

        for record in self.data.values():
            if record.birthday:
                bday = datetime.strptime(record.birthday.value, "%d.%m.%Y").date()
                birthday_this_year = bday.replace(year=today.year)

                if birthday_this_year < today:
                    birthday_this_year = birthday_this_year.replace(year=today.year + 1)

                if 0 <= (birthday_this_year - today).days <= 7:
                    congratulation_date = birthday_this_year

                    if congratulation_date.weekday() in (5, 6):
                        congratulation_date += timedelta(days=(7 - congratulation_date.weekday()))

                    upcoming_birthdays.append({
                        "name": record.name.value,
                        "birthday": congratulation_date.strftime("%d.%m.%Y")
                    })

        return upcoming_birthdays


def save_data(book, filename="addressbook.pkl"):
    try:
        with open(filename, "wb") as f:
            pickle.dump(book, f)
    except Exception as e:
        print(f"Error saving data: {e}")


def load_data(filename="addressbook.pkl"):
    if not os.path.exists(filename):
        return AddressBook()
    try:
        with open(filename, "rb") as f:
            loaded = pickle.load(f)
        if isinstance(loaded, AddressBook):
            if not hasattr(loaded, "data") or loaded.data is None:
                loaded.data = {}
            return loaded
        if isinstance(loaded, dict):
            ab = AddressBook()
            ab.data = loaded
            return ab
        return AddressBook()
    except Exception as e:
        print(f"Error loading data: {e}")
        return AddressBook()


def input_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return str(e)
        except KeyError as e:
            return str(e)
        except IndexError:
            return "Not enough arguments."
    return wrapper


@input_error
def add_contact(args, book):
    name, phone = args[0], args[1]
    record = book.find(name)
    if record:
        record.add_phone(phone)
    else:
        record = Record(name)
        record.add_phone(phone)
        book.add_record(record)
    return f"Contact {name} with phone {phone} added/updated."


@input_error
def change_phone(args, book):
    name, old_phone, new_phone = args[0], args[1], args[2]
    record = book.find(name)
    if record:
        record.edit_phone(old_phone, new_phone)
        return f"Phone for {name} updated."
    else:
        raise KeyError(f"Contact {name} not found.")


@input_error
def show_phone(args, book):
    name = args[0]
    record = book.find(name)
    if record:
        phones = ', '.join(p.value for p in record.phones)
        return f"{name}: {phones}"
    else:
        raise KeyError(f"Contact {name} not found.")


@input_error
def add_birthday(args, book):
    if len(args) < 2:
        raise ValueError("Please provide name and birthday in format DD.MM.YYYY")
    name, birthday_str = args[0], args[1]
    record = book.find(name)
    if record:
        record.add_birthday(birthday_str)
        return f"Birthday for {name} added successfully."
    else:
        raise KeyError(f"Contact {name} not found.")


@input_error
def show_birthday(args, book):
    if not args:
        raise ValueError("Please provide a name.")
    name = args[0]
    record = book.find(name)
    if record and record.birthday:
        return f"{name}'s birthday is {record.birthday.value}"
    elif record:
        return f"{name} does not have a birthday set."
    else:
        raise KeyError(f"Contact {name} not found.")


@input_error
def birthdays(args, book):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays in the next 7 days."
    return "\n".join([f"{item['name']}: {item['birthday']}" for item in upcoming])


@input_error
def show_all(args, book):
    if not book.data:
        return "No contacts found."
    return "\n".join(str(record) for record in book.data.values())


def hello(args, book):
    return "How can I help you?"


def main():
    book = load_data()

    commands = {
        "add": add_contact,
        "change": change_phone,
        "phone": show_phone,
        "all": show_all,
        "add-birthday": add_birthday,
        "show-birthday": show_birthday,
        "birthdays": birthdays,
        "hello": hello
    }

    while True:
        user_input = input("Enter command: ").strip().split()
        if not user_input:
            continue

        command = user_input[0].lower()
        args = user_input[1:]

        if command in ["exit", "close", "quit"]:
            save_data(book)
            print("Good bye! Data saved.")
            break

        if command in commands:
            print(commands[command](args, book))
        else:
            print("Unknown command.")


if __name__ == "__main__":
    main()
