import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy import create_engine, text

engine = create_engine(
    "mssql+pyodbc://@localhost/prueba_tecnica"
    "?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)

# Limpiamos las tablas antes de cargar los datos
with engine.connect() as conn:
    conn.execute(text("DELETE FROM fact_ventas"))
    conn.execute(text("DELETE FROM dim_productos"))
    conn.execute(text("DELETE FROM dim_fecha"))
    conn.execute(text("DELETE FROM dim_clientes"))
    conn.commit()
    print("Tablas limpiadas correctamente")

df = pd.read_csv("data/data_limpia.csv")

# dim_clientes
clientes = (
    df[["customer_id", "customer_name"]]
    .drop_duplicates(subset=["customer_id"])
    .rename(columns={"customer_id": "id_cliente", "customer_name": "nombre"})
)
clientes.to_sql("dim_clientes", engine, if_exists="append", index=False)

# dim_fecha
fechas = pd.to_datetime(df["issue_date"].dropna().unique())
dim_fecha = pd.DataFrame({
    "id_fecha":   fechas.strftime("%Y%m%d").astype(int),
    "fecha":      fechas,
    "anio":       fechas.year,
    "mes":        fechas.month,
    "dia":        fechas.day,
    "nombre_mes": fechas.strftime("%B")
}).drop_duplicates("id_fecha")
dim_fecha.to_sql("dim_fecha", engine, if_exists="append", index=False)

# dim_productos
productos = (
    df[["item_description"]]
    .drop_duplicates()
    .rename(columns={"item_description": "descripcion"})
)
productos.to_sql("dim_productos", engine, if_exists="append", index=False)

# fact_ventas
clientes_bd  = pd.read_sql("SELECT id_cliente, nombre FROM dim_clientes", engine)
productos_bd = pd.read_sql("SELECT id_producto, descripcion FROM dim_productos", engine)

df = df.merge(clientes_bd, left_on="customer_id", right_on="id_cliente")
df = df.merge(productos_bd, left_on="item_description", right_on="descripcion")
df["issue_date"] = pd.to_datetime(df["issue_date"], errors="coerce")
df = df.dropna(subset=["issue_date"])  # eliminamos las filas con fecha inválida
df["id_fecha"] = df["issue_date"].dt.strftime("%Y%m%d").astype(int)

fact = df[[
    "invoice_id", "id_cliente", "id_fecha",
    "id_producto", "qty", "unit_price", "total", "status"
]].rename(columns={
    "invoice_id": "id_factura",
    "qty":        "cantidad",
    "total":      "monto",
    "status":     "estado_pago"
})

fact.to_sql("fact_ventas", engine, if_exists="append", index=False)
print("Todos los datos cargados en SQL Server")