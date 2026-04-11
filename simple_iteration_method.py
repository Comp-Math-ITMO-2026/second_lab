import matplotlib.pyplot as plt
import numpy as np

from exceptions.DomainDefinitionError import DomainDefinitionError


def run_simple_iteration(eq, a, b, eps):
    f, df, d2f = eq["f"], eq["df"], eq["d2f"]

    print("\n  Метод простой итерации")
    print("  Используется общий способ: φ(x) = x + λ * f(x)")

    ok, derivative_sign, max_abs_df = check_df_sign_and_max(df, a, b)
    if not ok:
        print("  Нельзя построить λ: f'(x) меняет знак на интервале или не определена.")
        print("  Метод простой итерации на данном интервале применять нельзя.")
        return False

    lam = choose_lambda(derivative_sign, max_abs_df)
    print(f"  Выбор параметра: λ = {lam:.6f}")

    q, q_ok = check_convergence_q(df, lam, a, b)
    print(f"  Коэффициент сжатия: q = {q:.6f}")
    if not q_ok:
        print("  Достаточное условие сходимости не выполнено: q >= 1.")
        print("  Метод простой итерации на данном интервале применять нельзя.")
        return False
    print("  Достаточное условие сходимости выполнено: q < 1.")

    x0, side = choose_initial_approximation(f, d2f, a, b)
    if x0 is None:
        print("  Не удалось выбрать начальное приближение x0 по правилу f(x0)*f''(x0) > 0.")
        print("  Метод простой итерации на данном интервале применять нельзя.")
        return False
    print(f"  Выбор начального приближения: x0 = {side} = {x0:.6f}")

    result = simple_iteration_method(f, lam, x0, eps, q)
    if result is None:
        print("  Метод простой итерации не сошёлся на заданном интервале.")
        return False

    print_detailed(eq, a, b, eps, lam, q, result)
    offer_save(eq, a, b, eps, lam, q, result)
    plot_graph_simple(f, a, b, result["table"], result["root"], eq["name"])
    return True


def simple_iteration_method(f, lam, x0, eps, q, max_iter=1000):
    table = []
    x_i = x0

    for i in range(max_iter):
        x_next = phi(f, lam, x_i)
        difference = abs(x_next - x_i)
        f_next = f(x_next)
        phi_next = phi(f, lam, x_next)

        table.append(
            {
                "n": i,
                "x_i": x_i,
                "x_next": x_next,
                "phi_x_next": phi_next,
                "f_x_next": f_next,
                "difference": difference,
            }
        )

        if stopping_criterion(difference, eps, q):
            return {
                "root": x_next,
                "f_root": f_next,
                "iterations": len(table),
                "table": table,
                "x0": x0,
            }

        x_i = x_next

    return None


def phi(f, lam, x):
    return x + lam * f(x)


def stopping_criterion(difference, eps, q):
    if q <= 0.5:
        return difference <= eps
    threshold = ((1 - q) / q) * eps
    return difference <= threshold


def check_df_sign_and_max(df, a, b, samples=1000):
    xs = np.linspace(a, b, samples)
    sign = 0
    max_abs_df = 0.0
    has_values = False

    for x in xs:
        try:
            dfx = df(x)
        except DomainDefinitionError:
            continue

        has_values = True
        abs_value = abs(dfx)
        if abs_value > max_abs_df:
            max_abs_df = abs_value

        if abs_value < 0.000000000001:
            return False, 0, 0.0

        current_sign = 1 if dfx > 0 else -1
        if sign == 0:
            sign = current_sign
        elif current_sign != sign:
            return False, 0, 0.0

    if not has_values or max_abs_df == 0.0:
        return False, 0, 0.0

    return True, sign, max_abs_df


def choose_lambda(df_sign, max_abs_df):
    if df_sign > 0:
        return -1.0 / max_abs_df
    return 1.0 / max_abs_df


def check_convergence_q(df, lam, a, b, samples=1000):
    xs = np.linspace(a, b, samples)
    q = 0.0
    has_values = False

    for x in xs:
        try:
            phi_derivative = 1 + lam * df(x)
        except DomainDefinitionError:
            continue
        has_values = True
        value = abs(phi_derivative)
        if value > q:
            q = value

    if not has_values:
        return 2.0, False

    return q, q < 1.0


def choose_initial_approximation(f, d2f, a, b):
    try:
        if f(a) * d2f(a) > 0:
            return a, "a"
    except DomainDefinitionError:
        pass

    try:
        if f(b) * d2f(b) > 0:
            return b, "b"
    except DomainDefinitionError:
        pass

    return None, None


def print_detailed(eq, a, b, eps, lam, q, result):
    print("\n  ПОДРОБНОЕ РЕШЕНИЕ — Метод простой итерации")
    print(f"\n  Уравнение: f(x) = {eq['name']}")
    print(f"  Интервал: [{a}, {b}]")
    print(f"  Точность: epsilon = {eps}")
    print(f"  λ = {lam:.6f}, q = {q:.6f}")
    if q > 0:
        threshold = ((1 - q) / q) * eps
        print(f"  ((1 - q) / q) * epsilon = {threshold:.6f}")
    print("  Формула: x(i+1) = φ(x(i)) = x(i) + λ*f(x(i))")
    print_table_iteration(result["table"])

    print("\n  Результат:")
    print(f"    Корень уравнения: x* = {result['root']:.6f}")
    print(f"    Значение функции в корне: f(x*) = {result['f_root']:.6f}")
    print(f"    Число итераций: n = {result['iterations']}")


def print_table_iteration(table):
    header = (
        f"  {'N':>3} | {'x_i':>12} | {'x_(i+1)':>12} | {'φ(x_(i+1))':>12} | "
        f"{'f(x_(i+1))':>12} | {'|x_(i+1)-x_i|':>14}"
    )
    print("\n" + header)
    print("  " + "-" * (len(header) - 2))

    for row in table:
        print(
            f"  {row['n']:>3} | {row['x_i']:>12.6f} | {row['x_next']:>12.6f} | {row['phi_x_next']:>12.6f} | "
            f"{row['f_x_next']:>12.6f} | {row['difference']:>14.6f}"
        )


def offer_save(eq, a, b, eps, lam, q, result):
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
            out.write("МЕТОД ПРОСТОЙ ИТЕРАЦИИ\n")
            out.write(f"Уравнение: {eq['name']}\n")
            out.write(f"Интервал: [{a}, {b}], epsilon = {eps}\n")
            out.write(f"lambda = {lam:.6f}, q = {q:.6f}\n")
            out.write(f"x0 = {result['x0']:.6f}\n")
            out.write(f"\nКорень: x* = {result['root']:.6f}\n")
            out.write(f"f(x*) = {result['f_root']:.6f}\n")
            out.write(f"Итераций: {result['iterations']}\n\n")
            out.write(
                f"{'N':>3} | {'x_i':>12} | {'x_(i+1)':>12} | {'phi(x_(i+1))':>12} | "
                f"{'f(x_(i+1))':>12} | {'|x_(i+1)-x_i|':>14}\n"
            )
            for row in result["table"]:
                out.write(
                    f"{row['n']:>3} | {row['x_i']:>12.6f} | {row['x_next']:>12.6f} | {row['phi_x_next']:>12.6f} | "
                    f"{row['f_x_next']:>12.6f} | {row['difference']:>14.6f}\n"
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
    y_points = [f(x) for x in x_points]
    ax.scatter(x_points, y_points, color="red", s=35, label="Точки x_i")

    ax.scatter([root], [f(root)], color="green", s=60, label=f"x* = {root:.6f}")

    ax.set_title(f"Метод простой итерации: {eq_name}")
    ax.set_xlabel("x")
    ax.set_ylabel("f(x)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    plt.tight_layout()
    plt.show()
