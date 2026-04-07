from exampleEquations import equations
from chord_method import run_chord
from newton_method import run_newton
from simple_iteration_method import run_simple_iteration
from newton_system_method import run_newton_system
from exceptions.DomainDefinitionError import DomainDefinitionError

def main():
    print("\n  Лабораторная работа №2 — решение нелинейных уравнений, а также систем нелинейных уравнений")

    while True:
        task_type = select_task_type()

        if task_type == 1:
            eq = select_equation()
            a, b, eps = get_input_data(eq['f'])

            print(f"\n  Уравнение, f(x) = {eq['name']}")
            print(f"  Интервал: [{a}, {b}]")
            print(f"  Точность, epsilon = {eps}")

            print("\n  Выберите метод для решения уравнения:")
            print("    1. метод хорд")
            print("    2. метод Ньютона")
            print("    3. метод простой итерации")

            while True:
                result_method = None
                try:
                    choise_metod = int(input("\n  Ваш выбор: "))
                    if choise_metod == 1:
                        result_method = run_chord(eq, a, b, eps)
                        if result_method is False:
                            print("  Выбранный метод не может быть применён к данной функции. Попробуйте выбрать другой метод.")
                            continue
                        break
                    elif choise_metod == 2:
                        result_method = run_newton(eq, a, b, eps)
                        if result_method is False:
                            print("  Выбранный метод не может быть применён к данной функции. Попробуйте выбрать другой метод.")
                            continue
                        break
                    elif choise_metod == 3:
                        result_method = run_simple_iteration(eq, a, b, eps)
                        if result_method is False:
                            print("  Выбранный метод не может быть применён к данной функции. Попробуйте выбрать другой метод.")
                            continue
                        break
                    else:
                        print("    Введите цифру 1, 2 или 3")
                except ValueError:
                    print("    Некорректный ввод. Введите 1, 2 или 3.")
        else:
            run_newton_system()

        print("\n  Что делаем дальше?")
        if task_type == 1:
            print("    1. Решить это же уравнение другим методом")
            print("    2. Выбрать другое уравнение")
        else:
            print("    1. Решить эту же систему снова (с другими начальными приближениями)")
            print("    2. Выбрать другой тип задачи/другую систему")
        print("    3. Завершить программу")
        while True:
            try:
                next_action = int(input("\n  Ваш выбор (1, 2, 3): "))
                if next_action == 1:
                    break
                if next_action == 2:
                    break
                if next_action == 3:
                    print("\n  Работа программы завершена.")
                    return
                print("    Введите 1, 2 или 3.")
            except ValueError:
                print("    Некорректный ввод. Введите 1, 2 или 3.")

        if next_action == 1:
            if task_type == 1:
                while True:
                    print("\n  Повторный выбор метода для текущего уравнения:")
                    print("    1. метод хорд")
                    print("    2. метод Ньютона")
                    print("    3. метод простой итерации")
                    print("    4. Вернуться к выбору уравнения")
                    try:
                        choise_metod = int(input("\n  Ваш выбор: "))
                        if choise_metod == 1:
                            run_chord(eq, a, b, eps)
                            continue
                        if choise_metod == 2:
                            run_newton(eq, a, b, eps)
                            continue
                        if choise_metod == 3:
                            run_simple_iteration(eq, a, b, eps)
                            continue
                        if choise_metod == 4:
                            break
                        print("    Введите число от 1 до 4.")
                    except ValueError:
                        print("    Некорректный ввод. Введите число от 1 до 4.")
            else:
                run_newton_system()


def select_task_type():
    print("\n  Что требуется решить?")
    print("    1. Нелинейное уравнение")
    print("    2. Систему нелинейных уравнений")
    while True:
        try:
            choice = int(input("\n  Ваш выбор (1, 2): "))
            if choice in (1, 2):
                return choice
            print("    Введите 1 или 2.")
        except ValueError:
            print("    Некорректный ввод. Введите 1 или 2.")


def select_equation():
    print("\n  Выберите уравнение:")
    for i, eq in enumerate(equations, 1):
        print(f"    {i}. {eq['name']}")
    while True:
        try:
            n = int(input(f"\n  Ваш выбор (1-{len(equations)}): "))
            if 1 <= n <= len(equations):
                return equations[n - 1]
            else:
                print(f"    Введите вариант от 1 до {len(equations)}")
        except ValueError:
            print("    Некорректный ввод. Попробуйте снова.")


def get_input_data(eq):
    print("\n  Способ ввода данных:")
    print("    1. С клавиатуры")
    print("    2. Из файла")
    while True:
        try:
            m = int(input("\n  Ваш выбор (1, 2): "))
            if m in (1, 2):
                break
            else:
                print("    Используйте только 1 или 2.")
        except ValueError:
            print("    Некорректный ввод. Введите 1 или 2.")
    if m == 1:
        a, b, eps = input_keyboard()
        check = validate_interval(eq, a, b)
        if check:
            return a, b, eps
    else:
        a, b, eps = input_file()
        check = validate_interval(eq, a, b)
        if check:
            return a, b, eps
    return get_input_data(eq)


def input_keyboard():
    while True:
        try:
            a = float(input("\n  Левая граница интервала, a = "))
            b = float(input("  Правая граница интервала, b = "))
            eps = float(input("  Точность, epsilon = "))
            if a >= b:
                print("    Ошибка: a должно быть меньше b.")
                continue
            if eps <= 0:
                print("    Ошибка: точность должна быть > 0.")
                continue
            return a, b, eps
        except ValueError:
            print("    Ошибка: введите число. Для разделения дробной части используйте точку.")


"""
Формат файла:
a b
epsilon
"""
def input_file():
    while True:
        path = input("\n  Путь к файлу: ").strip()
        try:
            with open(path) as file:
                lines = file.read().strip().split('\n')
            a, b = float(lines[0].split()[0]), float(lines[0].split()[1])
            epsilon = float(lines[1].strip())
            if a >= b:
                print("    Ошибка: a должно быть меньше b.")
                continue
            if epsilon <= 0:
                print("    Ошибка: точность должна быть > 0.")
                continue
            print(f"\n  Считано: a = {a}, b = {b}, epsilon = {epsilon}")
            return a, b, epsilon
        except FileNotFoundError:
            print(f"    Файл {path}, не найден.")
        except (ValueError, IndexError):
            print(f"    Некорректный формат. Строка 1: 'a b', строка 2: 'epsilon'.\n" +
                  f"    А у вас, 1 строка - {lines[0]}, 2 строка - {lines[1]}")


def validate_interval(f, a, b):
    n = 10000
    h = (b - a) / n
    roots = []
    eps = None

    try:
        f_left = f(a)
    except DomainDefinitionError:
        f_left = None

    for i in range(1, n + 1):
        x = a + i * h
        try:
            f_right = f(x)
        except DomainDefinitionError:
            f_left = None
            continue
        if (f_left is not None) and (f_left * f_right < 0):
            roots.append(x)
        f_left = f_right

    if not roots:
        print("\n  На данном интервале корней не обнаружено.")
        print("  Попробуйте другие входные данные. Обратите внимание, что интервал должен содержать ровно один корень.")
        return False
    if len(roots) == 1:
        print("\n  На интервале ровно один корень.")
        return True
    else:
        print(f"\n  На интервале обнаружено {len(roots)} корней.")
        print("  Попробуйте другие входные данные Обратите внимание, что интервал должен содержать ровно один корень.")
        return False


if __name__ == '__main__':
    main()
