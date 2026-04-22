from fastapi import FastAPI
from sqlalchemy import create_engine, text
import pandas as pd

app = FastAPI(
    title="API Prueba Técnica",
    description="Ventas End-to-End",
    version="1.0"
)

# Conexión con sql server
SERVER   = "localhost"
DATABASE = "prueba_tecnica"
engine = create_engine(
    f"mssql+pyodbc://@{SERVER}/{DATABASE}"
    "?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)

# Endpoint 1: Ventas totales por mes
@app.get("/ventas/por-mes", summary="Ventas totales agrupadas por mes")
def ventas_por_mes():
    query = """
        SELECT
            f.anio,
            f.mes,
            f.nombre_mes,
            SUM(v.monto) AS total_ventas
        FROM fact_ventas v
        JOIN dim_fecha f ON v.id_fecha = f.id_fecha
        GROUP BY f.anio, f.mes, f.nombre_mes
        ORDER BY f.anio, f.mes
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")


# Endpoint 2: Top 5 clientes por facturación
@app.get("/clientes/top5", summary="Top 5 clientes por monto facturado")
def top5_clientes():
    query = """
        SELECT TOP 5
            c.nombre,
            SUM(v.monto) AS total_facturado
        FROM fact_ventas v
        JOIN dim_clientes c ON v.id_cliente = c.id_cliente
        GROUP BY c.nombre
        ORDER BY total_facturado DESC
    """
    df = pd.read_sql(query, engine)
    return df.to_dict(orient="records")