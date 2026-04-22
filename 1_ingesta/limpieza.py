import pandas as pd

# Carga del CSV
df = pd.read_csv("data/data.csv", encoding="latin-1")

print("=== estatus inicial ===")
print(f"Total registros: {len(df)}")
print(f"\nNulos por columna:\n{df.isnull().sum()}")
print(f"\nTipos de datos:\n{df.dtypes}")

# Estandarizar fechas a YYYY-MM-DD
def parsear_fecha(fecha):
    """Intenta parsear cualquier formato de fecha."""
    try:
        return pd.to_datetime(fecha, dayfirst=True)
    except:
        return pd.NaT  # fechas inválidas como 2023-13-22 las dejaremos como nulas para evitar errores

df["issue_date"] = df["issue_date"].apply(parsear_fecha)

# Registros con fechas inválidas para revisión
fechas_invalidas = df[df["issue_date"].isna()]
print(f"\n Fechas inválidas encontradas: {len(fechas_invalidas)}")
print(fechas_invalidas[["invoice_id", "issue_date"]])

df["issue_date"] = df["issue_date"].dt.strftime("%Y-%m-%d")

# Limpiamos el unit_price (quitar $, USD, comas)
df["unit_price"] = (
    df["unit_price"]
    .astype(str)
    .str.replace(r"[USD\$,\s]", "", regex=True)  # quita USD, $, comas, espacios
)
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

# Limpiamos el total
df["total"] = pd.to_numeric(df["total"], errors="coerce")

# Limpiamos el qty
df["qty"] = pd.to_numeric(df["qty"], errors="coerce")

# Normalizamos el customer_name
df["customer_name"] = (
    df["customer_name"]
    .astype(str)
    .str.strip()
    .str.upper()              # todo en mayúsculas para unificar
    .str.replace(r"\s+", " ", regex=True)  # espacios dobles
)

# Normalizamos el status
df["status"] = (
    df["status"]
    .astype(str)
    .str.strip()
    .str.upper()   # PAID, PENDING, CANCELLED, REFUNDED, PROCESSING
)

# Normalizamos el customer_id
df["customer_id"] = df["customer_id"].astype(str).str.strip().str.upper()

# Eliminamos los duplicados
duplicados = df.duplicated(subset=["invoice_id"])
print(f"\nDuplicados encontrados: {duplicados.sum()}")
df.drop_duplicates(subset=["invoice_id"], inplace=True)

# Eliminamos los nulos en columnas clave que ocupamos
df.dropna(subset=["invoice_id", "customer_id", "total"], inplace=True)

# Reporte final de todo lo que se proceso en el archivo
print("\n=== PERFIL FINAL ===")
print(f"Registros limpios: {len(df)}")
print(f"\nEjemplo de datos limpios:")
print(df.head(5).to_string())

# finalmente guardamos el archivo CSV pero ya limpio
df.to_csv("data/data_limpia.csv", index=False)
print("\ndata_limpia.csv guardado correctamente")