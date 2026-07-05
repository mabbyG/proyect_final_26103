import sqlite3
import os
from colorama import Fore, init
# ---------------------
# Conexión y creación de tabla
# ---------------------
def conectar_db():
    conexion = sqlite3.connect("inventario.db")
    cursor = conexion.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL
        )
    """)
    conexion.commit()
    return conexion


# ---------------------
# OPERACIONES CRUD
# ---------------------
def agregar_producto(conexion):
    """Pide datos al usuario y los guarda en la base de datos."""
    print(Fore.GREEN +"\n--- Agregar producto")
    while True:
        nombre = input("Nombre: ").strip()
        if nombre:
            break
        print("❌ El nombre no puede estar vacío")

    while True:
        categoria = input("Categoría: ").strip()
        if categoria:
            break
        print("❌ La categoría no puede estar vacía")

    while True:
        try:
            precio_input = input("Precio: $").replace(",", ".")
            precio = float(precio_input)
            if precio > 0:
                break
            print("❌ El precio debe ser mayor a 0")
        except ValueError:
            print("❌ Ingresa un número válido (ej: 1200.40)")

    cursor = conexion.cursor()
    try:
        cursor.execute(
            "INSERT INTO productos (nombre, categoria, precio) VALUES (?, ?, ?)",
            (nombre, categoria, precio),
        )
        conexion.commit()
        print(f"✅ Producto '{nombre}' agregado correctamente.")
    except sqlite3.Error as e:
        conexion.rollback()
        print(f"❌ Error al guardar: {e}")


def ver_productos(conexion):
    """Muestra todos los productos en formato tabla."""
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre, categoria, precio FROM productos ORDER BY id")
    filas = cursor.fetchall()

    if not filas:
        print("\n📦 No hay productos cargados.")
        return False  # Indica que no hay productos

    print("\n" + "-" * 60)
    print(f"  {'ID':<5} {'NOMBRE':<20} {'CATEGORÍA':<15} {'PRECIO':>15}")
    print("-" * 60)
    for id_, nombre, categoria, precio in filas:
        print(f"  {id_:<5} {nombre:<20} {categoria:<15} ${precio:>14,.2f}")
    print("-" * 60)
    print(f"  Total de productos: {len(filas)}")
    return True  # Indica que hay productos


def buscar_productos(conexion):
    """Busca productos en la base de datos por coincidencia parcial en el nombre.
Utiliza el operador LIKE para encontrar productos y los ordena por su ID.
Esta función implementa consultas preparadas para prevenir inyección SQL.
Args:
    termino (str): Texto o palabra clave para filtrar los nombres de los productos.
Returns:
        list[tuple]: Una lista de tuplas con el formato (id, nombre, categoria, precio)
que representan las filas encontradas. Retorna una lista vacía si no hay coincidencias.
"""

    termino = input("\n🔍 Ingresa el nombre a buscar: ").strip()
    if not termino:
        print("❌ El término de búsqueda no puede estar vacío.")
        return

    cursor = conexion.cursor()
    cursor.execute(
        "SELECT id, nombre, categoria, precio FROM productos WHERE nombre LIKE ? ORDER BY id",
        (f"%{termino}%",),
    )
    filas = cursor.fetchall()

    if not filas:
        print(f"🔍 No se encontraron productos con el nombre '{termino}'.")
        return

    print(f"\n🔍 Se encontraron {len(filas)} resultado(s):")
    print("-" * 60)
    print(f"  {'ID':<5} {'NOMBRE':<20} {'CATEGORÍA':<15} {'PRECIO':>15}")
    print("-" * 60)
    for id_, nombre, categoria, precio in filas:
        print(f"  {id_:<5} {nombre:<20} {categoria:<15} ${precio:>14,.2f}")
    print("-" * 60)


def editar_producto(conexion):
    """Permite editar nombre, categoría o precio de un producto por su ID."""
    print("\n✏️  Editar producto")
    if not ver_productos(conexion):
        return  # Si no hay productos, salir

    try:
        id_editar = int(input("\nIngresa el ID del producto a editar: ").strip())
    except ValueError:
        print("❌ El ID debe ser un número entero.")
        return

    cursor = conexion.cursor()
    cursor.execute(
        "SELECT nombre, categoria, precio FROM productos WHERE id = ?", (id_editar,)
    )
    fila = cursor.fetchone()

    if not fila:
        print(f"❌ No existe un producto con ID {id_editar}.")
        return

    nombre_actual, categoria_actual, precio_actual = fila
    print(f"\nDatos actuales:")
    print(f"  Nombre:    {nombre_actual}")
    print(f"  Categoría: {categoria_actual}")
    print(f"  Precio:    ${precio_actual:,.2f}")

    print(
        "\n✏️  Ingresa los nuevos valores (deja vacío para mantener el valor actual):"
    )

    nuevo_nombre = input(f"Nuevo nombre ({nombre_actual}): ").strip()
    nuevo_nombre = nuevo_nombre if nuevo_nombre else nombre_actual

    nueva_categoria = input(f"Nueva categoría ({categoria_actual}): ").strip()
    nueva_categoria = nueva_categoria if nueva_categoria else categoria_actual

    nuevo_precio = precio_actual
    precio_input = input(f"Nuevo precio ({precio_actual}): ").strip().replace(",", ".")
    if precio_input:
        try:
            precio_float = float(precio_input)
            if precio_float > 0:
                nuevo_precio = precio_float
            else:
                print(
                    "⚠️  Precio mantenido: debe ser mayor a 0. Usando valor anterior."
                )
        except ValueError:
            print("⚠️  Precio mantenido: valor inválido. Usando valor anterior.")

    # Confirmar cambios
    print(f"\n Cambios propuestos:")
    print(f"  Nombre:    {nombre_actual} → {nuevo_nombre}")
    print(f"  Categoría: {categoria_actual} → {nueva_categoria}")
    print(f"  Precio:    ${precio_actual:,.2f} → ${nuevo_precio:,.2f}")

    confirmar = input("\n¿Confirmas los cambios? (s/n): ").strip().lower()
    if confirmar != "s":
        print("❌ Edición cancelada.")
        return

    try:
        cursor.execute(
            """
            UPDATE productos 
            SET nombre = ?, categoria = ?, precio = ? 
            WHERE id = ?
        """,
            (nuevo_nombre, nueva_categoria, nuevo_precio, id_editar),
        )
        conexion.commit()
        print(f"✅ Producto con ID {id_editar} actualizado correctamente.")
    except sqlite3.Error as e:
        conexion.rollback()
        print(f"❌ Error al actualizar: {e}")


def eliminar_productos(conexion):
    """Elimina un producto por su ID."""
    print("\n🗑️  Eliminar producto")
    if not ver_productos(conexion):
        return

    try:
        id_eliminar = int(input("\nIngresa el ID del producto a eliminar: ").strip())
    except ValueError:
        print("❌ El ID debe ser un número entero.")
        return

    cursor = conexion.cursor()
    cursor.execute("SELECT nombre FROM productos WHERE id = ?", (id_eliminar,))
    fila = cursor.fetchone()

    if not fila:
        print(f"❌ No existe un producto con ID {id_eliminar}.")
        return

    nombre = fila[0]
    print(f"\nProducto encontrado: {nombre}")
    respuesta = (
        input(f"¿Confirmas que deseas eliminar '{nombre}'? (s/n): ").strip().lower()
    )

    if respuesta != "s":
        print("❌ Eliminación cancelada.")
        return

    try:
        cursor.execute("DELETE FROM productos WHERE id = ?", (id_eliminar,))
        conexion.commit()
        print(f"✅ Producto '{nombre}' eliminado correctamente.")
    except sqlite3.Error as e:
        conexion.rollback()
        print(f"❌ Error al eliminar: {e}")


# ---------------------
# MENÚ PRINCIPAL
# ---------------------
def limpiar_pantalla():
    os.system("cls" if os.name == "nt" else "clear")


def pausar():
    input("\n👉 Presiona Enter para continuar...")


def main():
    conexion = conectar_db()

    while True:
        limpiar_pantalla()
        print(Fore.BLUE +"\n" + "=" * 50)
        print(Fore.BLUE +"     🛒 SISTEMA DE GESTIÓN DE INVENTARIO")
        print("=" * 50)
        print("  1. Agregar producto")
        print("  2. Ver todos los productos")
        print("  3. Buscar producto por nombre")
        print("  4. Editar producto")
        print("  5. Eliminar producto")
        print("  6. Salir")
        print(Fore.YELLOW +"-" * 50)

        opcion = input("Selecciona una opción (1-6): ").strip()

        if opcion == "1":
            agregar_producto(conexion)
            pausar()
        elif opcion == "2":
            ver_productos(conexion)
            pausar()
        elif opcion == "3":
            buscar_productos(conexion)
            pausar()
        elif opcion == "4":
            editar_producto(conexion)
            pausar()
        elif opcion == "5":
            eliminar_productos(conexion)
            pausar()
        elif opcion == "6":
            print("\n👋 ¡Hasta luego!")
            break
        else:
            print("❌ Opción inválida. Ingresa un número del 1 al 6.")
            pausar()

    conexion.close()


if __name__ == "__main__":
    main()
