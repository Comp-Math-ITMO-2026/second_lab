import matplotlib.pyplot as plt
import numpy as np

from exceptions.DomainDefinitionError import DomainDefinitionError


def check_newton_convergence_conditions(f, df, d2f, a, b, samples=1000):
    xs = np.linspace(a, b, samples)
    df_values = []
    d2f_values = []

    for x in xs:
        try:
            dfx = df(x)
            d2fx = d2f(x)
        except DomainDefinitionError:
            continue

        df_values.append(dfx)
        d2f_values.append(d2fx)

        if abs(dfx) < 0.000000000001:
            return False, "f'(x) обращается в 0 на интервале."

    if not df_values or not d2f_values:
        return False, "Не удалось проверить условия на интервале (область определения)."

    if changes_sign(df_values):
        return False, "f'(x) меняет знак на интервале."
    if changes_sign(d2f_values):
        return False, "f''(x) меняет знак на интервале."

    return True, "Условия сходимости выполнены."


def choose_initial_approximation(f, d2f, a, b):
    try:
        if f(a) * d2f(a) > 0:
            return a, "a"
    except DomainDefinitionError:
        return None, None

    try:
        if f(b) * d2f(b) > 0:
            return b, "b"
    except DomainDefinitionError:
        return None, None


def newton_method(f, df, x0, eps, max_iter=1000):
    table = []
    x = x0

    for i in range(max_iter):
        fx = f(x)
        dfx = df(x)

        if abs(dfx) < 0.00000000000001:
            return None

        x_next = x - fx / dfx
        difference = abs(x_next - x)
        correction = abs(fx / dfx)

        table.append(
            {
                "n": i,
                "x_i": x,
                "f_x_i": fx,
                "df_x_i": dfx,
                "x_next": x_next,
                "difference": difference,
                "correction": correction,
            }
        )

        if difference <= eps or correction <= eps or abs(fx) <= eps:
            fx_next = f(x_next)
            return {
                "root": x_next,
                "f_root": fx_next,
                "iterations": len(table),
                "table": table,
                "x0": x0,
            }

        x = x_next

    return None


def run_newton(eq, a, b, eps):
    f, df, d2f = eq["f"], eq["df"], eq["d2f"]

    print("\n  Метод Ньютона (касательных)")
    print("  Рабочая формула: x(i+1) = x(i) - f(x(i))/f'(x(i))")

    ok, message = check_newton_convergence_conditions(f, df, d2f, a, b)
    print(f"\n  Проверка условий сходимости: {message}")
    if not ok:
        print("  Метод Ньютона на данном интервале применять нельзя.")
        return False

    x0, side = choose_initial_approximation(f, d2f, a, b)
    if x0 is None:
        print("  Не удалось выбрать начальное приближение x0 по правилу f(x0)*f''(x0) > 0.")
        print("  Метод Ньютона на данном интервале применять нельзя.")
        return False

    print(f"  Выбор начального приближения: x0 = {side} = {x0}")

    result = newton_method(f, df, x0, eps)
    if result is None:
        print("  Метод Ньютона не сошёлся или возникло деление на очень малую производную.")
        return False

    print_detailed(eq, a, b, eps, result)
    offer_save(eq, a, b, eps, result)
    plot_graph_simple(f, a, b, result["table"], result["root"], eq["name"])
    return True


def print_detailed(eq, a, b, eps, result):
    print("\n  ПОДРОБНОЕ РЕШЕНИЕ — Метод Ньютона")
    print(f"\n  Уравнение: f(x) = {eq['name']}")
    print(f"  Интервал: [{a}, {b}]")
    print(f"  Точность: epsilon = {eps}")
    print_table_newton(result["table"])

    print("\n  Результат:")
    print(f"    Корень уравнения: x* = {result['root']:.6f}")
    print(f"    Значение функции в корне: f(x*) = {result['f_root']:.6f}")
    print(f"    Число итераций: n = {result['iterations']}")


def print_table_newton(table):
    derivative_col = "f'(x_i)"
    header = (
        f"  {'N':>3} | {'x_i':>12} | {'f(x_i)':>12} | {derivative_col:>12} | "
        f"{'x_(i+1)':>12} | {'|x_(i+1)-x_i|':>14}"
    )
    print("\n" + header)
    print("  " + "-" * (len(header) - 2))

    for row in table:
        print(
            f"  {row['n']:>3} | {row['x_i']:>12.6f} | {row['f_x_i']:>12.6f} | {row['df_x_i']:>12.6f} | "
            f"{row['x_next']:>12.6f} | {row['difference']:>14.6f}"
        )


def offer_save(eq, a, b, eps, result):
    print("\n  Сохранить результаты в файл?")
    print("    1. Да")
    print("    2. Нет")
    while True:
        try:
            ch = int(input("  Ваш выбор (1-2): "))
            if ch in (1, 2):
                break
        except ValueError:
            pass

    if ch != 1:
        print("\n")
        return

    path = input("  Имя файла: ").strip()
    try:
        with open(path, "w", encoding="utf-8") as out:
            out.write("МЕТОД НЬЮТОНА\n")
            out.write(f"Уравнение: {eq['name']}\n")
            out.write(f"Интервал: [{a}, {b}], epsilon = {eps}\n")
            out.write(f"x0 = {result['x0']}\n")
            out.write(f"\nКорень: x* = {result['root']:.6f}\n")
            out.write(f"f(x*) = {result['f_root']:.6f}\n")
            out.write(f"Итераций: {result['iterations']}\n\n")
            derivative_col = "f'(x_i)"
            out.write(
                f"{'N':>3} | {'x_i':>12} | {'f(x_i)':>12} | {derivative_col:>12} | "
                f"{'x_(i+1)':>12} | {'|x_(i+1)-x_i|':>14}\n"
            )
            for row in result["table"]:
                out.write(
                    f"{row['n']:>3} | {row['x_i']:>12.6f} | {row['f_x_i']:>12.6f} | {row['df_x_i']:>12.6f} | "
                    f"{row['x_next']:>12.6f} | {row['difference']:>14.6f}\n"
                )
        print(f"    Сохранено в: {path}")
    except IOError as error:
        print(f"    Ошибка записи: {error}")
    print("\n")


def plot_graph_simple(f, a, b, table, root, eq_name):
    margin = (b - a) * 0.3
    xs = np.linspace(a - margin, b + margin, 500)
    ys = []
    for x in xs:
        try:
            ys.append(f(x))
        except DomainDefinitionError:
            ys.append(float("nan"))

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(xs, ys, color="blue", linewidth=2, label=eq_name)

    x_points = [row["x_i"] for row in table]
    y_points = [row["f_x_i"] for row in table]
    ax.scatter(x_points, y_points, color="red", s=35, label="Точки x_i")

    ax.scatter([root], [f(root)], color="green", s=60, label=f"x* = {root:.6f}")

    ax.set_title(f"Метод Ньютона: {eq_name}")
    ax.set_xlabel("x")
    ax.set_ylabel("f(x)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    plt.tight_layout()
    plt.show()


def changes_sign(values):
    current_sign = 0
    for value in values:
        if abs(value) < 0.000000000001:
            continue
        sign = 1 if value > 0 else -1
        if current_sign == 0:
            current_sign = sign
        elif sign != current_sign:
            return True
    return False
